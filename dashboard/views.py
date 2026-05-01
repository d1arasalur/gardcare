from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Count, Q, Sum
from farm.models import Farm, Crop, Task, WeatherLog
from ai_advisor.models import AISuggestion, AIConversation
from datetime import timedelta
import json


@login_required
def home(request):
    user = request.user
    profile = user.profile
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    next_week = today + timedelta(days=7)

    # Farm stats
    farms = Farm.objects.filter(user=user, is_active=True)
    all_crops = Crop.objects.filter(farm__user=user)
    active_crops = all_crops.filter(status__in=['planted', 'growing', 'flowering', 'fruiting'])
    pending_tasks = Task.objects.filter(farm__user=user, completed=False)
    overdue_tasks = pending_tasks.filter(due_date__lt=today)
    due_soon_tasks = pending_tasks.filter(due_date__gte=today, due_date__lte=next_week)

    # Recent activity
    recent_tasks_done = Task.objects.filter(
        farm__user=user, completed=True,
        completed_at__gte=timezone.now() - timedelta(days=7)
    ).order_by('-completed_at')[:5]

    # Crops to harvest soon
    harvest_soon = active_crops.filter(
        expected_harvest_date__gte=today,
        expected_harvest_date__lte=today + timedelta(days=14)
    ).order_by('expected_harvest_date')[:5]

    # AI insights
    recent_suggestions = AISuggestion.objects.filter(user=user).order_by('-created_at')[:3]
    unread_suggestions = AISuggestion.objects.filter(user=user, is_read=False).count()

    # Crop status distribution for chart
    crop_status_data = {}
    for status, label in Crop.STATUS_CHOICES:
        count = all_crops.filter(status=status).count()
        if count > 0:
            crop_status_data[label] = count

    # Task priority distribution
    task_priority_data = {
        'Urgent': pending_tasks.filter(priority='urgent').count(),
        'High': pending_tasks.filter(priority='high').count(),
        'Medium': pending_tasks.filter(priority='medium').count(),
        'Low': pending_tasks.filter(priority='low').count(),
    }

    # Monthly crop additions (last 6 months)
    monthly_data = []
    for i in range(5, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=i*30)).replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1)
        count = all_crops.filter(created_at__gte=month_start, created_at__lt=month_end).count()
        monthly_data.append({
            'month': month_start.strftime('%b %Y'),
            'count': count
        })

    stats = {
        'total_farms': farms.count(),
        'active_crops': active_crops.count(),
        'pending_tasks': pending_tasks.count(),
        'overdue_tasks': overdue_tasks.count(),
        'due_soon': due_soon_tasks.count(),
        'harvested_this_month': all_crops.filter(
            status='harvested',
            actual_harvest_date__month=today.month
        ).count(),
        'ai_suggestions': profile.ai_suggestions_count,
    }

    context = {
        'profile': profile,
        'farms': farms[:4],
        'active_crops': active_crops[:6],
        'due_soon_tasks': due_soon_tasks[:8],
        'overdue_tasks': overdue_tasks[:5],
        'harvest_soon': harvest_soon,
        'recent_tasks_done': recent_tasks_done,
        'recent_suggestions': recent_suggestions,
        'unread_suggestions': unread_suggestions,
        'stats': stats,
        'crop_status_data': json.dumps(crop_status_data),
        'task_priority_data': json.dumps(task_priority_data),
        'monthly_data': json.dumps(monthly_data),
        'today': today,
    }
    return render(request, 'dashboard/home.html', context)


@login_required
def calendar_view(request):
    user = request.user
    today = timezone.now().date()

    tasks = Task.objects.filter(farm__user=user, due_date__isnull=False).order_by('due_date')
    crops = Crop.objects.filter(farm__user=user)

    # Build calendar events
    events = []
    for task in tasks:
        priority_colors = {
            'urgent': '#dc2626',
            'high': '#ea580c',
            'medium': '#2563eb',
            'low': '#16a34a',
        }
        events.append({
            'id': f'task_{task.pk}',
            'title': task.title,
            'start': str(task.due_date),
            'color': priority_colors.get(task.priority, '#2563eb'),
            'type': 'task',
            'completed': task.completed,
            'url': f'/farm/tasks/{task.pk}/toggle/',
        })

    for crop in crops:
        if crop.planted_date:
            events.append({
                'id': f'plant_{crop.pk}',
                'title': f'Planted: {crop.name}',
                'start': str(crop.planted_date),
                'color': '#15803d',
                'type': 'planting',
            })
        if crop.expected_harvest_date:
            events.append({
                'id': f'harvest_{crop.pk}',
                'title': f'Harvest: {crop.name}',
                'start': str(crop.expected_harvest_date),
                'color': '#b45309',
                'type': 'harvest',
            })

    return render(request, 'dashboard/calendar.html', {
        'events_json': json.dumps(events),
        'today': today,
    })


@login_required
def analytics_view(request):
    user = request.user
    today = timezone.now().date()

    farms = Farm.objects.filter(user=user, is_active=True)
    crops = Crop.objects.filter(farm__user=user)

    # Crop category breakdown
    category_data = {}
    for cat, label in Crop.CATEGORY_CHOICES:
        count = crops.filter(category=cat).count()
        if count:
            category_data[label] = count

    # Yearly harvest data
    harvest_data = crops.filter(status='harvested').values(
        'actual_harvest_date__month'
    ).annotate(count=Count('id')).order_by('actual_harvest_date__month')

    # Task completion rate per farm
    farm_task_data = []
    for farm in farms:
        total = farm.tasks.count()
        completed = farm.tasks.filter(completed=True).count()
        farm_task_data.append({
            'farm': farm.name,
            'total': total,
            'completed': completed,
            'rate': round((completed / total * 100) if total > 0 else 0, 1),
        })

    context = {
        'farms': farms,
        'category_data': json.dumps(category_data),
        'farm_task_data': json.dumps(farm_task_data),
        'total_crops': crops.count(),
        'total_harvested': crops.filter(status='harvested').count(),
        'total_yield': crops.aggregate(total=Sum('yield_amount'))['total'] or 0,
    }
    return render(request, 'dashboard/analytics.html', context)
