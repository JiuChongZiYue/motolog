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