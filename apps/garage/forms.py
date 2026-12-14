from django import forms
from .models import Motorcycle

class MotorcycleForm(forms.ModelForm):
    class Meta:
        model = Motorcycle
        
        fields = [
            'brand',
            'custom_brand',
            'model',
            'year',
            'purchase_date',
            'current_odometer',
            'image',
            'engine_number',
            'frame_number',
            'license_plate',
        ]

        labels = {
            'brand': 'Brand / 品牌',
            'custom_brand': 'Custom Brand / 自定义品牌',
            'model': 'Model / 车型',
            'year': 'Manufacturing Year / 出厂年份',
            'purchase_date': 'Purchase Date / 购买日期',
            'current_odometer': 'Current Odometer / 当前里程',
            'image': 'Motorcycle Image / 摩托车照片',
            'engine_number': 'Engine Number / 发动机编号',
            'frame_number': 'Frame Number / 车架号',
            'license_plate': 'License Plate / 车牌号',
        }
        widgets = {
                    'purchase_date': forms.DateInput(attrs={
                        'type': 'date',
                    }),
        }

class OdometerUpdateForm(forms.Form):
    current_odometer = forms.IntegerField(
        min_value=0,
        label="New odometer reading"
    )


def clean(self):
    cleaned_data = super().clean()

    brand = cleaned_data.get('brand')
    custom_brand = cleaned_data.get('custom_brand')

    if brand == 'other' and not custom_brand:
        self.add_error(
            'custom_brand',
            'Please enter a custom brand.'
        )

    if brand != 'other':
        cleaned_data['custom_brand'] = ''

    return cleaned_data