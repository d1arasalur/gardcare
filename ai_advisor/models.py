from django.db import models
from django.contrib.auth.models import User
import json


class AIConversation(models.Model):
    CONTEXT_CHOICES = [
        ('general', 'General Farming Advice'),
        ('crop', 'Crop Specific'),
        ('pest', 'Pest & Disease'),
        ('soil', 'Soil Health'),
        ('water', 'Water Management'),
        ('weather', 'Weather Advisory'),
        ('technique', 'Farming Techniques'),
        ('transition', 'IT to Agriculture Transition'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_conversations')
    title = models.CharField(max_length=300, blank=True)
    context_type = models.CharField(max_length=20, choices=CONTEXT_CHOICES, default='general')
    messages_json = models.TextField(default='[]')
    total_messages = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.username} - {self.title or 'Untitled'}"

    def get_messages(self):
        try:
            return json.loads(self.messages_json)
        except:
            return []

    def add_message(self, role, content):
        msgs = self.get_messages()
        msgs.append({'role': role, 'content': content})
        self.messages_json = json.dumps(msgs)
        self.total_messages = len(msgs)
        self.save()

    def get_last_messages(self, n=10):
        msgs = self.get_messages()
        return msgs[-n:] if len(msgs) > n else msgs


class AISuggestion(models.Model):
    SUGGESTION_TYPE_CHOICES = [
        ('planting_schedule', 'Planting Schedule'),
        ('pest_alert', 'Pest Alert'),
        ('soil_improvement', 'Soil Improvement'),
        ('weather_advisory', 'Weather Advisory'),
        ('technique', 'Technique Recommendation'),
        ('crop_rotation', 'Crop Rotation'),
        ('fertilizer', 'Fertilizer Recommendation'),
        ('harvest_time', 'Harvest Timing'),
        ('transition_tip', 'IT Transition Tip'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_suggestions')
    suggestion_type = models.CharField(max_length=30, choices=SUGGESTION_TYPE_CHOICES)
    title = models.CharField(max_length=300)
    content = models.TextField()
    crop_name = models.CharField(max_length=200, blank=True)
    is_read = models.BooleanField(default=False)
    is_saved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.suggestion_type} - {self.user.username}"
