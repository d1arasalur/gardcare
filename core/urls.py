from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Farms
    path('farms/', views.farm_list, name='farm_list'),
    path('farms/<int:pk>/', views.farm_detail, name='farm_detail'),
    path('farms/<int:pk>/edit/', views.farm_edit, name='farm_edit'),
    path('farms/<int:pk>/delete/', views.farm_delete, name='farm_delete'),
    
    # Crops
    path('crops/', views.crop_list, name='crop_list'),
    path('crops/<int:pk>/', views.crop_detail, name='crop_detail'),
    path('crops/<int:pk>/edit/', views.crop_edit, name='crop_edit'),
    path('crops/<int:pk>/delete/', views.crop_delete, name='crop_delete'),
    
    # Techniques
    path('techniques/', views.techniques, name='techniques'),
    path('techniques/<int:pk>/', views.technique_detail, name='technique_detail'),
    
    # AI Assistant
    path('ai/', views.ai_assistant, name='ai_assistant'),
    path('api/ai-chat/', views.ai_chat_api, name='ai_chat_api'),
    
    # Tasks
    path('tasks/', views.tasks, name='tasks'),
    path('tasks/<int:pk>/toggle/', views.task_toggle, name='task_toggle'),
    path('tasks/<int:pk>/delete/', views.task_delete, name='task_delete'),
    
    # Weather
    path('weather/', views.weather, name='weather'),
]
