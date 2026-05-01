from django.urls import path
from . import views

app_name = 'farm'

urlpatterns = [
    path('', views.farm_list, name='farm_list'),
    path('create/', views.farm_create, name='farm_create'),
    path('<int:pk>/', views.farm_detail, name='farm_detail'),
    path('<int:pk>/edit/', views.farm_edit, name='farm_edit'),
    path('<int:pk>/delete/', views.farm_delete, name='farm_delete'),
    path('<int:farm_pk>/crops/add/', views.crop_create, name='crop_create'),
    path('crops/<int:pk>/', views.crop_detail, name='crop_detail'),
    path('crops/<int:pk>/edit/', views.crop_edit, name='crop_edit'),
    path('crops/<int:pk>/delete/', views.crop_delete, name='crop_delete'),
    path('<int:farm_pk>/tasks/add/', views.task_create, name='task_create'),
    path('tasks/<int:pk>/toggle/', views.task_toggle, name='task_toggle'),
    path('tasks/<int:pk>/delete/', views.task_delete, name='task_delete'),
    path('<int:farm_pk>/weather/add/', views.weather_log_add, name='weather_log_add'),
    path('techniques/', views.techniques_list, name='techniques'),
    path('api/<int:farm_pk>/crops/', views.get_farm_crops_json, name='farm_crops_api'),
]
