from django.urls import path
from . import views

app_name = 'modifications'

urlpatterns = [
    path('', views.index, name='index'),
    path('add/', views.add_modification, name='add_modification'),
    path('<int:pk>/edit/', views.edit_modification, name='edit_modification'),
    path('<int:pk>/delete/', views.delete_modification, name='delete_modification'),
]
