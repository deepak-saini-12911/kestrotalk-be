import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Message, ChatStarted
from account.models import User
from userprofile.models import UserProfile, Wallet
from astrologerprofile.models import AstrologerProfile
from datetime import datetime
from django.utils import timezone
class ChatConsumer(AsyncWebsocketConsumer):
    user_counts = {}

    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'

        await self.update_user_count(self.room_name, 1)

        if await self.get_user_count(self.room_name) > 2:
            await self.update_user_count(self.room_name, -1)
            await self.close()
        else:
            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )
            await self.accept()

    async def disconnect(self, close_code):
        await self.update_user_count(self.room_name, -1)
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json['message']
        
        # Send message to room group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message
            }
        )

    async def chat_message(self, event):
        message = event['message']

        user = await self.get_user_by_phone(message['sender'])
        user_profile = await self.get_user_profile(user)
        wallet = await self.get_wallet(user_profile)
        
        user_astro = await self.get_user_by_phone(message['astrologer'])
        astro_profile = await self.get_astrologer_profile(user_astro)

        query_exists = await self.get_chat_started(astro_profile, user_profile)
        rate = astro_profile.charges_per_min * 2
        
        if (wallet.amount - rate * 5) < 0:
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': {
                        'user': message['sender'],
                        'astrologer': message['astrologer'],
                        'message': '',
                        'error': 'Insufficient balance'
                    }
                }
            )
            return
        
        if query_exists:
            last_query = await self.get_last_chat_started_instance(astro_profile, user_profile)
            # last_query = query.last()
            if last_query.ended_at:
                qry = await self.create_chat_started(astro_profile, user_profile)
            else:
                mins = (timezone.now() - last_query.started_at).total_seconds() / 60
                if (wallet.amount - rate * mins) == 0:
                    await self.channel_layer.group_send(
                        self.room_group_name,
                        {
                            'type': 'chat_message',
                            'message': {
                                'user': message['sender'],
                                'astrologer': message['astrologer'],
                                'message': '',
                                'error': 'Insufficient balance'
                            }
                        }
                    )
                    await self.end_chat_started(last_query)
                    return
        # else:
        qry = await self.create_chat_started(astro_profile, user_profile)
        print(message)
        await self.save_message(user_profile, astro_profile, message['message'], qry)

        await self.send(text_data=json.dumps({
            'message': message
        }))


    async def chat_time(self, event):
        message = event['message']

        user = await self.get_user_by_phone(message['user'])
        user_profile = await self.get_user_profile(user)
        wallet = await self.get_wallet(user_profile)

        user_astro = await self.get_user_by_phone(message['astrologer'])
        astro_profile = await self.get_astrologer_profile(user_astro)

        rate = float(astro_profile.charges_per_min) * 2
        minutes = float(wallet.amount) / rate
        await self.send(text_data=json.dumps({
            'time': {
                'user': message['user'],
                'time': minutes
            }
        }))

    @database_sync_to_async
    def get_user_by_phone(self, phone_no):
        return User.objects.get(phone_no=phone_no)

    @database_sync_to_async
    def get_user_profile(self, user):
        return UserProfile.objects.get(user=user)

    @database_sync_to_async
    def get_wallet(self, user_profile):
        return Wallet.objects.get(user_profile=user_profile)

    @database_sync_to_async
    def get_astrologer_profile(self, user):
        return AstrologerProfile.objects.get(user=user)

    @database_sync_to_async
    def get_chat_started(self, astro_profile, user_profile):
        return ChatStarted.objects.filter(astrologer=astro_profile, user=user_profile).exists()

    @database_sync_to_async
    def get_last_chat_started_instance(self, astro_profile, user_profile):
        try:
            return ChatStarted.objects.filter(astrologer=astro_profile, user=user_profile).latest('started_at')
        except ChatStarted.DoesNotExist:
            return None

    @database_sync_to_async
    def create_chat_started(self, astro_profile, user_profile):
        return ChatStarted.objects.create(astrologer=astro_profile, user=user_profile, started_at=datetime.now())

    @database_sync_to_async
    def end_chat_started(self, chat_started):
        chat_started.ended_at = datetime.now()
        chat_started.save()

    @database_sync_to_async
    def save_message(self, sender, recipient, message, chat_start):
        Message.objects.create(sender=sender, recipient=recipient, content=message, chatstart=chat_start)

    @database_sync_to_async
    def update_user_count(self, room_name, count_change):
        if room_name in self.user_counts:
            self.user_counts[room_name] += count_change
        else:
            self.user_counts[room_name] = count_change

        if self.user_counts[room_name] <= 0:
            del self.user_counts[room_name]

    @database_sync_to_async
    def get_user_count(self, room_name):
        return self.user_counts.get(room_name, 0)
