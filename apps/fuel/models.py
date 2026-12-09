from django.db import models
from django.utils import timezone
from apps.garage.models import Motorcycle


class FuelRecord(models.Model):

    motorcycle = models.ForeignKey(
        Motorcycle,
        on_delete=models.CASCADE,
        related_name='fuel_records'
    )

    refueling_date = models.DateField(
        default=timezone.localdate
    )

    odometer_reading = models.PositiveIntegerField()

    price_per_liter = models.DecimalField(
        max_digits=6,
        decimal_places=3
    )

    total_cost = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    fuel_station = models.CharField(
        max_length=150,
        blank=True
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def fuel_volume(self):
        return self.total_cost / self.price_per_liter

    def __str__(self):
        return (
            f"{self.motorcycle}   -"
            f"{self.refueling_date}   -"
            f"{self.fuel_volume:.2f} L  -"
            # f"{self.price_per_liter}$/L  -"
            f"TOTAL: ${self.total_cost}  "
        )