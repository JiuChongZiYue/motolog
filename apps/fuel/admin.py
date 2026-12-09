from django.contrib import admin
from .models import FuelRecord


@admin.register(FuelRecord)
class FuelRecordAdmin(admin.ModelAdmin):
    list_display = (
        'motorcycle',
        'refueling_date',
        'odometer_reading',
        'price_per_liter',
        'total_cost',
    )

    list_filter = (
        'refueling_date',
        'motorcycle',
    )

    search_fields = (
        'motorcycle__brand',
        'motorcycle__model',
        'fuel_station',
    )

    ordering = ('-refueling_date', '-id')