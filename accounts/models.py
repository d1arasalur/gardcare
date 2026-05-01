from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    BACKGROUND_CHOICES = [
        ('IT', 'Information Technology'),
        ('ENGINEERING', 'Engineering'),
        ('FINANCE', 'Finance'),
        ('HEALTHCARE', 'Healthcare'),
        ('EDUCATION', 'Education'),
        ('OTHER', 'Other'),
    ]
    EXPERIENCE_CHOICES = [
        ('BEGINNER', 'Complete Beginner'),
        ('SOME', 'Some Experience (< 1 year)'),
        ('INTERMEDIATE', 'Intermediate (1-3 years)'),
        ('EXPERIENCED', 'Experienced (3+ years)'),
    ]
    INTEREST_CHOICES = [
        ('GARDENING', 'Home Gardening'),
        ('FARMING', 'Commercial Farming'),
        ('ORGANIC', 'Organic Farming'),
        ('HYDROPONICS', 'Hydroponics'),
        ('PERMACULTURE', 'Permaculture'),
        ('MIXED', 'Mixed / Not Sure Yet'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    previous_background = models.CharField(max_length=20, choices=BACKGROUND_CHOICES, default='IT')
    experience_level = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, default='BEGINNER')
    primary_interest = models.CharField(max_length=20, choices=INTEREST_CHOICES, default='GARDENING')
    location = models.CharField(max_length=200, blank=True)
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

    @property
    def full_name(self):
        return f"{self.user.first_name} {self.user.last_name}".strip() or self.user.username


# ── Auto-create profile whenever a User is created ──
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    try:
        instance.profile.save()
    except UserProfile.DoesNotExist:
        UserProfile.objects.create(user=instance)