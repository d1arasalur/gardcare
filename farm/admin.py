from django.contrib import admin
from .models import Farm, Crop, Task, WeatherLog, Technique


@admin.register(Farm)
class FarmAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'farm_type', 'location', 'is_active', 'created_at']
    list_filter = ['farm_type', 'is_active', 'soil_type']
    search_fields = ['name', 'user__username', 'location']


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ['name', 'farm', 'category', 'status', 'planted_date', 'expected_harvest_date']
    list_filter = ['category', 'status', 'season']
    search_fields = ['name', 'variety']


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'farm', 'category', 'priority', 'due_date', 'completed']
    list_filter = ['category', 'priority', 'completed']


@admin.register(WeatherLog)
class WeatherLogAdmin(admin.ModelAdmin):
    list_display = ['farm', 'date', 'temperature_max', 'rainfall_mm']
    list_filter = ['farm']


@admin.register(Technique)
class TechniqueAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'difficulty', 'ai_generated']
    list_filter = ['category', 'difficulty', 'ai_generated']
