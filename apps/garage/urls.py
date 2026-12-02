from django.urls import path
from . import views

app_name = 'garage'

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_motorcycle, name='add_motorcycle'),
    path('<int:pk>/edit/', views.update_motorcycle, name='update_motorcycle'),
    path('<int:pk>/delete/', views.delete_motorcycle, name='delete_motorcycle'),
    path('<int:pk>/', views.motorcycle_detail, name='motorcycle_detail'),
]