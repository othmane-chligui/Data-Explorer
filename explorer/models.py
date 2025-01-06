from django.db import models

class UploadedFile(models.Model):
    file_name = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    file_data = models.JSONField()  # To store the CSV data in JSON format
    num_rows = models.IntegerField(null=True, blank=True)  # Number of rows
    num_columns = models.IntegerField(null=True, blank=True)  # Number of columns

    def save(self, *args, **kwargs):
        # Add logic to calculate number of rows and columns from file_data if not already set
        if not self.num_rows or not self.num_columns:
            if self.file_data:
                self.num_rows = len(self.file_data)  # Assuming file_data is a list of rows
                self.num_columns = len(self.file_data[0]) if self.file_data else 0  # Number of columns in first row
        super().save(*args, **kwargs)
