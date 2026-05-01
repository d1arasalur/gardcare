from django.db import models
from django.contrib.auth.models import User

class FarmProfile(models.Model):
    FARM_TYPE_CHOICES = [
        ('GARDEN', 'Home Garden'),
        ('VEGETABLE', 'Vegetable Farm'),
        ('FRUIT', 'Fruit Orchard'),
        ('HERB', 'Herb Garden'),
        ('FLOWER', 'Flower Garden'),
        ('MIXED', 'Mixed Farm'),
        ('HYDROPONIC', 'Hydroponic Setup'),
        ('ORGANIC', 'Certified Organic Farm'),
    ]
    SOIL_TYPE_CHOICES = [
        ('CLAY', 'Clay'),
        ('SANDY', 'Sandy'),
        ('LOAMY', 'Loamy'),
        ('SILTY', 'Silty'),
        ('PEATY', 'Peaty'),
        ('CHALKY', 'Chalky'),
        ('UNKNOWN', 'Unknown / Need Testing'),
    ]
    CLIMATE_CHOICES = [
        ('TROPICAL', 'Tropical'),
        ('SUBTROPICAL', 'Subtropical'),
        ('TEMPERATE', 'Temperate'),
        ('ARID', 'Arid / Semi-arid'),
        ('CONTINENTAL', 'Continental'),
        ('MEDITERRANEAN', 'Mediterranean'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='farms')
    name = models.CharField(max_length=200)
    farm_type = models.CharField(max_length=20, choices=FARM_TYPE_CHOICES, default='GARDEN')
    size_sqft = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    location = models.CharField(max_length=300, blank=True)
    soil_type = models.CharField(max_length=20, choices=SOIL_TYPE_CHOICES, default='UNKNOWN')
    climate_zone = models.CharField(max_length=20, choices=CLIMATE_CHOICES, default='TROPICAL')
    description = models.TextField(blank=True)
    established_date = models.DateField(null=True, blank=True)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.user.username})"

    class Meta:
        ordering = ['-created_at']


class Crop(models.Model):
    STATUS_CHOICES = [
        ('PLANNED', 'Planned'),
        ('SEEDED', 'Seeded'),
        ('SPROUTED', 'Sprouted'),
        ('GROWING', 'Growing'),
        ('FLOWERING', 'Flowering'),
        ('HARVESTING', 'Ready to Harvest'),
        ('HARVESTED', 'Harvested'),
        ('FAILED', 'Failed / Removed'),
    ]
    SEASON_CHOICES = [
        ('KHARIF', 'Kharif (Jun-Nov)'),
        ('RABI', 'Rabi (Nov-Apr)'),
        ('ZAID', 'Zaid (Mar-Jun)'),
        ('PERENNIAL', 'Perennial (Year-round)'),
    ]

    farm = models.ForeignKey(FarmProfile, on_delete=models.CASCADE, related_name='crops')
    name = models.CharField(max_length=200)
    variety = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PLANNED')
    season = models.CharField(max_length=20, choices=SEASON_CHOICES, default='KHARIF')
    plant_date = models.DateField(null=True, blank=True)
    expected_harvest_date = models.DateField(null=True, blank=True)
    actual_harvest_date = models.DateField(null=True, blank=True)
    area_sqft = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    quantity_planted = models.IntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)
    image = models.ImageField(upload_to='crops/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.farm.name}"

    class Meta:
        ordering = ['-created_at']


class GrowthLog(models.Model):
    HEALTH_CHOICES = [
        ('EXCELLENT', 'Excellent'),
        ('GOOD', 'Good'),
        ('FAIR', 'Fair'),
        ('POOR', 'Poor'),
        ('CRITICAL', 'Critical'),
    ]

    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='growth_logs')
    date = models.DateField()
    height_cm = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    health_status = models.CharField(max_length=20, choices=HEALTH_CHOICES, default='GOOD')
    notes = models.TextField(blank=True)
    image = models.ImageField(upload_to='growth_logs/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.crop.name} log - {self.date}"

    class Meta:
        ordering = ['-date']


class Technique(models.Model):
    CATEGORY_CHOICES = [
        ('SOIL', 'Soil Management'),
        ('WATER', 'Irrigation & Watering'),
        ('PEST', 'Pest & Disease Control'),
        ('FERTILIZER', 'Fertilization'),
        ('PRUNING', 'Pruning & Training'),
        ('HARVEST', 'Harvesting'),
        ('COMPOSTING', 'Composting'),
        ('PLANTING', 'Planting Methods'),
        ('TECH', 'Smart Farming / Tech'),
        ('ORGANIC', 'Organic Methods'),
    ]
    DIFFICULTY_CHOICES = [
        ('BEGINNER', 'Beginner Friendly'),
        ('INTERMEDIATE', 'Intermediate'),
        ('ADVANCED', 'Advanced'),
        ('EXPERT', 'Expert Level'),
    ]

    title = models.CharField(max_length=300)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='BEGINNER')
    description = models.TextField()
    step_by_step = models.TextField(blank=True, help_text='Steps separated by newlines')
    tools_needed = models.TextField(blank=True)
    best_for_crops = models.CharField(max_length=500, blank=True)
    season_applicable = models.CharField(max_length=200, blank=True)
    video_url = models.URLField(blank=True)
    is_it_friendly = models.BooleanField(default=True, help_text='Suitable for IT background beginners')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['category', 'difficulty']


class AIChat(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_chats')
    session_id = models.CharField(max_length=100, blank=True)
    user_message = models.TextField()
    ai_response = models.TextField()
    context_type = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Chat by {self.user.username} at {self.created_at}"

    class Meta:
        ordering = ['-created_at']


class WeatherLog(models.Model):
    farm = models.ForeignKey(FarmProfile, on_delete=models.CASCADE, related_name='weather_logs')
    date = models.DateField()
    temperature_max = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    temperature_min = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    humidity_percent = models.IntegerField(null=True, blank=True)
    rainfall_mm = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    wind_speed_kmh = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.farm.name} weather - {self.date}"

    class Meta:
        ordering = ['-date']


class Task(models.Model):
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    farm = models.ForeignKey(FarmProfile, on_delete=models.CASCADE, related_name='tasks', null=True, blank=True)
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='tasks', null=True, blank=True)
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM')
    due_date = models.DateField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['due_date', '-priority']
