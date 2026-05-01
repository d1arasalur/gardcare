import json
import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Count, Q
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.conf import settings
import anthropic

from .models import FarmProfile, Crop, GrowthLog, Technique, AIChat, WeatherLog, Task
from .forms import FarmProfileForm, CropForm, GrowthLogForm, WeatherLogForm, TaskForm


@login_required
def dashboard(request):
    user = request.user
    farms = FarmProfile.objects.filter(user=user)
    total_crops = Crop.objects.filter(farm__user=user).count()
    active_crops = Crop.objects.filter(farm__user=user).exclude(
        status__in=['HARVESTED', 'FAILED']).count()
    pending_tasks = Task.objects.filter(user=user, is_completed=False).count()
    urgent_tasks = Task.objects.filter(user=user, is_completed=False, priority='URGENT')[:5]
    recent_crops = Crop.objects.filter(farm__user=user).order_by('-created_at')[:6]
    recent_tasks = Task.objects.filter(user=user, is_completed=False).order_by('due_date')[:5]
    recent_chats = AIChat.objects.filter(user=user).order_by('-created_at')[:3]
    
    # Status breakdown
    crop_statuses = Crop.objects.filter(farm__user=user).values('status').annotate(count=Count('id'))
    status_data = {item['status']: item['count'] for item in crop_statuses}

    context = {
        'farms': farms,
        'total_crops': total_crops,
        'active_crops': active_crops,
        'pending_tasks': pending_tasks,
        'urgent_tasks': urgent_tasks,
        'recent_crops': recent_crops,
        'recent_tasks': recent_tasks,
        'recent_chats': recent_chats,
        'status_data': json.dumps(status_data),
        'farm_count': farms.count(),
    }
    return render(request, 'core/dashboard.html', context)


@login_required
def farm_list(request):
    farms = FarmProfile.objects.filter(user=request.user)
    form = FarmProfileForm()
    if request.method == 'POST':
        form = FarmProfileForm(request.POST)
        if form.is_valid():
            farm = form.save(commit=False)
            farm.user = request.user
            farm.save()
            messages.success(request, f'Farm "{farm.name}" created successfully! 🌾')
            return redirect('farm_list')
    return render(request, 'core/farms.html', {'farms': farms, 'form': form})


@login_required
def farm_detail(request, pk):
    farm = get_object_or_404(FarmProfile, pk=pk, user=request.user)
    crops = farm.crops.all()
    weather_logs = farm.weather_logs.order_by('-date')[:10]
    weather_form = WeatherLogForm()
    return render(request, 'core/farm_detail.html', {
        'farm': farm, 'crops': crops,
        'weather_logs': weather_logs, 'weather_form': weather_form
    })


@login_required
def farm_edit(request, pk):
    farm = get_object_or_404(FarmProfile, pk=pk, user=request.user)
    if request.method == 'POST':
        form = FarmProfileForm(request.POST, instance=farm)
        if form.is_valid():
            form.save()
            messages.success(request, 'Farm updated successfully!')
            return redirect('farm_detail', pk=pk)
    else:
        form = FarmProfileForm(instance=farm)
    return render(request, 'core/farm_edit.html', {'form': form, 'farm': farm})


@login_required
def farm_delete(request, pk):
    farm = get_object_or_404(FarmProfile, pk=pk, user=request.user)
    if request.method == 'POST':
        farm.delete()
        messages.success(request, 'Farm deleted.')
        return redirect('farm_list')
    return render(request, 'core/farm_confirm_delete.html', {'farm': farm})


@login_required
def crop_list(request):
    farm_id = request.GET.get('farm')
    status_filter = request.GET.get('status')
    crops = Crop.objects.filter(farm__user=request.user)
    if farm_id:
        crops = crops.filter(farm_id=farm_id)
    if status_filter:
        crops = crops.filter(status=status_filter)
    farms = FarmProfile.objects.filter(user=request.user)
    form = CropForm()
    if request.method == 'POST':
        form = CropForm(request.POST, request.FILES)
        if form.is_valid():
            crop = form.save(commit=False)
            farm_id_post = request.POST.get('farm_id')
            if farm_id_post:
                crop.farm = get_object_or_404(FarmProfile, pk=farm_id_post, user=request.user)
            elif farms.exists():
                crop.farm = farms.first()
            crop.save()
            messages.success(request, f'Crop "{crop.name}" added! 🌱')
            return redirect('crop_list')
    return render(request, 'core/crops.html', {
        'crops': crops, 'farms': farms, 'form': form,
        'status_choices': Crop.STATUS_CHOICES,
    })


@login_required
def crop_detail(request, pk):
    crop = get_object_or_404(Crop, pk=pk, farm__user=request.user)
    growth_logs = crop.growth_logs.all()
    log_form = GrowthLogForm()
    if request.method == 'POST':
        log_form = GrowthLogForm(request.POST, request.FILES)
        if log_form.is_valid():
            log = log_form.save(commit=False)
            log.crop = crop
            log.save()
            messages.success(request, 'Growth log added!')
            return redirect('crop_detail', pk=pk)
    return render(request, 'core/crop_detail.html', {
        'crop': crop, 'growth_logs': growth_logs, 'log_form': log_form
    })


@login_required
def crop_edit(request, pk):
    crop = get_object_or_404(Crop, pk=pk, farm__user=request.user)
    if request.method == 'POST':
        form = CropForm(request.POST, request.FILES, instance=crop)
        if form.is_valid():
            form.save()
            messages.success(request, 'Crop updated!')
            return redirect('crop_detail', pk=pk)
    else:
        form = CropForm(instance=crop)
    return render(request, 'core/crop_edit.html', {'form': form, 'crop': crop})


@login_required
def crop_delete(request, pk):
    crop = get_object_or_404(Crop, pk=pk, farm__user=request.user)
    if request.method == 'POST':
        crop.delete()
        messages.success(request, 'Crop removed.')
        return redirect('crop_list')
    return render(request, 'core/crop_confirm_delete.html', {'crop': crop})


@login_required
def techniques(request):
    category = request.GET.get('category', '')
    difficulty = request.GET.get('difficulty', '')
    it_friendly = request.GET.get('it_friendly', '')
    
    techs = Technique.objects.all()
    if category:
        techs = techs.filter(category=category)
    if difficulty:
        techs = techs.filter(difficulty=difficulty)
    if it_friendly:
        techs = techs.filter(is_it_friendly=True)
    
    return render(request, 'core/techniques.html', {
        'techniques': techs,
        'categories': Technique.CATEGORY_CHOICES,
        'difficulties': Technique.DIFFICULTY_CHOICES,
        'selected_category': category,
        'selected_difficulty': difficulty,
    })


@login_required
def technique_detail(request, pk):
    technique = get_object_or_404(Technique, pk=pk)
    related = Technique.objects.filter(category=technique.category).exclude(pk=pk)[:3]
    return render(request, 'core/technique_detail.html', {
        'technique': technique, 'related': related
    })


@login_required
def ai_assistant(request):
    chat_history = AIChat.objects.filter(user=request.user).order_by('-created_at')[:20]
    return render(request, 'core/ai_assistant.html', {'chat_history': chat_history})


@login_required
@require_POST
def ai_chat_api(request):
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        if not user_message:
            return JsonResponse({'error': 'Message cannot be empty'}, status=400)

        profile = request.user.profile
        farms = FarmProfile.objects.filter(user=request.user)
        farm_info = ""
        if farms.exists():
            farm = farms.first()
            farm_info = f"User's farm: {farm.name}, Type: {farm.get_farm_type_display()}, Soil: {farm.get_soil_type_display()}, Climate: {farm.get_climate_zone_display()}. "

        system_prompt = f"""You are GarCare AI, an expert agricultural assistant designed for people transitioning from IT and technology backgrounds into farming and gardening. Your role is to:

1. Bridge the gap between tech thinking and agricultural practices
2. Use analogies that IT professionals will understand (compare farming concepts to programming, systems, etc.)
3. Provide practical, actionable advice
4. Suggest modern agricultural technologies and smart farming techniques
5. Be encouraging and supportive of their transition journey

User Background: Previous field: {profile.get_previous_background_display()}, Experience Level: {profile.get_experience_level_display()}, Primary Interest: {profile.get_primary_interest_display()}, Location: {profile.location or 'India'}.
{farm_info}

Always provide:
- Practical step-by-step guidance
- Technology integrations when relevant (IoT, sensors, apps)
- Seasonal advice relevant to India/tropical climates
- Cost-effective solutions for beginners
- Safety and sustainability tips

Keep responses clear, structured with bullet points when listing items, and encouraging. Use emojis sparingly but effectively."""

        api_key = settings.ANTHROPIC_API_KEY
        if not api_key:
            return JsonResponse({'error': 'AI service not configured. Please add ANTHROPIC_API_KEY to your .env file.'}, status=503)

        client = anthropic.Anthropic(api_key=api_key)
        
        # Get recent chat history for context
        recent_chats = AIChat.objects.filter(user=request.user).order_by('created_at')[:10]
        messages_list = []
        for chat in recent_chats:
            messages_list.append({"role": "user", "content": chat.user_message})
            messages_list.append({"role": "assistant", "content": chat.ai_response})
        messages_list.append({"role": "user", "content": user_message})

        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=1500,
            system=system_prompt,
            messages=messages_list
        )

        ai_response = response.content[0].text

        # Save to database
        chat = AIChat.objects.create(
            user=request.user,
            user_message=user_message,
            ai_response=ai_response,
        )

        return JsonResponse({
            'response': ai_response,
            'chat_id': chat.id,
            'timestamp': chat.created_at.strftime('%I:%M %p'),
        })

    except anthropic.APIError as e:
        return JsonResponse({'error': f'AI API Error: {str(e)}'}, status=500)
    except Exception as e:
        return JsonResponse({'error': f'Error: {str(e)}'}, status=500)


@login_required
def tasks(request):
    all_tasks = Task.objects.filter(user=request.user)
    pending = all_tasks.filter(is_completed=False)
    completed = all_tasks.filter(is_completed=True)[:10]
    form = TaskForm(user=request.user)
    
    if request.method == 'POST':
        form = TaskForm(request.POST, user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, 'Task added!')
            return redirect('tasks')
    
    return render(request, 'core/tasks.html', {
        'pending_tasks': pending,
        'completed_tasks': completed,
        'form': form,
    })


@login_required
@require_POST
def task_toggle(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.is_completed = not task.is_completed
    if task.is_completed:
        task.completed_at = timezone.now()
    else:
        task.completed_at = None
    task.save()
    return JsonResponse({'status': 'ok', 'completed': task.is_completed})


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task removed.')
    return redirect('tasks')


@login_required
def weather(request):
    farms = FarmProfile.objects.filter(user=request.user)
    farm_id = request.GET.get('farm')
    selected_farm = None
    weather_logs = []
    form = WeatherLogForm()
    
    if farms.exists():
        selected_farm = get_object_or_404(FarmProfile, pk=farm_id, user=request.user) if farm_id else farms.first()
        weather_logs = selected_farm.weather_logs.order_by('-date')[:30]
        
        if request.method == 'POST':
            form = WeatherLogForm(request.POST)
            if form.is_valid():
                log = form.save(commit=False)
                log.farm = selected_farm
                log.save()
                messages.success(request, 'Weather data recorded!')
                return redirect('weather')
    
    return render(request, 'core/weather.html', {
        'farms': farms, 'selected_farm': selected_farm,
        'weather_logs': weather_logs, 'form': form,
    })
