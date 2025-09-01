# consumers.py (for real-time messaging)
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Chat, Message, TypingIndicator

User = get_user_model()

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.chat_id = self.scope['url_route']['kwargs']['chat_id']
        self.chat_group_name = f'chat_{self.chat_id}'
        
        # Join chat group
        await self.channel_layer.group_add(
            self.chat_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        # Leave chat group
        await self.channel_layer.group_discard(
            self.chat_group_name,
            self.channel_name
        )
        
        # Clear typing indicator
        await self.clear_typing_indicator()
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type')
        
        if message_type == 'chat_message':
            message_content = data['message']
            
            # Save message to database
            message = await self.save_message(message_content)
            
            # Send message to chat group
            await self.channel_layer.group_send(
                self.chat_group_name,
                {
                    'type': 'chat_message',
                    'message': message_content,
                    'sender': self.scope['user'].username,
                    'timestamp': message.timestamp.strftime('%H:%M')
                }
            )
        
        elif message_type == 'typing':
            is_typing = data.get('is_typing', False)
            await self.update_typing_indicator(is_typing)
            
            # Send typing status to chat group
            await self.channel_layer.group_send(
                self.chat_group_name,
                {
                    'type': 'typing_status',
                    'user': self.scope['user'].username,
                    'is_typing': is_typing
                }
            )
    
    async def chat_message(self, event):
        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'chat_message',
            'message': event['message'],
            'sender': event['sender'],
            'timestamp': event['timestamp']
        }))
    
    async def typing_status(self, event):
        # Send typing status to WebSocket
        if event['user'] != self.scope['user'].username:
            await self.send(text_data=json.dumps({
                'type': 'typing_status',
                'user': event['user'],
                'is_typing': event['is_typing']
            }))
    
    @database_sync_to_async
    def save_message(self, content):
        chat = Chat.objects.get(id=self.chat_id)
        return Message.objects.create(
            chat=chat,
            sender=self.scope['user'],
            content=content,
            message_type='text'
        )
    
    @database_sync_to_async
    def update_typing_indicator(self, is_typing):
        chat = Chat.objects.get(id=self.chat_id)
        typing_indicator, created = TypingIndicator.objects.get_or_create(
            chat=chat,
            user=self.scope['user'],
            defaults={'is_typing': is_typing}
        )
        if not created:
            typing_indicator.is_typing = is_typing
            typing_indicator.save()
    
    @database_sync_to_async
    def clear_typing_indicator(self):
        try:
            chat = Chat.objects.get(id=self.chat_id)
            TypingIndicator.objects.filter(
                chat=chat,
                user=self.scope['user']
            ).update(is_typing=False)
        except Chat.DoesNotExist:
            pass

