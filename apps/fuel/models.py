from django.db import models
from django.utils import timezone
from apps.garage.models import Motorcycle
from django.db.models import Q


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

    @property
    def fuel_economy(self):

        if not self.pk:
            return None

        previous_record = FuelRecord.objects.filter(
            motorcycle=self.motorcycle
        ).filter(
            Q(refueling_date__lt=self.refueling_date) |
            Q(refueling_date=self.refueling_date, id__lt=self.id)
        ).order_by(
            '-refueling_date',
            '-id'
        ).first()

        if previous_record is None:
            return None

        distance = self.odometer_reading - previous_record.odometer_reading

        if distance <= 0:
            return None

        return self.fuel_volume * 100 / distance
