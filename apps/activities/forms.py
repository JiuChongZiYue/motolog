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

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)

        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields['motorcycle'].queryset = Motorcycle.objects.filter(
                owner=user
            )