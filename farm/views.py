from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Count, Q
from .models import Farm, Crop, Task, WeatherLog, Technique
from .forms import FarmForm, CropForm, TaskForm, WeatherLogForm


@login_required
def farm_list(request):
    farms = Farm.objects.filter(user=request.user, is_active=True)
    return render(request, 'farm/farm_list.html', {'farms': farms})


@login_required
def farm_create(request):
    if request.method == 'POST':
        form = FarmForm(request.POST)
        if form.is_valid():
            farm = form.save(commit=False)
            farm.user = request.user
            farm.save()
            messages.success(request, f'Farm "{farm.name}" created successfully! 🌾')
            return redirect('farm:farm_detail', pk=farm.pk)
    else:
        form = FarmForm()
    return render(request, 'farm/farm_form.html', {'form': form, 'action': 'Create'})


@login_required
def farm_detail(request, pk):
    farm = get_object_or_404(Farm, pk=pk, user=request.user)
    crops = farm.crops.all()
    tasks = farm.tasks.filter(completed=False).order_by('due_date')
    recent_tasks = farm.tasks.filter(completed=True).order_by('-completed_at')[:5]
    weather_logs = farm.weather_logs.order_by('-date')[:7]

    crop_stats = {
        'total': crops.count(),
        'growing': crops.filter(status__in=['planted', 'growing', 'flowering', 'fruiting']).count(),
        'harvested': crops.filter(status='harvested').count(),
        'planned': crops.filter(status='planned').count(),
    }

    return render(request, 'farm/farm_detail.html', {
        'farm': farm,
        'crops': crops,
        'tasks': tasks,
        'recent_tasks': recent_tasks,
        'weather_logs': weather_logs,
        'crop_stats': crop_stats,
    })


@login_required
def farm_edit(request, pk):
    farm = get_object_or_404(Farm, pk=pk, user=request.user)
    if request.method == 'POST':
        form = FarmForm(request.POST, instance=farm)
        if form.is_valid():
            form.save()
            messages.success(request, 'Farm updated successfully!')
            return redirect('farm:farm_detail', pk=farm.pk)
    else:
        form = FarmForm(instance=farm)
    return render(request, 'farm/farm_form.html', {'form': form, 'farm': farm, 'action': 'Edit'})


@login_required
def farm_delete(request, pk):
    farm = get_object_or_404(Farm, pk=pk, user=request.user)
    if request.method == 'POST':
        farm.is_active = False
        farm.save()
        messages.success(request, f'Farm "{farm.name}" archived.')
        return redirect('farm:farm_list')
    return render(request, 'farm/farm_confirm_delete.html', {'farm': farm})


@login_required
def crop_create(request, farm_pk):
    farm = get_object_or_404(Farm, pk=farm_pk, user=request.user)
    if request.method == 'POST':
        form = CropForm(request.POST, request.FILES)
        if form.is_valid():
            crop = form.save(commit=False)
            crop.farm = farm
            crop.save()
            messages.success(request, f'Crop "{crop.name}" added successfully! 🌿')
            return redirect('farm:farm_detail', pk=farm.pk)
    else:
        form = CropForm()
    return render(request, 'farm/crop_form.html', {'form': form, 'farm': farm, 'action': 'Add'})


@login_required
def crop_edit(request, pk):
    crop = get_object_or_404(Crop, pk=pk, farm__user=request.user)
    if request.method == 'POST':
        form = CropForm(request.POST, request.FILES, instance=crop)
        if form.is_valid():
            form.save()
            messages.success(request, 'Crop updated successfully!')
            return redirect('farm:farm_detail', pk=crop.farm.pk)
    else:
        form = CropForm(instance=crop)
    return render(request, 'farm/crop_form.html', {'form': form, 'crop': crop, 'farm': crop.farm, 'action': 'Edit'})


@login_required
def crop_detail(request, pk):
    crop = get_object_or_404(Crop, pk=pk, farm__user=request.user)
    tasks = crop.tasks.all().order_by('completed', 'due_date')
    return render(request, 'farm/crop_detail.html', {'crop': crop, 'tasks': tasks})


@login_required
def crop_delete(request, pk):
    crop = get_object_or_404(Crop, pk=pk, farm__user=request.user)
    farm_pk = crop.farm.pk
    if request.method == 'POST':
        crop.delete()
        messages.success(request, 'Crop removed.')
        return redirect('farm:farm_detail', pk=farm_pk)
    return render(request, 'farm/crop_confirm_delete.html', {'crop': crop})


@login_required
def task_create(request, farm_pk):
    farm = get_object_or_404(Farm, pk=farm_pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, farm=farm)
        if form.is_valid():
            task = form.save(commit=False)
            task.farm = farm
            task.save()
            messages.success(request, 'Task added!')
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'task_id': task.pk})
            return redirect('farm:farm_detail', pk=farm.pk)
    else:
        form = TaskForm(farm=farm)
    return render(request, 'farm/task_form.html', {'form': form, 'farm': farm})


@login_required
def task_toggle(request, pk):
    task = get_object_or_404(Task, pk=pk, farm__user=request.user)
    if request.method == 'POST':
        if task.completed:
            task.completed = False
            task.completed_at = None
        else:
            task.mark_complete()
        task.save()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'completed': task.completed})
        return redirect('farm:farm_detail', pk=task.farm.pk)
    return JsonResponse({'error': 'POST only'}, status=405)


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, farm__user=request.user)
    farm_pk = task.farm.pk
    if request.method == 'POST':
        task.delete()
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True})
        return redirect('farm:farm_detail', pk=farm_pk)


@login_required
def techniques_list(request):
    category = request.GET.get('category', '')
    difficulty = request.GET.get('difficulty', '')
    techniques = Technique.objects.all()
    if category:
        techniques = techniques.filter(category=category)
    if difficulty:
        techniques = techniques.filter(difficulty=difficulty)

    categories = Technique.CATEGORY_CHOICES
    difficulties = Technique.DIFFICULTY_CHOICES

    return render(request, 'farm/techniques.html', {
        'techniques': techniques,
        'categories': categories,
        'difficulties': difficulties,
        'selected_category': category,
        'selected_difficulty': difficulty,
    })


@login_required
def weather_log_add(request, farm_pk):
    farm = get_object_or_404(Farm, pk=farm_pk, user=request.user)
    if request.method == 'POST':
        form = WeatherLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.farm = farm
            log.save()
            messages.success(request, 'Weather log saved!')
            return redirect('farm:farm_detail', pk=farm.pk)
    else:
        form = WeatherLogForm(initial={'date': timezone.now().date()})
    return render(request, 'farm/weather_form.html', {'form': form, 'farm': farm})


@login_required
def get_farm_crops_json(request, farm_pk):
    """API endpoint for getting crops of a farm (for task form dropdowns)"""
    farm = get_object_or_404(Farm, pk=farm_pk, user=request.user)
    crops = [{'id': c.pk, 'name': c.name} for c in farm.crops.all()]
    return JsonResponse({'crops': crops})
