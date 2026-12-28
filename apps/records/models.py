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

    MAINTENANCE_TYPES = [
        ('both_oil_and_filter', 'Engine Oil and Filter Replacement / 更换发动机机油和滤芯'),
        ('oil_change', 'Oil Change / 更换机油'),
        ('oil_filter', 'Oil Filter Replacement / 更换机油滤芯'),
        ('chain_service', 'Chain Cleaning & Lubrication / 链条清洁与润滑'),
        ('chain_replacement', 'Chain Replacement / 更换链条'),
        ('brake_pads', 'Brake Pad Replacement / 更换刹车片'),
        ('brake_fluid', 'Brake Fluid Replacement / 更换刹车油'),
        ('tire_replacement', 'Tire Replacement / 更换轮胎'),
        ('air_filter', 'Air Filter Replacement / 更换空气滤芯'),
        ('coolant', 'Coolant Replacement / 更换冷却液'),
        ('spark_plugs', 'Spark Plug Replacement / 更换火花塞'),
        ('inspection', 'General Inspection / 常规检查'),
        ('cleaning', 'Car Washing / 清洗与洗车'),
        ('other', 'Other / 其他'),
    ]

    maintenance_type = models.CharField(
        max_length=50,
        choices=MAINTENANCE_TYPES
    )

    custom_maintenance_type = models.CharField(
        max_length=150,
        blank=True
    )


    description = models.TextField(blank=True)

    parts_cost = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    labor_cost = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)


    @property
    def total_cost(self):
        return (self.parts_cost or 0) + (self.labor_cost or 0)

    
    def __str__(self):
        return f"{self.motorcycle} - {self.maintenance_type} on {self.maintenance_date} at {self.odometer_reading} - ${self.cost}\n{self.description}"