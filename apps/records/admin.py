# Register your models here.
from django.contrib import admin
from .models import MaintenanceRecord


@admin.register(MaintenanceRecord)
class MaintenanceRecordAdmin(admin.ModelAdmin):

    list_display = (
        'motorcycle',
        'maintenance_date',
        'maintenance_type',
        'odometer_reading',
        'parts_cost',
        'labor_cost',
    )
    
    search_fields = (
        'maintenance_type',
        'motorcycle__brand',
        'motorcycle__model',
    )

    list_filter = (
        'maintenance_type',
        'maintenance_date',
    )