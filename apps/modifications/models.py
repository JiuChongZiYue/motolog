from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from apps.garage.models import Motorcycle


MODIFICATION_CATEGORIES = [
    ('engine', 'Engine & Performance / 发动机与性能'),
    ('exhaust', 'Exhaust System / 排气系统'),
    ('intake', 'Air Intake System / 进气系统'),
    ('ecu', 'ECU & Electronics / 电控与电子设备'),
    ('suspension', 'Suspension / 悬挂系统'),
    ('brakes', 'Braking System / 制动系统'),
    ('wheels_tires', 'Wheels & Tires / 轮毂与轮胎'),
    ('controls', 'Controls & Handlebars / 操控与把手'),
    ('lighting', 'Lighting / 灯光系统'),
    ('bodywork', 'Bodywork & Appearance / 外观与覆盖件'),
    ('protection', 'Protection & Safety / 防护与安全'),
    ('comfort', 'Comfort & Ergonomics / 舒适性与人体工学'),
    ('electronics', 'Electronic Accessories / 电子配件'),
    ('other', 'Other / 其他'),
]


class Modification(models.Model):

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='modifications'
    )

    motorcycle = models.ForeignKey(
        Motorcycle,
        on_delete=models.CASCADE,
        related_name='modifications'
    )

    title = models.CharField(max_length=150)

    category = models.CharField(
        max_length=30,
        choices=MODIFICATION_CATEGORIES
    )

    modification_date = models.DateField()

    brand = models.CharField(max_length=100, blank=True)

    product_name = models.CharField(max_length=150, blank=True)

    parts_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    labor_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    shop = models.CharField(max_length=150, blank=True)

    odometer_reading = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    is_installed = models.BooleanField(default=True)

    removal_date = models.DateField(
        null=True,
        blank=True
    )

    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def total_cost(self):
        return (self.parts_cost or 0) + (self.labor_cost or 0)

    def clean(self):
        super().clean()

        if self.removal_date and self.removal_date < self.modification_date:
            raise ValidationError({
                'removal_date': 'Removal date cannot be earlier than installation date.'
            })

        if self.removal_date and self.is_installed:
            raise ValidationError({
                'is_installed': 'A modification with a removal date cannot be marked as installed.'
            })

        if not self.is_installed and not self.removal_date:
            raise ValidationError({
                'removal_date': 'Please provide a removal date for a removed modification.'
            })

        if self.parts_cost is not None and self.parts_cost < 0:
            raise ValidationError({
                'parts_cost': 'Parts cost cannot be negative.'
            })

        if self.labor_cost is not None and self.labor_cost < 0:
            raise ValidationError({
                'labor_cost': 'Labor cost cannot be negative.'
            })

    def __str__(self):
        
        return f"{self.is_installed} - {self.motorcycle} - {self.title} - {self.category}"
