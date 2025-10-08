from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # Home page
    path('upload/', views.upload_file, name='upload'),  # File upload
    path('history/', views.history, name='history'),
    path('view/<int:file_id>/', views.view_file, name='view_file'),
    path('data_display/', views.data_display, name='data_display'),
    path('slicing/', views.slicing_and_indexing, name='slicing_and_indexing'),  # Slicing and indexing
    path('visualization/', views.visualization, name='visualization'),  # Visualization
    path('conditional_probability/', views.conditional_probability, name='conditional_probability'),
    # Conditional Probability
    path('delete_file/<int:file_id>/', views.delete_file, name='delete_file'),  # Delete single file
    path('delete_all_files/', views.delete_all_files, name='delete_all_files'),  # Delete all files
    path('delete_selected_files/', views.delete_selected_files, name='delete_selected_files'),
    # Loi de Probability
    path('loi_probability/', views.loi_probability, name='loi_probability'),
]
