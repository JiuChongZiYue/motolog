
from django import forms
from .models import MaintenanceRecord


class MaintenanceRecordForm(forms.ModelForm):

    class Meta:
        model = MaintenanceRecord

        fields = [
            'maintenance_type',
            'custom_maintenance_type',
            'maintenance_date',
            'odometer_reading',
            'description',
            'parts_cost',
            'labor_cost',
        ]

        labels = {
            'maintenance_type': 'Maintenance Type / 保养类型',
            'custom_maintenance_type': 'Custom Maintenance Name / 自定义保养名称',
            'maintenance_date': 'Maintenance Date / 保养日期',
            'odometer_reading': 'Odometer Reading / 里程数',
            'description': 'Description / 详细说明',
            'cost': 'Cost / 费用',
            'parts_cost': 'Parts Cost / 部件费用',
            'labor_cost': 'Labor Cost / 工时费',
        }

        widgets = {
            'maintenance_date': forms.DateInput(attrs={
                'type': 'date',
            }),      
      
        }

    def clean(self):

        cleaned_data = super().clean()

        # Validate custom maintenance type if 'other' is selected
        maintenance_type = cleaned_data.get('maintenance_type')
        custom_name = cleaned_data.get('custom_maintenance_type')
        if maintenance_type == 'other' and not custom_name:
            self.add_error(
                'custom_maintenance_type',
                'Please enter a custom maintenance name.'
            )
        # Clear custom maintenance type if not 'other'
        if maintenance_type != 'other':
            cleaned_data['custom_maintenance_type'] = ''

        return cleaned_data
