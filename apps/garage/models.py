from django.db import models

# Create your models here.

from django.conf import settings
from pathlib import Path
from uuid import uuid4
from django.utils.text import slugify
from apps.core.validators import validate_image_size



# motorcycle model will store information about the motorcycles owned by users. 
# It will have a foreign key to the user model. 

# Fields for brand, model, year, 
# Purchase date, current odometer reading, 
# An image of the motorcycle. 
# It will also have fields for engine number, frame number, and a license plate number.


def motorcycle_image_path(instance, filename):
    extension = Path(filename).suffix.lower()

    brand = slugify(instance.brand) or 'motorcycle'
    model = slugify(instance.model) or 'model'

    unique_id = uuid4().hex[:8]

    return (
        f'motorcycles/'
        f'user_{instance.owner_id}_{brand}_{model}_{unique_id}{extension}'
    )






MOTORCYCLE_BRANDS = [
    ('cfmoto', 'CFMOTO / 春风'),
    ('honda', 'Honda / 本田'),
    ('yamaha', 'Yamaha / 雅马哈'),
    ('kawasaki', 'Kawasaki / 川崎'),
    ('suzuki', 'Suzuki / 铃木'),
    ('bmw', 'BMW Motorrad / 宝马'),
    ('ktm', 'KTM'),
    ('triumph', 'Triumph / 凯旋'),
    ('ducati', 'Ducati / 杜卡迪'),
    ('harley_davidson', 'Harley-Davidson / 哈雷'),
    ('aprilia', 'Aprilia / 阿普利亚'),
    ('benelli', 'Benelli / 贝纳利'),
    ('qjmotor', 'QJMOTOR / 钱江'),
    ('zontes', 'Zontes / 升仕'),
    ('voge', 'VOGE / 无极'),
    ('kove', 'KOVE / 凯越'),
    ('benda', 'Benda / 奔达'),
    ('haojue', 'Haojue / 豪爵'),
    ('other', 'Other / 其他'),
]

class Motorcycle(models.Model):

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='motorcycles'
    )

    brand = models.CharField(
        max_length=30,
        choices=MOTORCYCLE_BRANDS,
    )

    custom_brand = models.CharField(
        max_length=100,
        blank=True,
    )

    model = models.CharField(max_length=100)

    year = models.PositiveIntegerField()

    purchase_date = models.DateField(
        null=True,
        blank=True
    )

    current_odometer = models.PositiveIntegerField(default=0)

    image = models.ImageField(
        upload_to=motorcycle_image_path,
        null=True,
        blank=True,
        validators=[validate_image_size]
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
        brand_name = (
            self.custom_brand
            if self.brand == 'other'
            else self.get_brand_display()
        )
        return f"{self.year} {brand_name} {self.model}"
