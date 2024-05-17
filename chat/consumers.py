import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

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

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'message': message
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
