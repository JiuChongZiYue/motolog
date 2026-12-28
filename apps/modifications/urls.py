from django.urls import path
from . import views

app_name = 'modifications'

urlpatterns = [
    path('', views.index, name='index'),
    path('all/', views.all_modifications, name='all_modifications'),
    path('<int:pk>/add/', views.add_modification, name='add_modification'),
    path('<int:pk>/edit/', views.edit_modification, name='edit_modification'),
    path('<int:pk>/delete/', views.delete_modification, name='delete_modification'),
    path('<int:pk>/modification_list/', views.modification_list, name='modification_list'),
    path('<int:pk>/quota_confirmation/', views.quota_confirmation, name='quota_confirmation'),
]
