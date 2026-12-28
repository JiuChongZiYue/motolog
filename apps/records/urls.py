from django.urls import path
from . import views

app_name = 'records'

urlpatterns = [
    path('', views.index, name='index'),
    path('<int:pk>/view_records/', views.view_records, name='view_records'),
    path('<int:pk>/add_record/', views.add_record, name='add_record'),
    path('view_all_records/', views.view_all_records, name='view_all_records'),
    path('update_record/<int:pk>/', views.update_record, name='update_record'),
    path('delete_record/<int:pk>/', views.delete_record, name='delete_record'),
    path('<int:pk>/quota_confirmation/', views.quota_confirmation, name='quota_confirmation'),
]