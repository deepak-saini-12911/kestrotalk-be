from django.shortcuts import render
from rest_framework.views import APIView

# Create your views here.
from rest_framework import generics
from .models import Message, Chatroom
from .serializer import MessageSerializer, ChatRoomSerializer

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

        