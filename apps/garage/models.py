from django.db import models

# Create your models here.

from django.conf import settings



# motorcycle model will store information about the motorcycles owned by users. 
# It will have a foreign key to the user model. 

# Fields for brand, model, year, 
# Purchase date, current odometer reading, 
# An image of the motorcycle. 
# It will also have fields for engine number, frame number, and a license plate number.


class Motorcycle(models.Model):
    
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='motorcycles'
    )

    brand = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.PositiveIntegerField()

    purchase_date = models.DateField(
        null=True,
        blank=True
    )

    current_odometer = models.PositiveIntegerField(default=0)

    image = models.ImageField(
        upload_to='motorcycles/',
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)



    engine_number = models.CharField(
        max_length=50,
        blank=True
    )

    frame_number = models.CharField(
        max_length=50,
        blank=True
    )

    license_plate = models.CharField(
        max_length=20,
        blank=True
    )



    

    def __str__(self):
        return f"{self.year} {self.brand} {self.model}"
