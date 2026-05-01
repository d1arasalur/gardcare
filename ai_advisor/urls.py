from django.urls import path
from . import views

app_name = 'ai_advisor'

urlpatterns = [
    path('', views.ai_chat, name='chat'),
    path('conversation/', views.ai_conversation, name='new_conversation'),
    path('conversation/<int:pk>/', views.ai_conversation, name='conversation'),
    path('conversation/<int:pk>/delete/', views.delete_conversation, name='delete_conversation'),
    path('quick-suggestion/', views.get_quick_suggestion, name='quick_suggestion'),
    path('suggestions/', views.suggestions_list, name='suggestions'),
    path('suggestions/<int:pk>/toggle-save/', views.toggle_save_suggestion, name='toggle_save'),
]
