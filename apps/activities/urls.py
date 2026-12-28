from django.urls import path
from . import views

app_name = 'activities'

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_activity, name='add_activity'),
    path('<int:pk>/edit/', views.edit_activity, name='edit_activity'),
    path('<int:pk>/delete/', views.delete_activity, name='delete_activity'),
    path('quota_confirmation/', views.quota_confirmation, name='quota_confirmation'),    
]