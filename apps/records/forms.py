from django import forms
from .models import MaintenanceRecord

class MaintenanceRecordForm(forms.ModelForm):
    class Meta:
        model = MaintenanceRecord

        fields = [
            'maintenance_date',
            'odometer_reading',
            'maintenance_type',
            'description',
            'cost'
        ]
