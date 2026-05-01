from django import forms
from .models import Farm, Crop, Task, WeatherLog


class FarmForm(forms.ModelForm):
    class Meta:
        model = Farm
        fields = ['name', 'farm_type', 'description', 'location', 'size_value', 'size_unit',
                  'soil_type', 'soil_ph', 'irrigation_type']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'My Green Farm'}),
            'farm_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City, State'}),
            'size_value': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'size_unit': forms.Select(attrs={'class': 'form-select'}),
            'soil_type': forms.Select(attrs={'class': 'form-select'}),
            'soil_ph': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'min': '0', 'max': '14'}),
            'irrigation_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Drip irrigation'}),
        }


class CropForm(forms.ModelForm):
    class Meta:
        model = Crop
        fields = ['name', 'variety', 'category', 'season', 'status', 'planted_date',
                  'expected_harvest_date', 'area_planted', 'quantity_planted',
                  'water_requirement', 'fertilizer_used', 'notes', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Tomato'}),
            'variety': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Cherry Tomato'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'season': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'planted_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expected_harvest_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'area_planted': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'quantity_planted': forms.NumberInput(attrs={'class': 'form-control'}),
            'water_requirement': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Medium - 2L/day'}),
            'fertilizer_used': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'category', 'priority', 'due_date', 'crop']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Task title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'crop': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        farm = kwargs.pop('farm', None)
        super().__init__(*args, **kwargs)
        if farm:
            self.fields['crop'].queryset = farm.crops.all()
            self.fields['crop'].required = False
            self.fields['crop'].empty_label = "No specific crop"


class WeatherLogForm(forms.ModelForm):
    class Meta:
        model = WeatherLog
        fields = ['date', 'temperature_min', 'temperature_max', 'rainfall_mm',
                  'humidity_percent', 'wind_speed', 'weather_condition', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'temperature_min': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': '°C'}),
            'temperature_max': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': '°C'}),
            'rainfall_mm': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'humidity_percent': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'wind_speed': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'weather_condition': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Sunny, Cloudy'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
