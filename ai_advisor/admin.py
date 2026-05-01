from django.contrib import admin
from .models import AIConversation, AISuggestion


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'context_type', 'total_messages', 'created_at']
    list_filter = ['context_type']


@admin.register(AISuggestion)
class AISuggestionAdmin(admin.ModelAdmin):
    list_display = ['user', 'suggestion_type', 'title', 'is_read', 'is_saved', 'created_at']
    list_filter = ['suggestion_type', 'is_read', 'is_saved']
