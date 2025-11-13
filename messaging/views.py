from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ChatRoom, Message, MessageRead
from django.utils import timezone
from django.db.models import Prefetch, Max, Q

@login_required
def message_list(request):
    # Get all chat rooms the user is a member of
    chat_rooms = ChatRoom.objects.filter(members=request.user).prefetch_related(
        Prefetch('messages', queryset=Message.objects.order_by('-sent_at'))
    ).annotate(
        last_message_time=Max('messages__sent_at')
    ).order_by('-last_message_time')

    # Get unread message counts for each chat room
    unread_counts = {}
    for room in chat_rooms:
        unread_counts[room.id] = Message.objects.filter(
            chat_room=room
        ).exclude(
            read_by__user=request.user
        ).count()

    return render(request, 'messaging/message_list.html', {
        'chat_rooms': chat_rooms,
        'unread_counts': unread_counts,
    })

@login_required
def compose_message(request):
    if request.method == 'POST':
        recipient_id = request.POST.get('recipient')
        content = request.POST.get('content')
        file_attachment = request.FILES.get('file_attachment')
        
        # Get or create a private chat room with the recipient
        chat_room = ChatRoom.objects.filter(
            is_group=False,
            members=request.user
        ).filter(
            members=recipient_id
        ).first()
        
        if not chat_room:
            chat_room = ChatRoom.objects.create(
                name=f"Private Chat",
                is_group=False
            )
            chat_room.members.add(request.user, recipient_id)
        
        message = Message.objects.create(
            chat_room=chat_room,
            sender=request.user,
            content=content,
            file_attachment=file_attachment
        )
        
        messages.success(request, 'Message sent successfully!')
        return redirect('messaging:message_detail', chat_room.id)
    
    return render(request, 'messaging/compose_message.html')

@login_required
def message_detail(request, message_id):
    chat_room = get_object_or_404(ChatRoom, id=message_id, members=request.user)
    room_messages = Message.objects.filter(chat_room=chat_room).order_by('sent_at')
    
    # Mark messages as read
    unread_messages = room_messages.exclude(read_by__user=request.user)
    for msg in unread_messages:
        MessageRead.objects.create(message=msg, user=request.user)
    
    return render(request, 'messaging/message_detail.html', {
        'chat_room': chat_room,
        'messages': room_messages
    })

@login_required
def sent_messages(request):
    sent_messages = Message.objects.filter(sender=request.user).order_by('-sent_at')
    return render(request, 'messaging/sent_messages.html', {
        'messages': sent_messages
    })
