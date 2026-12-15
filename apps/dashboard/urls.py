from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.index, name='index'),
    path('graphs/', views.graphs, name='graphs'),
    path('maintenance_records/', views.maintenance_records, name='maintenance_records'),
    path('fuel_records/', views.fuel_records, name='fuel_records'),
    path('activity_records/', views.activity_records, name='activity_records'),
    path('modification_records/', views.modification_records, name='modification_records'),
]
