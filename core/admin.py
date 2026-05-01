from django.contrib import admin
from .models import FarmProfile, Crop, GrowthLog, Technique, AIChat, WeatherLog, Task

@admin.register(FarmProfile)
class FarmAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'farm_type', 'soil_type', 'climate_zone', 'created_at']
    list_filter = ['farm_type', 'soil_type', 'climate_zone']
    search_fields = ['name', 'user__username']

@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ['name', 'farm', 'status', 'season', 'plant_date']
    list_filter = ['status', 'season']
    search_fields = ['name', 'farm__name']

@admin.register(Technique)
class TechniqueAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'difficulty', 'is_it_friendly']
    list_filter = ['category', 'difficulty', 'is_it_friendly']
    search_fields = ['title', 'description']

@admin.register(AIChat)
class AIChatAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at']
    search_fields = ['user__username', 'user_message']

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'priority', 'due_date', 'is_completed']
    list_filter = ['priority', 'is_completed']

admin.site.register(GrowthLog)
admin.site.register(WeatherLog)
