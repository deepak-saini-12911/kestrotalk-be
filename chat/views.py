from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny,IsAuthenticated
# Create your views here.
from rest_framework import generics
from .models import Message, Chatroom, NotificationStore, ChatStarted, CallStarted, TempCallToken, UserDetails, Supportquery, LiveSession
from .serializer import MessageSerializer, ChatRoomSerializer, NotificationStoreSerializer, ChatStartedSerializer, CallStartedSerializer, TempCallTokenSerializer, UserDetailsSerializer, CallStartedPOSTSerializer, MsgImagesSerializer, SupportquerySerializer, LiveSessionSerializer
from userprofile.models import UserProfile, Wallet
from userprofile.serializer import UserProfileSerializers
from astrologerprofile.models import AstrologerProfile
from astrologerprofile.serializer import AstrologerProfileSerializers
from rest_framework.response import Response
from .serializer import AssignAstro,AssignAstroSerializer, AssignAgentSerialzier
from rest_framework import status
from .fcm_manager import sendPush
from account.models import FCMTokens, User
from agora.views import Agora
from django.utils import timezone   
from django.db.models import OuterRef, Subquery, Min, F, Value, Sum
from django.db.models.functions import Concat
from django.db import models
from .helper import *
from datetime import datetime
from django.db.models import Max

class MessageListCreateAPIView(generics.ListCreateAPIView):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer

class ChatRoomApi(APIView):
    permission_classes = [IsAuthenticated]
    queryset = Chatroom.objects.all()
    serializer_class = ChatRoomSerializer

    def get(self, request):
        if request.user.astrologer:
            chatrooms = Chatroom.objects.filter(user=request.user)
            if len(chatrooms)==0:
                serializer = ChatRoomSerializer(data={'user':request.user.pk})
                
                if serializer.is_valid():
                    serializer.save()
                else:
                    return Response({"errors":serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
            else:
                serializer = ChatRoomSerializer(chatrooms, many=True)

            data = serializer.data
            if type(data)!=list:
                data = [data]
            
            return Response({"chatroom":data[0]}, status=status.HTTP_200_OK)
        else:
            return Response({"errors":"Please ask an astrologer to start the chat."}, status=status.HTTP_403_FORBIDDEN)

class ChatRoomTimer(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user_profile = UserProfile.objects.get(pk=request.GET.get("user"))
        wallet = Wallet.objects.get(user_profile=user_profile)
        
        astro_profile = request.GET.get("astrologer")
        astro_profile = AstrologerProfile.objects.get(pk=astro_profile)
        chat_room = Chatroom.objects.get(user=astro_profile.user).room_code

        rate = astro_profile.charges_per_min * 2
        mins = wallet.amount/rate
        response = {
            "astrologer":astro_profile.user.phone_no,
            "chat_room":chat_room,
            "chat_time": mins,
            "user":user_profile.user.phone_no
        }

        return Response(response)

class ChatHistoryApi(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        astro_profile = request.GET.get("astrologer")
        astro_profile = AstrologerProfile.objects.get(pk=astro_profile)
        
        user_profile = request.GET.get("user")
        user_profile = UserProfile.objects.get(pk=user_profile)

        hist = Message.objects.filter(sender=user_profile, recipient=astro_profile)
        data = MessageSerializer(hist, many=True)

        return Response(data.data)

class ChatHistoryListApi(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_profile = request.GET.get("user")
        astro_profile = request.GET.get("astrologer")
        if user_profile:
            user_profile = UserProfile.objects.get(pk=user_profile)
            chat_list = ChatStarted.objects.filter(user=user_profile)
        else:
            astro_profile = AstrologerProfile.objects.get(pk=astro_profile)
            chat_list = ChatStarted.objects.filter(astrologer=astro_profile)

        # distinct_chat_list = chat_list.values('user', 'astrologer').distinct()
        latest_chat_ids = chat_list.values('user', 'astrologer').annotate(latest_chat_id=Max('id')).values_list('latest_chat_id', flat=True)
        distinct_chat_list = ChatStarted.objects.filter(id__in=latest_chat_ids)
        serializer = ChatStartedSerializer(distinct_chat_list, many=True)

        return Response(serializer.data)
   

class CallHistoryListApi(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_profile = request.GET.get("user")
        astro_profile = request.GET.get("astrologer")
        if user_profile:
            user_profile = UserProfile.objects.get(pk=user_profile)
            call_list = CallStarted.objects.filter(user=user_profile)
        else:
            astro_profile = AstrologerProfile.objects.get(pk=astro_profile)
            call_list = CallStarted.objects.filter(astrologer=astro_profile)
        serializer = CallStartedSerializer(call_list, many=True)

        return Response(serializer.data)
class AssignAstroCancelApi(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self,request):

        query = AssignAstro.objects.filter(user=request.GET.get('user'),astrologer=request.GET.get('astrologer'),cancled=False,accepted=False,rejected=False).last()
        # if query.accepted:
        #     return Response({"data":"Already accepted."})
        # if request.GET.get['status'].lower()=='accept':
        #     query.accepted = True
        # else:
        #     query.rejected = True
        query.cancled = True
        query.save()

        token_query = FCMTokens.objects.filter(user=query.astrologer.user)
        fcm_tokens = [i.device_token for i in token_query if i.device_token!=""]
        notification_data = {"sent_to":query.user.id, "head":f"{query.request_for} Request Cancelled", "message":f"Your {query.request_for} request is cancelled by {query.user.full_name}."}
        notiserializer = NotificationStoreSerializer(data=notification_data)
        if notiserializer.is_valid():
            notiserializer.save()
        try:
            sendPush(query.user.full_name, f"Your {query.request_for} request is cancelled by {query.user.full_name}.", fcm_tokens, {"service":"False"})
        except Exception as e:
            print("Error while sending push notification",e)
        return Response({"data":"Cancelled."})

class AssignAstroApi(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        astro_profile = AstrologerProfile.objects.get(user=request.user)
        assign_pending = AssignAstro.objects.filter(astrologer=astro_profile, accepted=False, rejected=False, cancled=False)

        serializer = AssignAstroSerializer(assign_pending, many=True)
        # data = []
        for i in serializer.data:
            i['user_details'] = UserProfileSerializers(UserProfile.objects.get(id=i['user'])).data
            i['user_profile'] = UserDetailsSerializer(UserDetails.objects.filter(user=UserProfile.objects.get(id=i['user']).user).last()).data
            # i['user'] = UserProfile.objects.get(id=i['user']).user.phone_number
            # i['user'] = UserDetails.objects.filter(user=UserProfile.objects.get(id=i['user']).user).last().id
        return Response(serializer.data)

    def post(self,request):
        user_profile = UserProfile.objects.get(user=request.user)
        if "request_for" not in request.data:
            request_for = "chat"
        else:
            request_for = request.data['request_for'].lower()

        try:
            assign_astro = AssignAstro.objects.get(user=user_profile, accepted=False, rejected=False, cancled=False)
            serializer = AssignAstroSerializer(assign_astro)

            return Response(serializer.data)
        except:
            serializer = AssignAstroSerializer(data={"user":user_profile, "astrologer":request.data['astrologer'], "request_for":request_for, "user_details":request.data['user_details']})
            
            astro_profile = AstrologerProfile.objects.get(pk=request.data['astrologer'])
            wallet = Wallet.objects.get(user_profile=user_profile)
            rate = astro_profile.charges_per_min * 2
            mins = wallet.amount/rate

            token_query = FCMTokens.objects.filter(user=astro_profile.user)
            fcm_tokens = [i.device_token for i in token_query if i.device_token!=""]
            

            if mins<5 and user_profile.first_free:
                return Response({"error":"Please recharge to continue chat."})

            else:
                if not user_profile.first_free and astro_profile.free_mins<=0:
                    return Response({"error":"Astrologer is not available for free chat."})
                

            notification_data = {"sent_to":astro_profile.user.id, "head":"New Chat Request", "message":f"{user_profile.full_name} is waiting in queue for you. With request for {request_for}"}
            notiserializer = NotificationStoreSerializer(data=notification_data)
            if notiserializer.is_valid():
                notiserializer.save()
            if not serializer.is_valid():
                return Response(serializer.errors)

            serializer.save()

            serializer.data['astrologer_details'] = AstrologerProfileSerializers(astro_profile).data
            try:
                dataObject = stringify_values(UserProfileSerializers(user_profile).data)
                user_details = stringify_values(UserDetailsSerializer(UserDetails.objects.filter(user=user_profile.user).last()).data)

                # Ensure final_data also has string values for all nested items
                final_data = stringify_values(serializer.data.copy())
                final_data['user_details'] = str(dataObject)
                final_data['user_profile'] = str(user_details)
                final_data['service'] = 'True'
                sendPush(astro_profile.name, f"{user_profile.full_name} is waiting in queue for you. With request for {request_for}", fcm_tokens, final_data)
            except Exception as e:
                print("Error while sending push notification",e)

            return Response(serializer.data)

    def patch(self,request):

        query = AssignAstro.objects.filter(user=request.GET.get('user'),astrologer=request.GET.get('astrologer'),cancled=False,accepted=False,rejected=False).last()
        if query.accepted:
            return Response({"data":"Already accepted."})
            
        if 'accept' in request.GET.get('status').lower():
            query.accepted = True
        else:
            query.rejected = True
        query.save()

        token_query = FCMTokens.objects.filter(user=query.user.user)
        fcm_tokens = [i.device_token for i in token_query if i.device_token!=""]
        Astro_details = AstrologerProfileSerializers(AstrologerProfile.objects.get(id=request.GET.get('astrologer')))
        notification_data = {"sent_to":query.user.id, "head":f"New {query.request_for} Request", "message":f"Your {query.request_for} request is {request.GET.get('status')} by {query.astrologer.name}."}
        notiserializer = NotificationStoreSerializer(data=notification_data)
        if notiserializer.is_valid():
            notiserializer.save()
        try:
            dataObject = {str(key): str(value) for key, value in Astro_details.data.items()}
            sendPush(query.user.full_name, f"Your {query.request_for} request is {request.GET.get('status')} by {query.astrologer.name}.", fcm_tokens, dataObject)
        except Exception as e:
            print("Error while sending push notification",e)
        return Response({"data":"Accepted."})

class ShowNotificationAPIview(APIView):
    permission_classes = [IsAuthenticated,]
    def get(self, request, pk=None, format=None):
        if pk:
            data = self.get_object(pk)
            serializer = NotificationStoreSerializer(data)
            return Response(serializer.data)

        else:
            noti_seen = request.GET.get('resolved')
            if noti_seen:
                noti_seen = True
            else:
                noti_seen = False
            data = NotificationStore.objects.filter(sent_to=request.user, seen=noti_seen).order_by('-created_at')
            serializer = NotificationStoreSerializer(data, many=True)

            return Response(serializer.data)   

# Define your Django view
def video_call(request):
    return Agora.as_view(
        app_id='1cd2434eb0e04682a8cd9e7a497f0016',
        channel=request.GET.get('room_code')
    )(request)

from .agora_key.RtcTokenBuilder import RtcTokenBuilder, Role_Attendee, Role_Publisher
from pusher import Pusher
import os, json, time

# # Instantiate a Pusher Client
pusher_client = Pusher(
  app_id='1808504',
  key='18a166f7669d1a5cc331',
  secret='335f24dd9ff00b3476e3',
  cluster='ap2',
  ssl=True
)

class PusherAuth(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        payload = pusher_client.authenticate(
            channel=request.POST['channel_name'],
            socket_id=request.POST['socket_id'],
            custom_data={
                'user_id': request.user.id,
                'user_info': {
                    'id': request.user.id,
                    'name': request.user.username
                }
            })
        return Response(payload)

class GenerateAgoraToken(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        # appID = os.environ.get('AGORA_APP_ID')
        appID = '1cd2434eb0e04682a8cd9e7a497f0016'
        # appCertificate = os.environ.get('AGORA_APP_CERTIFICATE')
        appCertificate = '3ca7b38d6a834f6a9f01e494b59f662b'
        # channelName = json.loads(request.body.decode(
        #     'utf-8'))['channelName']
        channelName = request.data['channelName']
        # userAccount = request.user.phone_no
        expireTimeInSeconds = 3600 * 24 * 7
        currentTimestamp = int(time.time())
        privilegeExpiredTs = currentTimestamp + expireTimeInSeconds

        token = RtcTokenBuilder.buildTokenWithUid(
            appID, appCertificate, channelName, 0, Role_Publisher, privilegeExpiredTs)
        chat_room = channelName[:8]+"-"+channelName[8:12]+"-"+channelName[12:16]+"-"+channelName[16:20]+"-"+channelName[20:]
        chat_check = True
        try:
            chatroom = Chatroom.objects.get(room_code=chat_room)
            temp_token = TempCallToken.objects.filter(chatroom=chatroom)
        except:
            livesession = LiveSession.objects.get(live_room=chat_room)
            temp_token = TempCallToken.objects.filter(livesession=livesession)
            chat_check = False

        if len(temp_token)>0:
            temp_token = temp_token.last()
            if (timezone.now()-temp_token.created_at).total_seconds() >= expireTimeInSeconds:
                temp_token.delete()
                if chat_check:
                    serializer = TempCallTokenSerializer(data={"chatroom":chatroom.id, "call_token":token})
                else:
                    serializer = TempCallTokenSerializer(data={"livesession":livesession.id, "call_token":token})
                if not serializer.is_valid():
                    return Response({"error":serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
                serializer.save()
                print(serializer.data)
            else:
                token = temp_token.call_token
        else:
            if chat_check:
                serializer = TempCallTokenSerializer(data={"chatroom":chatroom.id, "call_token":token})
            else:
                serializer = TempCallTokenSerializer(data={"livesession":livesession.id, "call_token":token})
            if not serializer.is_valid():
                return Response({"error":serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
            serializer.save()        
        return Response({'token': token, 'appID': appID})


class CallUserAPI(APIView):
    permission_classes = [IsAuthenticated]

    def post(self,request):
        # body = json.loads(request.body.decode('utf-8'))
        body = request.data.copy()
        user_to_call = body['user_to_call']
        channel_name = body['channel_name']
        caller = request.user.id

        pusher_client.trigger(
            'presence-online-channel',
            'make-agora-call',
            {
                'userToCall': user_to_call,
                'channelName': channel_name,
                'from': caller
            }
        )
        return Response({'message': 'call has been placed'})

class CallStartAPI(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = User.objects.get(phone_no=request.data['user'])
        user_profile = UserProfile.objects.get(user=user)

        astro = User.objects.get(phone_no=request.data['astrologer'])
        astro_profile = AstrologerProfile.objects.get(user=astro)

        serializer = CallStartedPOSTSerializer(data = {"user":user_profile.id,"astrologer":astro_profile.id, "started_at":timezone.now()})
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def patch(self, request):
        user = User.objects.get(phone_no=request.data['user'])
        user_profile = UserProfile.objects.get(user=user)

        astro = User.objects.get(phone_no=request.data['astrologer'])
        astro_profile = AstrologerProfile.objects.get(user=astro)

        query = CallStarted.objects.filter(user=user_profile, astrologer=astro_profile, ended_at=None)

        serializer = CallStartedPOSTSerializer(query, {"user":user_profile.id, "astrologer":astro_profile.id,"ended_at":timezone.now()}, many=True)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class DeductBalance(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        astro = User.objects.get(phone_no=request.data['astrologer'])
        astro_profile = AstrologerProfile.objects.get(user=astro)

        call_started = CallStarted.objects.filter(astrologer=astro_profile, ended_at=None).last()
        mins = (timezone.now() - call_started.started_at).total_seconds() / 60
        rate = astro_profile.charges_per_min
        astro_charge = mins*rate
        user_charges = astro_charge*2
        astro_wallet = Wallet.objects.get(user=astro)
        new_amount_astro = astro_wallet.amount + astro_charge
        astro_wallet.amount=new_amount_astro
        astro_wallet.save()

        call_started.astro_charge = astro_charge
        call_started.ended_at = timezone.now()
        call_started.save()

        user_wallet = Wallet.objects.get(user_profile=call_started.user)
        new_amount_user = user_wallet.amount - user_charges
        user_wallet.amount=new_amount_user
        user_wallet.save()

        return Response({"message":f"Called ended, Balance of Rs. {user_charges} has been deducted from your wallet."}, status=status.HTTP_201_CREATED)

class UserDetailsApi(APIView):
    permission_classes = [IsAuthenticated]

    def parse_date(self, date_string):
        # List of possible date formats
        date_formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%B %d, %Y, %I:%M %p",
            "%m/%d/%Y %H:%M:%S %p",
            # Add other formats as needed
        ]
        
        for date_format in date_formats:
            try:
                return datetime.strptime(date_string, date_format)
            except ValueError:
                continue
        raise ValueError(f"Date format for '{date_string}' not recognized.")

    def get(self, request):
        inst_id = request.GET.get('user')
        if inst_id:
            details_user = UserDetails.objects.filter(id=inst_id)
            serializer = UserDetailsSerializer(details_user)

        else:
            subquery = UserDetails.objects.values('dob', 'tob').annotate(
                min_id=Min('id')
            ).values('min_id')

            # Use the subquery to filter the UserDetails queryset
            details_user = UserDetails.objects.filter(user=request.user,id__in=Subquery(subquery)).annotate(
                combined_datetime=Concat(F('dob'), Value(' '), F('tob'), output_field=models.CharField())
            )
            serializer = UserDetailsSerializer(details_user, many=True)
        
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        mutable_data = request.data.copy()
        mutable_data['user'] = request.user.id
        dob = self.parse_date(mutable_data['dob'])
        mutable_data['dob'] = dob.strftime("%Y-%m-%d")
        serializer = UserDetailsSerializer(data=mutable_data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class AstrologerHistoryList(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_profile = request.GET.get("user")
        astro_profile = request.GET.get("astrologer")
        if user_profile:
            user_profile = UserProfile.objects.get(pk=user_profile)
            chat_list = ChatStarted.objects.filter(user=user_profile)
            call_list = CallStarted.objects.filter(user=user_profile)

        else:
            astro_profile = AstrologerProfile.objects.get(pk=astro_profile)
            chat_list = ChatStarted.objects.filter(astrologer=astro_profile)
            call_list = CallStarted.objects.filter(astrologer=astro_profile)

        serializer_call = CallStartedSerializer(call_list, many=True)
        serializer = ChatStartedSerializer(chat_list, many=True)
        astro_charge_chat = chat_list.aggregate(total_charge=Sum('astro_charge'))['total_charge']
        astro_charge_call = call_list.aggregate(total_charge=Sum('astro_charge'))['total_charge']
        if not astro_charge_chat:
            astro_charge_chat = 0
        
        if not astro_charge_call:
            astro_charge_call = 0

        # Get current date and first day of the current month
        current_date = datetime.now().date()
        first_day_of_month = current_date.replace(day=1)

        # Filter chat and call lists for today
        chat_list_today = chat_list.filter(started_at__date=current_date)
        call_list_today = call_list.filter(started_at__date=current_date)

        # Filter chat and call lists for the current month
        chat_list_month = chat_list.filter(started_at__date__gte=first_day_of_month)
        call_list_month = call_list.filter(started_at__date__gte=first_day_of_month)

        # Calculate today's earnings
        today_earning_chat = chat_list_today.aggregate(total_charge=Sum('astro_charge'))['total_charge'] or 0
        today_earning_call = call_list_today.aggregate(total_charge=Sum('astro_charge'))['total_charge'] or 0

        # Calculate monthly earnings
        monthly_earning_chat = chat_list_month.aggregate(total_charge=Sum('astro_charge'))['total_charge'] or 0
        monthly_earning_call = call_list_month.aggregate(total_charge=Sum('astro_charge'))['total_charge'] or 0

        if not monthly_earning_call:
            monthly_earning_call = 0
            today_earning_call = 0
        
        if not monthly_earning_chat:
            monthly_earning_chat = 0
            today_earning_chat = 0
        
        return Response({"call":serializer_call.data, "chat":serializer.data, "lifetime_earning":astro_charge_chat+astro_charge_call, "monthly_earning":monthly_earning_call+monthly_earning_chat, "today_earning":today_earning_call+today_earning_chat})

class UploadImages(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        astro_profile = request.GET.get("astrologer")
        user_profile = request.GET.get("user")
        
        astro_profile = AstrologerProfile.objects.get(id=astro_profile)
        user_profile = UserProfile.objects.get(id=user_profile)

        callstart = CallStarted.objects.filter(astrologer=astro_profile, user=user_profile)

        get_images = MsgImages.objects.filter(callstart__in=callstart)
        serializer = MsgImagesSerializer(get_images, many=True)
        return Response(serializer.data)

    def post(self, request):
        astro_profile_id = request.data["astrologer"]
        user_profile_id = request.data["user"]
        
        try:
            astro_profile = AstrologerProfile.objects.get(id=astro_profile_id)
            user_profile = UserProfile.objects.get(id=user_profile_id)
        except AstrologerProfile.DoesNotExist:
            return Response({'error': 'Astrologer profile not found'}, status=status.HTTP_404_NOT_FOUND)
        except UserProfile.DoesNotExist:
            return Response({'error': 'User profile not found'}, status=status.HTTP_404_NOT_FOUND)

        callstart = CallStarted.objects.filter(astrologer=astro_profile, user=user_profile).last()
        
        if not callstart:
            return Response({'error': 'CallStart not found'}, status=status.HTTP_404_NOT_FOUND)

        # Add callstart to the request data
        mutable_data = request.data.copy() 
        mutable_data['callstart'] = callstart.id

        serializer = MsgImagesSerializer(data=mutable_data)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ChatRoomSupportApi(APIView):
    permission_classes = [AllowAny]

    queryset = Chatroom.objects.all()
    serializer_class = ChatRoomSerializer

    def get(self, request):
        serializer = ChatRoomSerializer(data={'is_support':True})
        
        if serializer.is_valid():
            serializer.save()
        else:
            return Response({"errors":serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.data
        
        users = User.objects.filter(admin=True)
        notification_data = []
        fcm_tokens = []
        for user in users:
            token_query = FCMTokens.objects.filter(user=user)
            fcm_token = [i.device_token for i in token_query if i.device_token!=""]
            fcm_tokens += fcm_token
            notification_data.append({"sent_to":user.id, "head":"New Support Chat", "message":f"A customer is waiting for support with chat id:{data['room_code']}"})
        notiserializer = NotificationStoreSerializer(data=notification_data, many=True)
        if notiserializer.is_valid():
            notiserializer.save()
        try:
            sendPush("New Support Chat", f"A customer is waiting for support with chat id:{data['room_code']}", fcm_tokens, {"service":"False"})
        except Exception as e:
            print("Error while sending push notification",e)
        return Response({"chatroom":data}, status=status.HTTP_200_OK)

class AssignAgentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        room_code = request.data['chat_room']
        mutable_data = request.data.copy()

        chat_room = Chatroom.objects.get(room_code=room_code)
        mutable_data['user'] = request.user.id
        mutable_data['chat_room'] = chat_room.id

        try:
            assign_agent = AssignAgent.objects.get(user=request.user, chat_room=chat_room)
            noti = NotificationStore.objects.filter(message__contains=room_code)
            noti.update(seen=True)
            return Response({"error": "Another executive is already attending this customer."}, status=status.HTTP_200_OK)
        except:
            serializer = AssignAgentSerialzier(data=mutable_data)

            if not serializer.is_valid():
                return Response(serializer.errros, status=status.HTTP_400_BAD_REQUEST)
            noti = NotificationStore.objects.filter(message__contains=room_code)
            noti.update(seen=True)
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

class SupportqueryApi(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        pk = request.GET.get('pk')
        if pk:
            supportquery = Supportquery.objects.get(id=pk)
            serializer = SupportquerySerializer(supportquery)
        else:
            supportquery = Supportquery.objects.all()
            serializer = SupportquerySerializer(supportquery, many=True)
        
        return Response(serializer.data, status=status.HTTP_200_ok)

    def post(self, request):
        serializer = SupportquerySerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

class LiveSessionApi(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        pk = request.GET.get('pk')
        if pk:
            live_session = LiveSession.objects.get(id=pk)
            agora = TempCallToken.objects.get(livesession=live_session)
            serializer = LiveSessionSerializer(live_session)
            data = serializer.data.copy()
            data['agora'] = agora.call_token
        else:
            live_session = LiveSession.objects.filter(end=None)
            serializer = LiveSessionSerializer(live_session, many=True)
            data = serializer.data.copy()
        return Response(data, status=status.HTTP_200_OK)

    def post(self,request):

        serializer = LiveSessionSerializer(data={"user":request.user.id})
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        serializer.save()
        users = User.objects.filter(user=True)
        tokens = FCMTokens.objects.filter(user__in=users)
        fcm_tokens = [i.device_token for i in tokens]
        Astrologerprofile = AstrologerProfile.objects.get(user=request.user)
        try:
            payload = {str(i):str(j) for i, j in serializer.data.items()}
            sendPush(Astrologerprofile.name, f"{Astrologerprofile.name} has started Live Session.", fcm_tokens, payload)
        except Exception as e:
            print("Failed to send notifications.", e)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request):
        pk = request.GET.get('pk')
        live_session = LiveSession.objects.get(id=pk)
        serializer = LiveSessionSerializer(live_session, data={'end':timezone.now()}, partial=True)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        serialzier.save()
        return Response(serializer.data, status=status.HTTP_200_OK)