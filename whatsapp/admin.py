# admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'phone_number', 'is_online', 'last_seen')
    list_filter = ('is_online', 'is_staff', 'is_active', 'date_joined')
    search_fields = ('username', 'first_name', 'last_name', 'phone_number', 'email')
    ordering = ('-date_joined',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('WhatsApp Info', {
            'fields': ('phone_number', 'profile_picture', 'status_message', 'is_online', 'blocked_users')
        }),
    )

@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'chat_type', 'created_at', 'updated_at', 'participant_count')
    list_filter = ('chat_type', 'created_at')
    search_fields = ('name', 'description')
    filter_horizontal = ('participants', 'admins')
    readonly_fields = ('id', 'created_at', 'updated_at')
    
    def participant_count(self, obj):
        return obj.participants.count()
    participant_count.short_description = 'Participants'

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'chat', 'message_type', 'content_preview', 'timestamp', 'is_read')
    list_filter = ('message_type', 'timestamp', 'is_read')
    search_fields = ('content', 'sender__username', 'chat__name')
    readonly_fields = ('id', 'timestamp')
    
    def content_preview(self, obj):
        return obj.content[:50] + "..." if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'

@admin.register(Status)
class StatusAdmin(admin.ModelAdmin):
    list_display = ('user', 'status_type', 'content_preview', 'created_at', 'expires_at', 'viewer_count')
    list_filter = ('status_type', 'created_at')
    search_fields = ('content', 'user__username')
    readonly_fields = ('id', 'created_at')
    
    def content_preview(self, obj):
        return obj.content[:30] + "..." if len(obj.content) > 30 else obj.content
    content_preview.short_description = 'Content'
    
    def viewer_count(self, obj):
        return obj.viewers.count()
    viewer_count.short_description = 'Views'

@admin.register(Community)
class CommunityAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_by', 'member_count', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'description', 'created_by__username')
    filter_horizontal = ('admins', 'members')
    readonly_fields = ('id', 'created_at')
    
    def member_count(self, obj):
        return obj.members.count()
    member_count.short_description = 'Members'

@admin.register(Call)
class CallAdmin(admin.ModelAdmin):
    list_display = ('caller', 'receiver', 'call_type', 'status', 'started_at', 'duration')
    list_filter = ('call_type', 'status', 'started_at')
    search_fields = ('caller__username', 'receiver__username')
    readonly_fields = ('id', 'started_at')

@admin.register(MessageRead)
class MessageReadAdmin(admin.ModelAdmin):
    list_display = ('message', 'user', 'read_at')
    list_filter = ('read_at',)
    search_fields = ('message__content', 'user__username')

@admin.register(TypingIndicator)
class TypingIndicatorAdmin(admin.ModelAdmin):
    list_display = ('user', 'chat', 'is_typing', 'last_updated')
    list_filter = ('is_typing', 'last_updated')
    search_fields = ('user__username', 'chat__name')

@admin.register(CommunityGroup)
class CommunityGroupAdmin(admin.ModelAdmin):
    list_display = ('community', 'chat', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('community__name', 'chat__name')