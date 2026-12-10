from django.contrib import admin
from .models import Activity


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'category',
        'date',
        'motorcycle',
        'owner',
        'cost',
    )

    list_filter = ('category', 'date')

    search_fields = (
        'title',
        'location',
        'description',
    )

    ordering = ('-date',)