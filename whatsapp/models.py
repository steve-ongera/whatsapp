# models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import uuid

class User(AbstractUser):
    phone_number = models.CharField(max_length=20, unique=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    status_message = models.CharField(max_length=255, default="Hey there! I am using WhatsApp.")
    last_seen = models.DateTimeField(auto_now=True)
    is_online = models.BooleanField(default=False)
    blocked_users = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='blocked_by')
    
    def __str__(self):
        return self.username

class Chat(models.Model):
    CHAT_TYPES = (
        ('private', 'Private'),
        ('group', 'Group'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    chat_type = models.CharField(max_length=10, choices=CHAT_TYPES, default='private')
    name = models.CharField(max_length=100, blank=True)  # For group chats
    description = models.TextField(blank=True)
    participants = models.ManyToManyField(User, related_name='chats')
    admins = models.ManyToManyField(User, related_name='admin_chats', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    group_picture = models.ImageField(upload_to='groups/', blank=True, null=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        if self.chat_type == 'group':
            return self.name or f"Group Chat {self.id}"
        else:
            participants = list(self.participants.all())
            if len(participants) >= 2:
                return f"{participants[0].username} & {participants[1].username}"
            return f"Chat {self.id}"

class Message(models.Model):
    MESSAGE_TYPES = (
        ('text', 'Text'),
        ('image', 'Image'),
        ('video', 'Video'),
        ('audio', 'Audio'),
        ('document', 'Document'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField(blank=True)
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES, default='text')
    file = models.FileField(upload_to='messages/', blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    reply_to = models.ForeignKey('self', on_delete=models.CASCADE, blank=True, null=True, related_name='replies')
    
    class Meta:
        ordering = ['timestamp']
    
    def __str__(self):
        return f"{self.sender.username}: {self.content[:50]}"

class MessageRead(models.Model):
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='read_by')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    read_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('message', 'user')

class Status(models.Model):
    STATUS_TYPES = (
        ('text', 'Text'),
        ('image', 'Image'),
        ('video', 'Video'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='statuses')
    content = models.TextField(blank=True)
    status_type = models.CharField(max_length=10, choices=STATUS_TYPES, default='text')
    file = models.FileField(upload_to='status/', blank=True, null=True)
    background_color = models.CharField(max_length=7, default='#075e54')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    viewers = models.ManyToManyField(User, related_name='viewed_statuses', blank=True)
    
    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timezone.timedelta(hours=24)
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username}'s status"

class Community(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    picture = models.ImageField(upload_to='communities/', blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_communities')
    admins = models.ManyToManyField(User, related_name='admin_communities')
    members = models.ManyToManyField(User, related_name='communities', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = 'Communities'
        ordering = ['name']
    
    def __str__(self):
        return self.name

class CommunityGroup(models.Model):
    community = models.ForeignKey(Community, on_delete=models.CASCADE, related_name='groups')
    chat = models.OneToOneField(Chat, on_delete=models.CASCADE, related_name='community_group')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.community.name} - {self.chat.name}"

class Call(models.Model):
    CALL_TYPES = (
        ('voice', 'Voice'),
        ('video', 'Video'),
    )
    
    CALL_STATUS = (
        ('incoming', 'Incoming'),
        ('outgoing', 'Outgoing'),
        ('missed', 'Missed'),
        ('answered', 'Answered'),
        ('ended', 'Ended'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    caller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='made_calls')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_calls')
    call_type = models.CharField(max_length=10, choices=CALL_TYPES, default='voice')
    status = models.CharField(max_length=10, choices=CALL_STATUS, default='outgoing')
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(blank=True, null=True)
    duration = models.DurationField(blank=True, null=True)
    
    class Meta:
        ordering = ['-started_at']
    
    def __str__(self):
        return f"{self.caller.username} -> {self.receiver.username} ({self.call_type})"

class TypingIndicator(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='typing_indicators')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    is_typing = models.BooleanField(default=False)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('chat', 'user')
    
    def __str__(self):
        return f"{self.user.username} typing in {self.chat}"