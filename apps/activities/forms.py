from django import forms
from apps.garage.models import Motorcycle
from .models import Activity


class ActivityForm(forms.ModelForm):
    class Meta:
        model = Activity

        fields = [
            'title',
            'category',
            'date',
            'motorcycle',
            'location',
            'distance',
            'duration',
            'cost',
            'description',
        ]

        labels = {
            'duration': 'Duration (Hours)',
        }

        widgets = {
            'duration': forms.NumberInput(attrs={
                'step': 'any',
                'min': '0.01',
                'placeholder': 'e.g. 3.5',
            }),


            'date': forms.DateInput(attrs={
                'type': 'date',
            }),           
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)

        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields['motorcycle'].queryset = Motorcycle.objects.filter(
                owner=user
            )