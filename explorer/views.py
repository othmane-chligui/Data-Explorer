import json
import os
import pandas as pd
import numpy as np
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.core.files.storage import FileSystemStorage
from .models import UploadedFile
import plotly.express as px
import plotly.io as pio
import scipy.stats as stats

# Global variable to hold the uploaded data
dataframe = None


def home(request):
    global dataframe
    is_file_uploaded = dataframe is not None
    return render(request, 'home.html', {'is_file_uploaded': is_file_uploaded})


def upload_file(request):
    is_file_uploaded = False

    if request.method == 'POST' and 'csv_file' in request.FILES:
        file = request.FILES['csv_file']
        fs = FileSystemStorage()
        filename = fs.save(file.name, file)
        file_path = fs.path(filename)

        try:
            # Read CSV file into DataFrame
            dataframe = pd.read_csv(file_path)
            # Convert DataFrame to JSON format
            file_data = dataframe.to_dict(orient='records')  # Convert to list of dicts

            # Create an UploadedFile record
            uploaded_file = UploadedFile(
                file_name=filename,
                file_data=file_data,
                num_rows=len(file_data),
                num_columns=len(dataframe.columns),
            )
            uploaded_file.save()  # Save the record in the database

            # Clean up the file
            os.remove(file_path)

            is_file_uploaded = True

            return render(
                request,
                'data_display.html',
                {
                    'columns': dataframe.columns,
                    'data': dataframe.head(10).to_html(classes='table table-striped'),
                    'is_file_uploaded': is_file_uploaded,
                },
            )
        except Exception as e:
            return render(request, 'home.html', {'error': f"Error loading file: {e}"})

    return render(request, 'home.html', {'is_file_uploaded': is_file_uploaded})


def data_display(request):
    global dataframe
    is_file_uploaded = dataframe is not None

    if is_file_uploaded:
        return render(
            request,
            'data_display.html',
            {
                'columns': dataframe.columns,
                'data': dataframe.head(10).to_html(classes='table table-striped'),
                'is_file_uploaded': is_file_uploaded,
            },
        )
    return render(request, 'home.html', {'error': "No data available. Please upload a file."})


def history(request):
    # Retrieve all uploaded files from the database
    files = UploadedFile.objects.all()
    return render(request, 'history.html', {'files': files})


def delete_file(request, file_id):
    file = get_object_or_404(UploadedFile, id=file_id)
    file.delete()
    return redirect('history')  # Redirect to history page after deletion


from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import UploadedFile


# Bulk delete selected files
def delete_selected_files(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            file_ids = data.get('file_ids', [])

            if not file_ids:
                return JsonResponse({"success": False, "error": "No files selected."})

            # Delete files from the database
            UploadedFile.objects.filter(id__in=file_ids).delete()

            return JsonResponse({"success": True})
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)})

    return JsonResponse({"success": False, "error": "Invalid method"})


@csrf_exempt
def delete_all_files(request):
    if request.method == 'POST':
        try:
            # Delete all uploaded files
            UploadedFile.objects.all().delete()
            return JsonResponse({"success": True})
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)})

    return JsonResponse({"success": False, "error": "Invalid request method"})


def slicing_and_indexing(request):
    global dataframe
    is_file_uploaded = dataframe is not None

    # Check if the file is uploaded and dataframe exists
    if not is_file_uploaded:
        return render(request, 'slicing_indexing.html', {
            'is_file_uploaded': is_file_uploaded,
            'error': 'No file uploaded yet. Please upload a CSV file first.'
        })

    if request.method == 'POST':
        # Handle row selection
        row_start = int(request.POST.get('row_start', 0))
        row_end = int(request.POST.get('row_end', len(dataframe) - 1))

        # Handle selected columns
        selected_cols = request.POST.getlist('columns')

        # Slice the DataFrame
        sliced_df = dataframe.loc[row_start:row_end, selected_cols]

        # Handle statistics selection
        selected_stats = request.POST.getlist('stats')
        stats = {}
        if selected_stats:
            numeric_sliced_df = sliced_df.select_dtypes(include=[np.number])
            if 'moyenne' in selected_stats:
                stats['moyenne'] = numeric_sliced_df.mean().to_dict()
            if 'mediane' in selected_stats:
                stats['mediane'] = numeric_sliced_df.median().to_dict()
            if 'variance' in selected_stats:
                stats['variance'] = numeric_sliced_df.var().to_dict()
            if 'std_dev' in selected_stats:
                stats['ecart type'] = numeric_sliced_df.std().to_dict()
            if 'range' in selected_stats:
                stats['etendue'] = (numeric_sliced_df.max() - numeric_sliced_df.min()).to_dict()

        # Render the page with sliced data and statistics
        return render(request, 'slicing_indexing.html', {
            'columns': dataframe.columns,
            'row_numbers': range(len(dataframe)),
            'sliced_data': sliced_df.to_html(classes='table table-striped'),
            'stats': stats,
            'is_file_uploaded': is_file_uploaded,
        })

    # If no POST request, render page with the table preview
    return render(request, 'slicing_indexing.html', {
        'columns': dataframe.columns,
        'row_numbers': range(len(dataframe)),
        'data': dataframe.to_html(classes='table table-striped'),
        'is_file_uploaded': is_file_uploaded,
    })


import base64
from io import BytesIO
from django.shortcuts import render


def visualization(request):
    global dataframe
    is_file_uploaded = dataframe is not None
    chart_html = None  # To store the Plotly chart's HTML

    if request.method == 'POST' and dataframe is not None:
        x_axis = request.POST.get('x_axis')
        y_axis = request.POST.get('y_axis')
        hue = request.POST.get('hue')
        chart_type = request.POST.get('chart_type')

        # Check data types
        if dataframe[x_axis].dtype.name != 'category' and dataframe[x_axis].dtype.name != 'object':
            return render(request, 'visualization.html', {
                'columns': dataframe.columns,
                'error': "L'axe X doit être une donnée catégorique.",
                'is_file_uploaded': is_file_uploaded,
            })
        if dataframe[y_axis].dtype.name not in ['int64', 'float64']:
            return render(request, 'visualization.html', {
                'columns': dataframe.columns,
                'error': "L'axe Y doit être une donnée numérique.",
                'is_file_uploaded': is_file_uploaded,
            })

        # Create the chart based on the selected chart type
        if chart_type == 'line':
            fig = px.line(dataframe, x=x_axis, y=y_axis, color=hue if hue else None)
        elif chart_type == 'bar':
            fig = px.bar(dataframe, x=x_axis, y=y_axis, color=hue if hue else None)
        elif chart_type == 'scatter':
            fig = px.scatter(dataframe, x=x_axis, y=y_axis, color=hue if hue else None)
        elif chart_type == 'histogram':
            fig = px.histogram(dataframe, x=y_axis, color=hue if hue else None)
        elif chart_type == 'pie':
            fig = px.pie(dataframe, names=x_axis, values=y_axis)
        elif chart_type == 'box':
            fig = px.box(dataframe, x=x_axis, y=y_axis, color=hue if hue else None)
        elif chart_type == 'violin':
            fig = px.violin(dataframe, x=x_axis, y=y_axis, color=hue if hue else None)

        # Convert the Plotly figure to HTML
        chart_html = pio.to_html(fig, full_html=False)

    return render(request, 'visualization.html', {
        'columns': dataframe.columns,
        'chart_html': chart_html,
        'is_file_uploaded': is_file_uploaded,
    })


def conditional_probability(request):
    global dataframe
    is_file_uploaded = dataframe is not None

    if request.method == 'POST' and dataframe is not None:
        event_a = request.POST.get('event_a')
        value_a = request.POST.get('value_a')
        event_b = request.POST.get('event_b')
        value_b = request.POST.get('value_b')

        results = {}
        total_rows = len(dataframe)

        # Afficher les données pour le débogage
        print("Données du DataFrame :")
        print(dataframe.head())
        print("Colonnes disponibles :")
        print(dataframe.columns.tolist())

        # Conversion des valeurs en types appropriés
        if event_a == 'PerformanceRating':
            value_a = int(value_a)  # Convertir en entier
        elif event_a == 'Age':
            value_a = int(value_a)  # Convertir en entier

        if event_b == 'PerformanceRating':
            value_b = int(value_b)  # Convertir en entier
        elif event_b == 'Age':
            value_b = int(value_b)  # Convertir en entier

        print(f"Valeur A ({event_a}): {value_a}")
        print(f"Valeur B ({event_b}): {value_b}")

        # Vérifier si les valeurs existent
        exists_a = dataframe[event_a].isin([value_a]).any()
        exists_b = dataframe[event_b].isin([value_b]).any()
        print(f"Valeur A existe : {exists_a}")
        print(f"Valeur B existe : {exists_b}")

        if event_a and value_a:
            filtered_a = dataframe[dataframe[event_a] == value_a]
            prob_a = len(filtered_a) / total_rows
            results[f"P({event_a}={value_a})"] = prob_a
            print(f"Probabilité A : {prob_a}")

        if event_b and value_b:
            filtered_b = dataframe[dataframe[event_b] == value_b]
            prob_b = len(filtered_b) / total_rows
            results[f"P({event_b}={value_b})"] = prob_b
            print(f"Probabilité B : {prob_b}")

        if event_a and value_a and event_b and value_b:
            joint_filtered = dataframe[(dataframe[event_a] == value_a) & (dataframe[event_b] == value_b)]
            joint_prob = len(joint_filtered) / total_rows
            results[f"P({event_a}={value_a} ∩ {event_b}={value_b})"] = joint_prob
            print(f"Probabilité conjointe : {joint_prob}")
            if prob_b > 0:
                results[f"P({event_a}={value_a} | {event_b}={value_b})"] = joint_prob / prob_b
            if prob_a > 0:
                results[f"P({event_b}={value_b} | {event_a}={value_a})"] = joint_prob / prob_a

        # Afficher les résultats pour le débogage
        print("Résultats :")
        print(results)

        return render(request, 'conditional_probability.html', {
            'columns': dataframe.columns,
            'results': results,
            'is_file_uploaded': is_file_uploaded,
        })

    return render(request, 'conditional_probability.html', {
        'columns': dataframe.columns,
        'is_file_uploaded': is_file_uploaded,
    })


def view_file(request, file_id):
    global dataframe

    try:
        uploaded_file = UploadedFile.objects.get(id=file_id)
        dataframe = pd.DataFrame(uploaded_file.file_data)  # Load JSON into DataFrame
        return render(
            request,
            'data_display.html',
            {
                'columns': dataframe.columns,
                'data': dataframe.head(10).to_html(classes='table table-striped'),
            },
        )
    except UploadedFile.DoesNotExist:
        return render(request, 'home.html', {'error': "File not found."})

import matplotlib.pyplot as plt
import io



def loi_probability(request):
    """
    View to calculate probabilities for different distributions and render the result in the interface.
    """
    result = None
    error = None
    plot_url = None

    if request.method == 'POST':
        distribution = request.POST.get('distribution')  # Type of distribution
        params = {}  # Initialize an empty dictionary for parameters

        # Handle parameters for each distribution
        if distribution == 'uniform_discrete':
            params = {
                'a': float(request.POST.get('a', 0)),
                'b': float(request.POST.get('b', 1)),
                'x': float(request.POST.get('x', 0)),
            }
        elif distribution == 'binomial':
            params = {
                'n': int(request.POST.get('n', 1)),
                'p': float(request.POST.get('p', 0.5)),
                'k': int(request.POST.get('k', 0)),
            }
        elif distribution == 'bernoulli':
            params = {
                'p': float(request.POST.get('p', 0.5)),
                'x': int(request.POST.get('x', 0)),
            }
        elif distribution == 'poisson':
            params = {
                'lambda': float(request.POST.get('lambda', 1)),
                'k': int(request.POST.get('k', 0)),
            }
        elif distribution == 'uniform_continuous':
            params = {
                'a': float(request.POST.get('a', 0)),
                'b': float(request.POST.get('b', 1)),
                'x': float(request.POST.get('x', 0)),
            }
        elif distribution == 'normal':
            params = {
                'mu': float(request.POST.get('mu', 0)),
                'sigma': float(request.POST.get('sigma', 1)),
                'x': float(request.POST.get('x', 0)),
            }
        elif distribution == 'exponential':
            params = {
                'lambda': float(request.POST.get('lambda', 1)),
                'x': float(request.POST.get('x', 0)),
            }

        try:
            # Perform validation and calculate the probability
            if distribution == 'uniform_discrete':
                a, b, x = params['a'], params['b'], params['x']
                if a > b:
                    raise ValueError("« a » doit être inférieur à « b » pour une distribution uniforme discrète.")
                result = 1 / (b - a + 1) if a <= x <= b else 0

                # Generate plot
                x_vals = np.arange(a, b + 1)
                y_vals = [1 / (b - a + 1)] * len(x_vals)
                plt.bar(x_vals, y_vals)
                plt.title("Uniform Discrete Distribution")
                plt.xlabel("x")
                plt.ylabel("P(X=x)")

            elif distribution == 'binomial':
                n, p, k = params['n'], params['p'], params['k']
                if not (0 <= p <= 1):
                    raise ValueError("La probabilité « p » doit être comprise entre 0 et 1.")
                result = stats.binom.pmf(k, n, p)

                # Generate plot
                x_vals = np.arange(0, n + 1)
                y_vals = stats.binom.pmf(x_vals, n, p)
                plt.bar(x_vals, y_vals)
                plt.title("Binomial Distribution")
                plt.xlabel("k")
                plt.ylabel("P(X=k)")

            elif distribution == 'bernoulli':
                p, x = params['p'], params['x']
                if not (0 <= p <= 1):
                    raise ValueError("La probabilité « p » doit être comprise entre 0 et 1.")
                if x not in [0, 1]:
                    raise ValueError("La variable « x » pour une loi de Bernoulli doit être 0 ou 1.")
                result = stats.bernoulli.pmf(x, p)

                # Generate plot
                x_vals = [0, 1]
                y_vals = [stats.bernoulli.pmf(0, p), stats.bernoulli.pmf(1, p)]
                plt.bar(x_vals, y_vals)
                plt.title("Bernoulli Distribution")
                plt.xlabel("x")
                plt.ylabel("P(X=x)")

            elif distribution == 'poisson':
                lam, k = params['lambda'], params['k']
                if lam <= 0:
                    raise ValueError("Le paramètre « lambda » doit être supérieur à 0.")
                result = stats.poisson.pmf(k, lam)

                # Generate plot
                x_vals = np.arange(0, 15)
                y_vals = stats.poisson.pmf(x_vals, lam)
                plt.bar(x_vals, y_vals)
                plt.title("Poisson Distribution")
                plt.xlabel("k")
                plt.ylabel("P(X=k)")

            elif distribution == 'uniform_continuous':
                a, b, x = params['a'], params['b'], params['x']
                if a > b:
                    raise ValueError("« a » doit être inférieur à « b » pour une distribution uniforme continue.")
                result = 1 / (b - a) if a <= x <= b else 0

                # Generate plot
                x_vals = np.linspace(a, b, 1000)
                y_vals = [1 / (b - a)] * len(x_vals)
                plt.plot(x_vals, y_vals)
                plt.title("Uniform Continuous Distribution")
                plt.xlabel("x")
                plt.ylabel("f(X=x)")

            elif distribution == 'normal':
                mu, sigma, x = params['mu'], params['sigma'], params['x']
                if sigma <= 0:
                    raise ValueError("« σ » doit être supérieur à 0 pour une distribution normale.")
                result = stats.norm.pdf(x, mu, sigma)

                # Generate plot
                x_vals = np.linspace(mu - 4 * sigma, mu + 4 * sigma, 1000)
                y_vals = stats.norm.pdf(x_vals, mu, sigma)
                plt.plot(x_vals, y_vals)
                plt.title("Normal Distribution")
                plt.xlabel("x")
                plt.ylabel("f(X=x)")

            elif distribution == 'exponential':
                lam, x = params['lambda'], params['x']
                if lam <= 0:
                    raise ValueError("Le paramètre « lambda » doit être supérieur à 0.")
                result = lam * np.exp(-lam * x) if x >= 0 else 0

                # Generate plot
                x_vals = np.linspace(0, 10, 1000)
                y_vals = lam * np.exp(-lam * x_vals)
                plt.plot(x_vals, y_vals)
                plt.title("Exponential Distribution")
                plt.xlabel("x")
                plt.ylabel("f(X=x)")

            # Convert plot to base64
            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            buf.seek(0)
            plot_url = base64.b64encode(buf.getvalue()).decode('utf-8')
            buf.close()
            plt.close()

        except ValueError as ve:
            error = str(ve)
        except Exception as e:
            error = f"An error occurred: {str(e)}"

    return render(request, 'loi_probability.html', {
        'result': result,
        'error': error,
        'plot_url': plot_url,
    })


