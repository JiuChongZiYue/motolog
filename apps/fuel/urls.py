from django.urls import path
from . import views


app_name = 'fuel'

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_fuel_record, name='add_fuel_record'),
    path('<int:pk>/edit/',views.edit_fuel_record,name='edit_fuel_record'),
    path('<int:pk>/delete/',views.delete_fuel_record,name='delete_fuel_record'),
    path('<int:pk>/quota_confirmation/', views.quota_confirmation, name='quota_confirmation'),
]