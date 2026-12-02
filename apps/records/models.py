from django.db import models
from apps.garage.models import Motorcycle


class MaintenanceRecord(models.Model):

    motorcycle = models.ForeignKey(
        Motorcycle,
        on_delete=models.CASCADE,
        related_name='maintenance_records'
    )

    maintenance_date = models.DateField()

    odometer_reading = models.PositiveIntegerField()

    maintenance_type = models.CharField(max_length=100)

    description = models.TextField(blank=True)

    cost = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.motorcycle} - {self.maintenance_type} on {self.maintenance_date} at {self.odometer_reading} - ${self.cost}\n{self.description}"