from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Farm(models.Model):
    FARM_TYPE_CHOICES = [
        ('garden', 'Home Garden'),
        ('terrace', 'Terrace Garden'),
        ('field', 'Open Field Farm'),
        ('greenhouse', 'Greenhouse'),
        ('hydroponics', 'Hydroponics'),
        ('organic', 'Organic Farm'),
        ('mixed', 'Mixed Farming'),
    ]
    SOIL_TYPE_CHOICES = [
        ('sandy', 'Sandy'),
        ('clay', 'Clay'),
        ('loamy', 'Loamy'),
        ('silt', 'Silt'),
        ('peaty', 'Peaty'),
        ('chalky', 'Chalky'),
        ('unknown', 'Unknown'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='farms')
    name = models.CharField(max_length=200)
    farm_type = models.CharField(max_length=20, choices=FARM_TYPE_CHOICES, default='garden')
    description = models.TextField(blank=True)
    location = models.CharField(max_length=300, blank=True)
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    size_value = models.FloatField(default=0, help_text="Numeric size")
    size_unit = models.CharField(max_length=20, default='sq_ft', choices=[
        ('sq_ft', 'Square Feet'), ('sq_m', 'Square Meters'),
        ('acres', 'Acres'), ('hectares', 'Hectares'),
    ])
    soil_type = models.CharField(max_length=20, choices=SOIL_TYPE_CHOICES, default='unknown')
    soil_ph = models.FloatField(blank=True, null=True, help_text="pH value 0-14")
    irrigation_type = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.user.username})"

    @property
    def active_crops_count(self):
        return self.crops.filter(status__in=['planted', 'growing', 'flowering']).count()

    @property
    def pending_tasks_count(self):
        return self.tasks.filter(completed=False).count()


class Crop(models.Model):
    STATUS_CHOICES = [
        ('planned', 'Planned'),
        ('seeded', 'Seeded'),
        ('planted', 'Planted'),
        ('growing', 'Growing'),
        ('flowering', 'Flowering'),
        ('fruiting', 'Fruiting'),
        ('harvested', 'Harvested'),
        ('failed', 'Failed'),
    ]
    CATEGORY_CHOICES = [
        ('vegetable', 'Vegetable'),
        ('fruit', 'Fruit'),
        ('grain', 'Grain/Cereal'),
        ('herb', 'Herb/Spice'),
        ('flower', 'Flower'),
        ('tree', 'Tree'),
        ('root', 'Root Vegetable'),
        ('legume', 'Legume'),
        ('other', 'Other'),
    ]
    SEASON_CHOICES = [
        ('kharif', 'Kharif (Monsoon)'),
        ('rabi', 'Rabi (Winter)'),
        ('zaid', 'Zaid (Summer)'),
        ('perennial', 'Perennial'),
        ('year_round', 'Year Round'),
    ]

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='crops')
    name = models.CharField(max_length=200)
    variety = models.CharField(max_length=200, blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='vegetable')
    season = models.CharField(max_length=20, choices=SEASON_CHOICES, default='year_round')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')
    planted_date = models.DateField(blank=True, null=True)
    expected_harvest_date = models.DateField(blank=True, null=True)
    actual_harvest_date = models.DateField(blank=True, null=True)
    area_planted = models.FloatField(default=0, help_text="Area in sq ft or sq m")
    quantity_planted = models.IntegerField(default=1)
    yield_amount = models.FloatField(default=0, help_text="Yield in kg")
    water_requirement = models.CharField(max_length=100, blank=True, help_text="e.g., Low, Medium, High")
    fertilizer_used = models.TextField(blank=True)
    pesticide_used = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    image = models.ImageField(upload_to='crops/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-planted_date', '-created_at']

    def __str__(self):
        return f"{self.name} - {self.farm.name}"

    @property
    def days_since_planted(self):
        if self.planted_date:
            return (timezone.now().date() - self.planted_date).days
        return 0

    @property
    def days_to_harvest(self):
        if self.expected_harvest_date:
            return (self.expected_harvest_date - timezone.now().date()).days
        return None

    @property
    def progress_percent(self):
        if self.planted_date and self.expected_harvest_date:
            total = (self.expected_harvest_date - self.planted_date).days
            elapsed = self.days_since_planted
            if total > 0:
                return min(100, int((elapsed / total) * 100))
        return 0


class Task(models.Model):
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    CATEGORY_CHOICES = [
        ('watering', 'Watering'),
        ('fertilizing', 'Fertilizing'),
        ('pruning', 'Pruning'),
        ('harvesting', 'Harvesting'),
        ('planting', 'Planting'),
        ('pest_control', 'Pest Control'),
        ('soil_prep', 'Soil Preparation'),
        ('weeding', 'Weeding'),
        ('other', 'Other'),
    ]

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='tasks')
    crop = models.ForeignKey(Crop, on_delete=models.SET_NULL, blank=True, null=True, related_name='tasks')
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    due_date = models.DateField(blank=True, null=True)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(blank=True, null=True)
    ai_generated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['completed', 'due_date', '-priority']

    def __str__(self):
        return f"{self.title} - {self.farm.name}"

    def mark_complete(self):
        self.completed = True
        self.completed_at = timezone.now()
        self.save()


class WeatherLog(models.Model):
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='weather_logs')
    date = models.DateField(default=timezone.now)
    temperature_min = models.FloatField(blank=True, null=True)
    temperature_max = models.FloatField(blank=True, null=True)
    rainfall_mm = models.FloatField(default=0)
    humidity_percent = models.FloatField(blank=True, null=True)
    wind_speed = models.FloatField(blank=True, null=True)
    weather_condition = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        unique_together = ['farm', 'date']

    def __str__(self):
        return f"{self.farm.name} - {self.date}"


class Technique(models.Model):
    CATEGORY_CHOICES = [
        ('soil', 'Soil Management'),
        ('water', 'Water Management'),
        ('pest', 'Pest Control'),
        ('organic', 'Organic Farming'),
        ('tech', 'Smart Farming'),
        ('harvest', 'Harvest & Storage'),
        ('fertilizer', 'Fertilization'),
        ('crop_rotation', 'Crop Rotation'),
        ('composting', 'Composting'),
        ('general', 'General'),
    ]
    DIFFICULTY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    title = models.CharField(max_length=300)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='general')
    difficulty = models.CharField(max_length=15, choices=DIFFICULTY_CHOICES, default='beginner')
    suitable_for = models.CharField(max_length=300, blank=True, help_text="IT backgrounds this suits")
    tools_needed = models.TextField(blank=True)
    estimated_cost = models.CharField(max_length=100, blank=True)
    time_required = models.CharField(max_length=100, blank=True)
    benefits = models.TextField(blank=True)
    ai_generated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['category', 'difficulty']

    def __str__(self):
        return self.title
