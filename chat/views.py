from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny,IsAuthenticated
# Create your views here.
from rest_framework import generics
from .models import Message, Chatroom, NotificationStore
from .serializer import MessageSerializer, ChatRoomSerializer, NotificationStoreSerializer
from userprofile.models import UserProfile, Wallet
from astrologerprofile.models import AstrologerProfile
from rest_framework.response import Response
from .serializer import AssignAstro,AssignAstroSerializer
from rest_framework import status
from .fcm_manager import sendPush
from account.models import FCMTokens

class MessageListCreateAPIView(generics.ListCreateAPIView):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer

class ChatRoomApi(APIView):
    queryset = Chatroom.objects.all()
    serializer_class = ChatRoomSerializer

    def get(self, request):
        if request.user.astrologer:
            chatrooms = Chatroom.objects.filter(user=request.user)
            if len(chatrooms)==0:
                serializer = ChatRoomSerializer(data={'user':request.user})
                
                if serializer.is_valid():
                    serializer.save()
                else:
                    return Response({"errors":serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
            else:
                serializer = ChatRoomSerializer(chatrooms, many=True)

            data = serializer.data
            if type(data)!=list:
                data = [data]
            
            return Response({"chatroom":data}, status=status.HTTP_200_OK)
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

class AssignAstroApi(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        astro_profile = AstrologerProfile.objects.get(user=request.user)
        assign_pending = AssignAstro.objects.filter(astrologer=astro_profile, accepted=False)

        serializer = AssignAstroSerializer(assign_pending, many=True)

        return Response(serializer.data)

    def post(self,request):
        user_profile = UserProfile.objects.get(user=request.user)
        serializer = AssignAstroSerializer(data={"user":user_profile, "astrologer":request.data['astrologer']})
        
        astro_profile = AstrologerProfile.objects.get(pk=request.data['astrologer'])
        wallet = Wallet.objects.get(user_profile=user_profile)
        rate = astro_profile.charges_per_min * 2
        mins = wallet.amount/rate

        token_query = FCMTokens.objects.filter(user=astro_profile.user)
        fcm_tokens = [i.device_token for i in token_query if i.device_token!=""]
        notification_data = {"sent_to":astro_profile.name, "head":"New Chat Request", "message":f"{user_profile.full_name} is waiting in queue for you."}
        notiserializer = NotificationStoreSerializer(data=notification_data)
        if notiserializer.is_valid():
            notiserializer.save()
        try:
            sendPush(astro_profile.name, f"{user_profile.full_name} is waiting in queue for you.", fcm_tokens)
        except Exception as e:
            print("Error while sending push notification",e)

        if mins<5:
            return Response({"error":"Please recharge to continue chat."})

        if not serializer.is_valid():
            return Response(serializer.errors)

        serializer.save()

        return Response(serializer.data)

    def patch(self,request):

        query = AssignAstro.objects.filter(user=request.GET.get('user'),astrologer=request.GET.get('astrologer')).last()
        if query.accepted:
            return Response({"data":"Already accepted."})
        
        query.accepted = True
        query.save()

        token_query = FCMTokens.objects.filter(user=query.astrologer.user)
        fcm_tokens = [i.device_token for i in token_query if i.device_token!=""]
        notification_data = {"sent_to":query.user.full_name, "head":"New Chat Request", "message":f"Your chat request is accepted by {query.astrologer.name}."}
        notiserializer = NotificationStoreSerializer(data=notification_data)
        if notiserializer.is_valid():
            notiserializer.save()
        try:
            sendPush(query.user.full_name, f"Your chat request is accepted by {query.astrologer.name}.", fcm_tokens)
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
            data = NotificationStore.objects.filter(sent_to=request.user).order_by('-created_at')
            serializer = NotificationStoreSerializer(data, many=True)

            return Response(serializer.data)