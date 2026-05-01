from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, StreamingHttpResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
import json
import anthropic
from .models import AIConversation, AISuggestion
from farm.models import Farm, Crop


def get_anthropic_client():
    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def build_system_prompt(user):
    profile = user.profile
    farms = Farm.objects.filter(user=user, is_active=True)
    crops = Crop.objects.filter(farm__user=user, status__in=['planted', 'growing', 'flowering'])

    farm_info = ""
    if farms.exists():
        farm_list = [f"{f.name} ({f.get_farm_type_display()}, {f.location})" for f in farms[:3]]
        farm_info = f"User's farms: {', '.join(farm_list)}"

    crop_info = ""
    if crops.exists():
        crop_list = [c.name for c in crops[:5]]
        crop_info = f"Currently growing: {', '.join(crop_list)}"

    it_background = profile.get_it_background_display()
    farm_type = profile.get_farm_type_display()
    experience = profile.get_experience_level_display()
    location = profile.location or "India"

    return f"""You are GarCare AI, an expert agricultural advisor specializing in helping IT professionals transition to farming and gardening.

User Profile:
- Name: {user.get_full_name() or user.username}
- IT Background: {it_background}
- Farm Type: {farm_type}
- Experience: {experience}
- Location: {location}
- {farm_info}
- {crop_info}

Your role:
1. Give practical, actionable farming/gardening advice tailored to their tech background
2. Use analogies from software development when helpful (e.g., "crop rotation is like load balancing")
3. Explain agricultural concepts in terms they understand from IT
4. Be encouraging about their transition from IT to agriculture
5. Provide region-specific advice (India/Tamil Nadu climate where relevant)
6. Give specific techniques, timelines, and measurements
7. Alert about seasonal considerations, pests, and diseases
8. Recommend organic and sustainable practices

Always be:
- Specific and actionable (not vague)
- Encouraging and supportive
- Data-driven when possible
- Practical for someone with IT mindset
- Culturally relevant (Indian farming context)

Format responses with clear sections using ** for bold headings when needed. Keep responses concise but complete."""


@login_required
def ai_chat(request):
    conversations = AIConversation.objects.filter(user=request.user).order_by('-updated_at')[:10]
    farms = Farm.objects.filter(user=request.user, is_active=True)

    # Get recent suggestions
    suggestions = AISuggestion.objects.filter(user=request.user, is_read=False)[:5]

    context = {
        'conversations': conversations,
        'farms': farms,
        'suggestions': suggestions,
        'unread_count': suggestions.count(),
    }
    return render(request, 'ai_advisor/chat.html', context)


@login_required
def ai_conversation(request, pk=None):
    if pk:
        conversation = get_object_or_404(AIConversation, pk=pk, user=request.user)
    else:
        conversation = None

    if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        context_type = data.get('context_type', 'general')
        conv_id = data.get('conversation_id')

        if not user_message:
            return JsonResponse({'error': 'Empty message'}, status=400)

        # Get or create conversation
        if conv_id:
            try:
                conversation = AIConversation.objects.get(pk=conv_id, user=request.user)
            except AIConversation.DoesNotExist:
                conversation = None

        if not conversation:
            title = user_message[:60] + ('...' if len(user_message) > 60 else '')
            conversation = AIConversation.objects.create(
                user=request.user,
                title=title,
                context_type=context_type,
            )

        # Add user message
        conversation.add_message('user', user_message)

        # Get AI response
        try:
            client = get_anthropic_client()
            system_prompt = build_system_prompt(request.user)

            # Build messages for API
            api_messages = conversation.get_last_messages(20)

            response = client.messages.create(
                model="claude-opus-4-5",
                max_tokens=1500,
                system=system_prompt,
                messages=api_messages
            )

            ai_response = response.content[0].text
            conversation.add_message('assistant', ai_response)

            # Update AI suggestion count
            request.user.profile.ai_suggestions_count += 1
            request.user.profile.save()

            return JsonResponse({
                'success': True,
                'response': ai_response,
                'conversation_id': conversation.pk,
                'conversation_title': conversation.title,
            })

        except anthropic.APIError as e:
            return JsonResponse({'error': f'AI service error: {str(e)}'}, status=500)
        except Exception as e:
            return JsonResponse({'error': f'Error: {str(e)}'}, status=500)

    return render(request, 'ai_advisor/chat.html', {'active_conversation': conversation})


@login_required
def get_quick_suggestion(request):
    """Generate quick AI suggestion for current farm state"""
    if request.method == 'POST':
        suggestion_type = request.POST.get('type', 'general')
        crop_name = request.POST.get('crop', '')
        farm_id = request.POST.get('farm_id', '')

        try:
            client = get_anthropic_client()
            profile = request.user.profile

            prompts = {
                'planting_schedule': f"Give me a 30-day planting schedule for {profile.location or 'South India'} for {profile.get_farm_type_display()}. Be specific with dates and crops.",
                'pest_alert': f"What are the most common pests/diseases for {crop_name or 'vegetables'} in {profile.location or 'Tamil Nadu'} this season? How to prevent organically?",
                'soil_improvement': f"How to improve {profile.get_farm_type_display()} soil in {profile.location or 'India'}? Give 5 specific actionable steps.",
                'technique': f"What modern farming techniques can I apply from my {profile.get_it_background_display()} background to {profile.get_farm_type_display()}?",
                'transition_tip': f"As a {profile.get_it_background_display()} transitioning to farming, what are the 5 most valuable IT skills I can apply to agriculture?",
            }

            prompt = prompts.get(suggestion_type, f"Give practical farming advice for {profile.get_farm_type_display()} in {profile.location or 'India'}.")

            response = client.messages.create(
                model="claude-opus-4-5",
                max_tokens=800,
                system=build_system_prompt(request.user),
                messages=[{"role": "user", "content": prompt}]
            )

            suggestion_content = response.content[0].text

            # Save suggestion
            suggestion_titles = {
                'planting_schedule': '30-Day Planting Schedule',
                'pest_alert': f'Pest Alert: {crop_name or "General"}',
                'soil_improvement': 'Soil Improvement Plan',
                'technique': 'Tech-Farming Techniques',
                'transition_tip': 'IT Skills in Farming',
            }

            suggestion = AISuggestion.objects.create(
                user=request.user,
                suggestion_type=suggestion_type,
                title=suggestion_titles.get(suggestion_type, 'AI Suggestion'),
                content=suggestion_content,
                crop_name=crop_name,
            )

            request.user.profile.ai_suggestions_count += 1
            request.user.profile.save()

            return JsonResponse({
                'success': True,
                'suggestion': suggestion_content,
                'suggestion_id': suggestion.pk,
                'title': suggestion.title,
            })

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'POST only'}, status=405)


@login_required
def suggestions_list(request):
    suggestions = AISuggestion.objects.filter(user=request.user)
    type_filter = request.GET.get('type', '')
    if type_filter:
        suggestions = suggestions.filter(suggestion_type=type_filter)

    # Mark all as read
    suggestions.filter(is_read=False).update(is_read=True)

    return render(request, 'ai_advisor/suggestions.html', {
        'suggestions': suggestions,
        'types': AISuggestion.SUGGESTION_TYPE_CHOICES,
        'selected_type': type_filter,
    })


@login_required
def delete_conversation(request, pk):
    conv = get_object_or_404(AIConversation, pk=pk, user=request.user)
    if request.method == 'POST':
        conv.delete()
        messages.success(request, 'Conversation deleted.')
    return redirect('ai_advisor:chat')


@login_required
def toggle_save_suggestion(request, pk):
    suggestion = get_object_or_404(AISuggestion, pk=pk, user=request.user)
    if request.method == 'POST':
        suggestion.is_saved = not suggestion.is_saved
        suggestion.save()
        return JsonResponse({'saved': suggestion.is_saved})
    return JsonResponse({'error': 'POST only'}, status=405)
