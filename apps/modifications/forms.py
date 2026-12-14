from django import forms
from django.core.exceptions import ValidationError
from apps.garage.models import Motorcycle
from .models import Modification


class ModificationForm(forms.ModelForm):

    class Meta:
        model = Modification

        fields = [
            'motorcycle',
            'title',
            'category',
            'modification_date',
            'brand',
            'product_name',
            'parts_cost',
            'labor_cost',
            'shop',
            'odometer_reading',
            'is_installed',
            'removal_date',
            'description',
        ]

        labels = {
            'motorcycle': 'Motorcycle / 摩托车',
            'title': 'Modification Title / 改装项目名称',
            'category': 'Category / 改装类别',
            'modification_date': 'Installation Date / 安装日期',
            'brand': 'Brand / 品牌',
            'product_name': 'Product Name / 产品名称',
            'parts_cost': 'Parts Cost / 配件费用',
            'labor_cost': 'Labor Cost / 工时费用',
            'shop': 'Installation Shop / 安装店铺',
            'odometer_reading': 'Odometer Reading (km) / 安装时里程',
            'is_installed': 'Currently Installed / 当前是否已安装',
            'removal_date': 'Removal Date / 拆除日期',
            'description': 'Description / 详细描述',
        }

        widgets = {
            'modification_date': forms.DateInput(attrs={
                'type': 'date',
            }),
            'removal_date': forms.DateInput(attrs={
                'type': 'date',
            }),
            'parts_cost': forms.NumberInput(attrs={
                'step': '0.01',
                'min': '0',
                'placeholder': 'e.g. 2800.00',
            }),
            'labor_cost': forms.NumberInput(attrs={
                'step': '0.01',
                'min': '0',
                'placeholder': 'e.g. 150.00',
            }),
            'odometer_reading': forms.NumberInput(attrs={
                'min': '0',
                'placeholder': 'e.g. 5200',
            }),
            'description': forms.Textarea(attrs={
                'rows': 4,
            }),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields['motorcycle'].queryset = Motorcycle.objects.filter(
                owner=user
            )

    def clean(self):
        cleaned_data = super().clean()

        modification_date = cleaned_data.get('modification_date')
        removal_date = cleaned_data.get('removal_date')
        is_installed = cleaned_data.get('is_installed')

        if modification_date and removal_date:
            if removal_date < modification_date:
                self.add_error(
                    'removal_date',
                    'Removal date cannot be earlier than installation date.'
                )

        if removal_date and is_installed:
            self.add_error(
                'is_installed',
                'A modification with a removal date cannot be marked as installed.'
            )

        if is_installed is False and not removal_date:
            self.add_error(
                'removal_date',
                'Please provide a removal date for a removed modification.'
            )

        return cleaned_data