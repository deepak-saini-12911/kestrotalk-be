import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Message, ChatStarted
from account.models import User
from userprofile.models import UserProfile, Wallet
from astrologerprofile.models import AstrologerProfile
from datetime import date, datetime

class ChatConsumer(AsyncWebsocketConsumer):
    # Dictionary to track the number of users in each room
    user_counts = {}

    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'

        # Ensure thread safety for shared data
        await self.update_user_count(self.room_name, 1)

        # Check if the room already has 2 users
        if await self.get_user_count(self.room_name) > 2:
            await self.update_user_count(self.room_name, -1)
            await self.close()
        else:
            # Join room group
            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )
            await self.accept()

    async def disconnect(self, close_code):
        # Ensure thread safety for shared data
        await self.update_user_count(self.room_name, -1)

        # Leave room group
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
        user = User.objects.get(phone_no=message['sender'])
        user_profile = UserProfile.objects.get(user=user)
        wallet = Wallet.objects.get(user_profile=user_profile)

        user_astro = User.objects.get(phone_no=message['astrologer'])
        astro_profile = AstrologerProfile.objects.get(user=user_astro)

        query = ChatStarted.objects.filter(astrologer=astro_profile, user=user_profile)
        rate = astro_profile.charges_per_min * 2
        if (wallet.amount - rate*5)<0:
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    "message" : {
                        "user" : message['sender'],
                        "astrologer":message['astrologer'],
                        "message":"",
                        "error":"Insufficient balance"
                    }
                }
            )
        if len(query)>0:
            if query.last().ended_at:
                qry = ChatStarted(astrologer=astro_profile, user=user_profile, started_at=date)
                qry.save()
            else:
                qry = query.last()
                mins = (datetime.now() - qry.started_at).total_seconds()/60
                if (wallet.amount - rate*mins)==0:
                    await self.channel_layer.group_send(
                        self.room_group_name,
                        {
                            'type': 'chat_message',
                            "message" : {
                                "user" : message['sender'],
                                "astrologer":message['astrologer'],
                                "message":"",
                                "error":"Insufficient balance"
                            }
                        }
                    )
                    qry.ended_at = datetime.now()
                    qry.save()
        else:
            qry = ChatStarted(astrologer=astro_profile, user=user_profile, started_at=date)
            qry.save()

        instance = Message(sender=user_profile, recipient=astro_profile, message=message['message'], chatstart=qry)
        instance.save()
        
        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'message': message
        }))

    async def chat_time(self, event):
        user = User.objects.get(phone_no=message['sender'])
        user_profile = UserProfile.objects.get(user=user)
        wallet = Wallet.objects.get(user_profile=user_profile)

        user_astro = User.objects.get(phone_no=message['astrologer'])
        astro_profile = AstrologerProfile.objects.get(user=user_astro)

        query = ChatStarted.objects.filter(astrologer=astro_profile, user=user_profile)
        rate = float(astro_profile.charges_per_min) * 2
        minutes = float(wallet.amount)/rate
        await self.send(text_data=json.dumps({
            'time':  {
                "user" : message['sender'],
                "time" : minutes
            }
        }))

    @database_sync_to_async
    def update_user_count(self, room_name, count_change):
        if room_name in self.user_counts:
            self.user_counts[room_name] += count_change
        else:
            self.user_counts[room_name] = count_change

        # Remove room entry if the count drops to 0 to save memory
        if self.user_counts[room_name] <= 0:
            del self.user_counts[room_name]

    @database_sync_to_async
    def get_user_count(self, room_name):
        return self.user_counts.get(room_name, 0)
