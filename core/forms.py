from django import forms
from .models import FarmProfile, Crop, GrowthLog, WeatherLog, Task

class FarmProfileForm(forms.ModelForm):
    class Meta:
        model = FarmProfile
        fields = ['name', 'farm_type', 'size_sqft', 'location', 'soil_type',
                  'climate_zone', 'description', 'established_date', 'is_primary']
        widgets = {
            'established_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class CropForm(forms.ModelForm):
    class Meta:
        model = Crop
        fields = ['name', 'variety', 'status', 'season', 'plant_date',
                  'expected_harvest_date', 'area_sqft', 'quantity_planted', 'notes', 'image']
        widgets = {
            'plant_date': forms.DateInput(attrs={'type': 'date'}),
            'expected_harvest_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

class GrowthLogForm(forms.ModelForm):
    class Meta:
        model = GrowthLog
        fields = ['date', 'height_cm', 'health_status', 'notes', 'image']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

class WeatherLogForm(forms.ModelForm):
    class Meta:
        model = WeatherLog
        fields = ['date', 'temperature_max', 'temperature_min', 'humidity_percent',
                  'rainfall_mm', 'wind_speed_kmh', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'priority', 'due_date', 'farm', 'crop']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 2}),
        }
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['farm'].queryset = FarmProfile.objects.filter(user=user)
            self.fields['crop'].queryset = Crop.objects.filter(farm__user=user)
        self.fields['farm'].required = False
        self.fields['crop'].required = False
