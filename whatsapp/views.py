# views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Max
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import json
from .models import *
from .forms import *

def register_view(request):
    if request.user.is_authenticated:
        return redirect('chats')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('chats')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'registration/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('chats')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user:
            login(request, user)
            user.is_online = True
            user.save()
            return redirect('chats')
        else:
            messages.error(request, 'Invalid credentials')
    
    return render(request, 'registration/login.html')

@login_required
def logout_view(request):
    request.user.is_online = False
    request.user.save()
    logout(request)
    return redirect('login')

@login_required
def chats_view(request):
    # Get all chats where user is a participant
    user_chats = Chat.objects.filter(participants=request.user).annotate(
        last_message_time=Max('messages__timestamp')
    ).order_by('-last_message_time')
    
    # Get recent messages for each chat
    chats_with_messages = []
    for chat in user_chats:
        last_message = chat.messages.last()
        unread_count = chat.messages.exclude(sender=request.user).exclude(
            read_by__user=request.user
        ).count()
        
        # Get other participant for private chats
        other_participant = None
        if chat.chat_type == 'private':
            other_participant = chat.participants.exclude(id=request.user.id).first()
        
        chats_with_messages.append({
            'chat': chat,
            'last_message': last_message,
            'unread_count': unread_count,
            'other_participant': other_participant
        })
    
    return render(request, 'chats/chat_list.html', {'chats': chats_with_messages})

@login_required
def chat_detail_view(request, chat_id):
    chat = get_object_or_404(Chat, id=chat_id, participants=request.user)
    messages = chat.messages.all().order_by('timestamp')
    
    # Mark messages as read
    unread_messages = chat.messages.exclude(sender=request.user).exclude(
        read_by__user=request.user
    )
    for message in unread_messages:
        MessageRead.objects.get_or_create(message=message, user=request.user)
    
    # Get typing indicators
    typing_users = TypingIndicator.objects.filter(
        chat=chat, is_typing=True
    ).exclude(user=request.user).select_related('user')
    
    context = {
        'chat': chat,
        'messages': messages,
        'typing_users': typing_users,
        'other_participants': chat.participants.exclude(id=request.user.id)
    }
    
    return render(request, 'chats/chat_detail.html', context)

@login_required
def start_private_chat(request, user_id):
    other_user = get_object_or_404(User, id=user_id)
    
    # Check if chat already exists
    existing_chat = Chat.objects.filter(
        chat_type='private',
        participants=request.user
    ).filter(participants=other_user).first()
    
    if existing_chat:
        return redirect('chat_detail', chat_id=existing_chat.id)
    
    # Create new private chat
    chat = Chat.objects.create(chat_type='private')
    chat.participants.add(request.user, other_user)
    
    return redirect('chat_detail', chat_id=chat.id)

@login_required
@require_POST
def send_message(request):
    chat_id = request.POST.get('chat_id')
    content = request.POST.get('content')
    message_type = request.POST.get('message_type', 'text')
    
    chat = get_object_or_404(Chat, id=chat_id, participants=request.user)
    
    message = Message.objects.create(
        chat=chat,
        sender=request.user,
        content=content,
        message_type=message_type
    )
    
    # Handle file upload
    if 'file' in request.FILES:
        message.file = request.FILES['file']
        message.save()
    
    # Update chat timestamp
    chat.updated_at = timezone.now()
    chat.save()
    
    return JsonResponse({
        'success': True,
        'message_id': str(message.id),
        'timestamp': message.timestamp.strftime('%H:%M')
    })

@login_required
def status_list_view(request):
    # Get current user's statuses
    my_statuses = Status.objects.filter(
        user=request.user,
        expires_at__gt=timezone.now()
    )
    
    # Get contacts' statuses
    contacts_statuses = Status.objects.filter(
        expires_at__gt=timezone.now()
    ).exclude(user=request.user).select_related('user')
    
    return render(request, 'status/status_list.html', {
        'my_statuses': my_statuses,
        'contacts_statuses': contacts_statuses
    })

@login_required
def create_status(request):
    if request.method == 'POST':
        form = StatusForm(request.POST, request.FILES)
        if form.is_valid():
            status = form.save(commit=False)
            status.user = request.user
            status.save()
            messages.success(request, 'Status posted successfully!')
            return redirect('status_list')
    else:
        form = StatusForm()
    
    return render(request, 'status/create_status.html', {'form': form})

@login_required
def view_status(request, status_id):
    status = get_object_or_404(Status, id=status_id, expires_at__gt=timezone.now())
    
    # Add viewer if not already added
    status.viewers.add(request.user)
    
    return render(request, 'status/view_status.html', {'status': status})

@login_required
def delete_status(request, status_id):
    status = get_object_or_404(Status, id=status_id, user=request.user)
    status.delete()
    messages.success(request, 'Status deleted successfully!')
    return redirect('status_list')

@login_required
def communities_view(request):
    user_communities = request.user.communities.all()
    return render(request, 'communities/community_list.html', {
        'communities': user_communities
    })

@login_required
def create_community(request):
    if request.method == 'POST':
        form = CommunityForm(request.POST, request.FILES)
        if form.is_valid():
            community = form.save(commit=False)
            community.created_by = request.user
            community.save()
            community.admins.add(request.user)
            community.members.add(request.user)
            messages.success(request, 'Community created successfully!')
            return redirect('communities')
    else:
        form = CommunityForm()
    
    return render(request, 'communities/create_community.html', {'form': form})

@login_required
def community_detail(request, community_id):
    community = get_object_or_404(Community, id=community_id, members=request.user)
    groups = community.groups.all()
    
    return render(request, 'communities/community_detail.html', {
        'community': community,
        'groups': groups
    })

@login_required
def calls_view(request):
    user_calls = Call.objects.filter(
        Q(caller=request.user) | Q(receiver=request.user)
    ).order_by('-started_at')
    
    return render(request, 'calls/call_list.html', {'calls': user_calls})

@login_required
def make_call(request, user_id, call_type='voice'):
    receiver = get_object_or_404(User, id=user_id)
    
    if receiver in request.user.blocked_users.all():
        messages.error(request, 'Cannot call blocked user')
        return redirect('chats')
    
    call = Call.objects.create(
        caller=request.user,
        receiver=receiver,
        call_type=call_type,
        status='outgoing'
    )
    
    return render(request, 'calls/calling.html', {
        'call': call,
        'receiver': receiver
    })

@login_required
def create_group(request):
    if request.method == 'POST':
        form = GroupForm(request.POST, request.FILES)
        if form.is_valid():
            chat = Chat.objects.create(
                chat_type='group',
                name=form.cleaned_data['name'],
                description=form.cleaned_data['description'],
                group_picture=form.cleaned_data.get('group_picture')
            )
            chat.participants.add(request.user)
            chat.admins.add(request.user)
            
            # Add selected participants
            participants = form.cleaned_data.get('participants')
            if participants:
                chat.participants.add(*participants)
            
            messages.success(request, 'Group created successfully!')
            return redirect('chat_detail', chat_id=chat.id)
    else:
        form = GroupForm()
    
    return render(request, 'groups/create_group.html', {'form': form})

@login_required
def block_user(request, user_id):
    user_to_block = get_object_or_404(User, id=user_id)
    request.user.blocked_users.add(user_to_block)
    messages.success(request, f'{user_to_block.username} has been blocked')
    return redirect('chats')

@login_required
def unblock_user(request, user_id):
    user_to_unblock = get_object_or_404(User, id=user_id)
    request.user.blocked_users.remove(user_to_unblock)
    messages.success(request, f'{user_to_unblock.username} has been unblocked')
    return redirect('chats')

@login_required
def leave_group(request, chat_id):
    chat = get_object_or_404(Chat, id=chat_id, chat_type='group', participants=request.user)
    chat.participants.remove(request.user)
    
    # Remove from admins if admin
    if request.user in chat.admins.all():
        chat.admins.remove(request.user)
    
    messages.success(request, f'You have left {chat.name}')
    return redirect('chats')

@login_required
@csrf_exempt
def update_typing_status(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        chat_id = data.get('chat_id')
        is_typing = data.get('is_typing', False)
        
        chat = get_object_or_404(Chat, id=chat_id, participants=request.user)
        
        typing_indicator, created = TypingIndicator.objects.get_or_create(
            chat=chat,
            user=request.user,
            defaults={'is_typing': is_typing}
        )
        
        if not created:
            typing_indicator.is_typing = is_typing
            typing_indicator.save()
        
        return JsonResponse({'success': True})
    
    return JsonResponse({'success': False})

@login_required
def user_search(request):
    query = request.GET.get('q', '')
    users = []
    
    if query:
        users = User.objects.filter(
            Q(username__icontains=query) | 
            Q(first_name__icontains=query) | 
            Q(last_name__icontains=query) |
            Q(phone_number__icontains=query)
        ).exclude(id=request.user.id)[:10]
    
    return render(request, 'users/search.html', {
        'users': users,
        'query': query
    })