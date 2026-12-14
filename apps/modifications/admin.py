from django.contrib import admin
from .models import Modification


@admin.register(Modification)
class ModificationAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'motorcycle',
        'category',
        'modification_date',
        'total_cost',
        'is_installed',
    )

    list_filter = (
        'category',
        'is_installed',
        'modification_date',
    )

    search_fields = (
        'title',
        'brand',
        'product_name',
        'motorcycle__model',
    )

    ordering = ('-modification_date',)