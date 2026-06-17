from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Message
from django.contrib.auth import get_user_model
from django.db.models import Q

User = get_user_model()

@login_required
def chat_home(request):
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'chat/chat_home.html', {'users': users})

@login_required
def chat_window(request, pk):
    other_user = get_object_or_404(User, pk=pk)
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'chat/chat_window.html', {'other_user': other_user, 'users': users})

@login_required
def api_get_messages(request, pk):
    other_user = get_object_or_404(User, pk=pk)
    messages = Message.objects.filter(
        Q(sender=request.user, recipient=other_user) |
        Q(sender=other_user, recipient=request.user)
    ).order_by('timestamp')
    
    data = []
    for msg in messages:
        data.append({
            'id': msg.id,
            'text': msg.content,
            'is_me': msg.sender == request.user,
            'time': msg.timestamp.strftime('%H:%M')
        })
    return JsonResponse({'status': 'success', 'messages': data})

@login_required
def api_send_message(request, pk):
    import json
    other_user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        data = json.loads(request.body)
        content = data.get('content', '').strip()
        if content:
            Message.objects.create(sender=request.user, recipient=other_user, content=content)
            return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)
