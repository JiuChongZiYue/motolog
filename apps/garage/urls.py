from django.urls import path
from . import views

app_name = 'garage'

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_motorcycle, name='add_motorcycle'),
]