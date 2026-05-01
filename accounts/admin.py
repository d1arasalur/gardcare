from django.contrib import admin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'previous_background', 'experience_level', 'primary_interest', 'location']
    list_filter = ['previous_background', 'experience_level', 'primary_interest']
    search_fields = ['user__username', 'user__email', 'location']
