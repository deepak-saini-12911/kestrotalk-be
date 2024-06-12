import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Message, ChatStarted, Chatroom, CustomerSupport
from account.models import User
from userprofile.models import UserProfile, Wallet
from astrologerprofile.models import AstrologerProfile
from datetime import datetime
from django.utils import timezone
from account.models import FCMTokens, User
from .fcm_manager import sendPush
from django.db import transaction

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
        print(self.room_name)
        try:
            room_qry = await self.get_chat_room(self.room_name)
            print(room_qry)
            if not room_qry.is_support:
                await self.update_user_count(self.room_name, -1)
                await self.get_charges(self.room_name)
        except:
            pass
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.room_name
        )

    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json['message']
        
        # Send message to room group
        if 'attachment' in text_data_json:
            await self.handle_attachment(text_data_json)
            
        if "type" not in text_data_json:
            text_data_json['type'] = "chat_message"

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': text_data_json['type'],
                'message': message
            }
        )

    async def public_chat(self, event):
        message = event['message']
        await self.send(text_data=json.dumps({
                'message': message
            }))

    async def support_chat(self, event):
        message = event['message']
        await self.save_support_message(message['message'],message['msg_from'])
        await self.send(text_data=json.dumps({
                'message': message
            }))

    async def chat_message(self, event):
        message = event['message']

        if "from" in message:
            message['msg_from'] = message['from']

        print('here',message)
        user = await self.get_user_by_phone(message['sender'])
        user_profile = await self.get_user_profile(user)
        wallet = await self.get_wallet(user_profile)
        
        user_astro = await self.get_user_by_phone(message['astrologer'])
        astro_profile = await self.get_astrologer_profile(user_astro)

        query_exists = await self.get_chat_started(astro_profile, user_profile)
        rate = astro_profile.charges_per_min * 2
        print("wallet", (wallet.amount - rate * 5))
        if (wallet.amount - rate * 5) < 0 or not user_profile.first_free:
            # await self.channel_layer.group_send(
            #     self.room_group_name,
            #     {
            #         'type': 'chat_insufficient',
            #         'message': {
            #             'sender': message['sender'],
            #             'astrologer': message['astrologer'],
            #             'message': '',
            #             'error': 'Insufficient balance'
            #         }
            #     }
            # )
            await self.disconnect(close_code=1000)
            return
        
        if query_exists:
            last_query = await self.get_last_chat_started_instance(astro_profile, user_profile)
            # last_query = query.last()
            # if last_query.ended_at:
            #     qry = await self.create_chat_started(astro_profile, user_profile)
            # else:
            mins = (timezone.now() - last_query.started_at).total_seconds() / 60
            print(mins)
            print(not user_profile.first_free)
            if not user_profile.first_free:
                if mins>=5:
                    await self.disconnect(close_code=1000)
                    await self.end_chat_started(last_query)
                    return
                else:
                    await self.save_message(user_profile, astro_profile, message['message'], last_query, message['from'])

                    await self.send(text_data=json.dumps({
                        'message': message
                    }))

            if (wallet.amount - rate * mins) <= 0:
                # await self.self.send(text_data=
                #     {
                #         'type': 'chat_insufficient',
                #         'message': {
                #             'sender': message['sender'],
                #             'astrologer': message['astrologer'],
                #             'message': '',
                #             'error': 'Insufficient balance'
                #         }
                #     }
                # )
                await self.disconnect(close_code=1000)
                await self.end_chat_started(last_query)
                return
            else:
                # qry = await self.create_chat_started(astro_profile, user_profile)
                print(message)
                await self.save_message(user_profile, astro_profile, message['message'], last_query, message['from'])

                await self.send(text_data=json.dumps({
                    'message': message
                }))
        else:
            qry = await self.create_chat_started(astro_profile, user_profile)
            print(message)
            await self.save_message(user_profile, astro_profile, message['message'], qry, message['from'])

            await self.send(text_data=json.dumps({
                'message': message
            }))


    async def chat_time(self, event):
        message = event['message']

        user = await self.get_user_by_phone(message['sender'])
        user_profile = await self.get_user_profile(user)
        # print(user_profile)
        wallet = await self.get_wallet(user_profile)

        user_astro = await self.get_user_by_phone(message['astrologer'])
        astro_profile = await self.get_astrologer_profile(user_astro)

        rate = float(astro_profile.charges_per_min) * 2
        minutes = float(wallet.amount) / rate

        last_query = await self.get_last_chat_started_instance(astro_profile, user_profile)
        if not last_query:
            last_query = await self.create_chat_started(astro_profile, user_profile)
        # print(last_query.started_at)
        used_time = (timezone.now()-last_query.started_at).total_seconds()/60
        left_minutes = int(minutes) - int(used_time)
        await self.send(text_data=json.dumps({
            'type': 'chat_time',
            'message': {
                'sender': message['sender'],
                'time': left_minutes
            }
        }))

    async def handle_attachment(self, data):
        message_data = data['message']
        attachment_data = data['attachment']
        
        # Decode the image data
        format, imgstr = attachment_data.split(';base64,') 
        ext = format.split('/')[-1] 
        image = ContentFile(base64.b64decode(imgstr), name=f"temp.{ext}")

        user = await self.get_user_by_phone(message_data['sender'])
        user_profile = await self.get_user_profile(user)
        user_astro = await self.get_user_by_phone(message_data['astrologer'])
        astro_profile = await self.get_astrologer_profile(user_astro)

        msg_image = await self.create_msg_image(image)
        
        # Save the message with the image attached
        await self.save_message_with_attachment(user_profile, astro_profile, message_data['message'], msg_image, message_data['from'])

        await self.send(text_data=json.dumps({
            'type': 'chat_message',
            'message': message_data,
            'attachment': True
        }))

    @database_sync_to_async
    def create_msg_image(self, image):
        return MsgImages.objects.create(img=image, callstart=None)

    @database_sync_to_async
    def save_message_with_attachment(self, sender, recipient, message, image, msg_from):
        Message.objects.create(sender=sender, recipient=recipient, content=message, image=image, msg_from=msg_from)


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
    def update_wallet(self, wallet, new_amount):
        return wallet.update(amount=new_amount)

    @database_sync_to_async
    def get_astrologer_profile(self, user):
        return AstrologerProfile.objects.get(user=user)

    @database_sync_to_async
    def get_chat_started(self, astro_profile, user_profile):
        return ChatStarted.objects.filter(astrologer=astro_profile, user=user_profile, ended_at=None).exists()

    @database_sync_to_async
    def get_last_chat_started_instance(self, astro_profile, user_profile):
        try:
            return ChatStarted.objects.filter(astrologer=astro_profile, user=user_profile, ended_at=None).latest('started_at')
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
    def save_message(self, sender, recipient, message, chat_start, msg_from):
        Message.objects.create(sender=sender, recipient=recipient, content=message, chatstart=chat_start, msg_from=msg_from)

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

    @database_sync_to_async
    def get_fcm_tokens(self, user, astro):
        fcm = FCMTokens.objects.filter(user__in=[user,astro])
        tokens = [i.device_token for i in fcm]
        return tokens

    @database_sync_to_async
    def get_charges(self, chat_room):
        chat_room = chat_room[:8]+"-"+chat_room[8:12]+"-"+chat_room[12:16]+"-"+chat_room[16:20]+"-"+chat_room[20:]
        astro = Chatroom.objects.get(room_code=chat_room).user
        astro_profile = AstrologerProfile.objects.get(user=astro)
        chat_started = ChatStarted.objects.filter(astrologer=astro_profile).last()
        last_query_not_ended = ChatStarted.objects.filter(astrologer=astro_profile, user=chat_started.user, ended_at=None)
        if last_query_not_ended.exists():
            last_query = last_query_not_ended.latest('started_at')
            mins = (timezone.now() - last_query.started_at).total_seconds() / 60
            last_query.ended_at=timezone.now()
            with transaction.atomic():
                last_query.save()
            last_query.refresh_from_db()
            
            fcm = FCMTokens.objects.filter(user__in=[last_query.user.user,astro_profile.user])
            tokens = [i.device_token for i in fcm]
            try:
                sendPush("Chat Ended", "This chat has ended from other end.", tokens)
            except:
                print("failed to send notification.")
            user_profile = chat_started.user
            if user_profile.first_free:
                rate = astro_profile.charges_per_min
                astro_charge = mins*rate
                user_charges = astro_charge*2
                astro_wallet = Wallet.objects.get(user=astro, user_profile=None)
                new_amount_astro = astro_wallet.amount + astro_charge
                astro_wallet.amount=new_amount_astro
                last_query.astro_charge = astro_charge
                astro_wallet.save()
                last_query.save()

                user_wallet = Wallet.objects.get(user_profile=last_query.user)
                new_amount_user = user_wallet.amount - user_charges
                user_wallet.amount=new_amount_user
                user_wallet.save()
            
            else:
                user_profile.first_free = True
                user_profile.save()
                free_mins = astro_profile.free_mins
                astro_profile.free_mins = free_mins - mins
                astro_profile.save()

            return 
        else:
            return 

    @database_sync_to_async
    def save_support_message(self, message, msg_from):
        CustomerSupport.objects.create(message=message, msg_from=msg_from)

    @database_sync_to_async
    def get_chat_room(self, room_name):
        room_name = room_name[:8]+"-"+room_name[8:12]+"-"+room_name[12:16]+"-"+room_name[16:20]+"-"+room_name[20:]
        chat_room = Chatroom.objects.get(room_code=room_name)
        return chat_room
