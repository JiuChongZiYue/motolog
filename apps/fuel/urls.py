from django.urls import path
from . import views

app_name = 'fuel'

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_fuel_record, name='add_fuel_record'),
]