from django import forms
from .models import Motorcycle

class MotorcycleForm(forms.ModelForm):
    class Meta:
        model = Motorcycle
        
        fields = [
            'brand',
            'model',
            'year',
            'purchase_date',
            'current_odometer',
            'image',
            'engine_number',
            'frame_number',
            'license_plate'
        ]

class OdometerUpdateForm(forms.Form):
    current_odometer = forms.IntegerField(
        min_value=0,
        label="New odometer reading"
    )