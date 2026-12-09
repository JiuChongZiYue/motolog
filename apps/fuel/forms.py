from django import forms
from django.utils import timezone

from apps.garage.models import Motorcycle
from .models import FuelRecord


class FuelRecordForm(forms.ModelForm):

    class Meta:
        model = FuelRecord
        fields = [
            'motorcycle',
            'refueling_date',
            'odometer_reading',
            'price_per_liter',
            'total_cost',
            'fuel_station',
            'notes',
        ]

        labels = {
            'motorcycle': 'Motorcycle / 摩托车',
            'refueling_date': 'Refueling Date / 加油日期',
            'odometer_reading': 'Odometer Reading (km) / 当前里程',
            'price_per_liter': 'Price per Liter / 每升油价',
            'total_cost': 'Total Cost / 总金额',
            'fuel_station': 'Fuel Station / 加油站',
            'notes': 'Notes / 备注',
        }

        widgets = {
            'refueling_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'notes': forms.Textarea(
                attrs={'rows': 3}
            ),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)

        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields['motorcycle'].queryset = Motorcycle.objects.filter(
                owner=user
            )

        if not self.instance.pk:
            self.fields['refueling_date'].initial = timezone.localdate()

    def clean_price_per_liter(self):
        price = self.cleaned_data['price_per_liter']

        if price <= 0:
            raise forms.ValidationError(
                'Price per liter must be greater than zero.'
            )

        return price

    def clean_total_cost(self):
        cost = self.cleaned_data['total_cost']

        if cost <= 0:
            raise forms.ValidationError(
                'Total cost must be greater than zero.'
            )

        return cost