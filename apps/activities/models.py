from django.db import models
from django.conf import settings
from apps.garage.models import Motorcycle


ACTIVITY_CATEGORIES = [
    ('leisure_ride', 'Leisure Ride / 休闲骑行'),
    ('mountain_ride', 'Mountain Ride / 山路骑行'),
    ('group_ride', 'Group Ride / 组队骑行'),
    ('day_trip', 'Day Trip / 一日骑行'),
    ('road_trip', 'Road Trip / 长途摩旅'),
    ('commuting', 'Commuting / 日常通勤'),
    ('off_road', 'Adventure / Off-road / 越野骑行'),
    ('camping', 'Motorcycle Camping / 摩托车露营'),
    ('track_day', 'Track Day / 赛道日'),
    ('training', 'Riding Course / Training / 骑行培训'),
    ('competition', 'Competition / Racing / 摩托车竞赛'),
    ('meetup', 'Motorcycle Meetup / 摩友聚会'),
    ('rally', 'Motorcycle Rally / Festival / 摩托车集会'),
    ('charity', 'Charity Ride / 公益骑行'),
    ('exhibition', 'Motorcycle Show / Exhibition / 摩托车展览'),
    ('other', 'Other / 其他'),
]


class Activity(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='activities'
    )
    title = models.CharField(max_length=150)
    category = models.CharField(max_length=30, choices=ACTIVITY_CATEGORIES)
    date = models.DateField()

    motorcycle = models.ForeignKey(
        Motorcycle,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activities'
    )

    location = models.CharField(max_length=200, blank=True)
    distance = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    
    duration = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Duration in hours. For example, 3.5 means 3 hours and 30 minutes.'
    )

    cost = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.date}"
