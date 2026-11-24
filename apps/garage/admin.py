from django.contrib import admin
from .models import Motorcycle


@admin.register(Motorcycle)
class MotorcycleAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'brand',
        'model',
        'year',
        'owner',
        'current_odometer',
    )

    list_filter = ('brand', 'year')

    search_fields = (
        'brand',
        'model',
        'license_plate',
        'frame_number',
    )