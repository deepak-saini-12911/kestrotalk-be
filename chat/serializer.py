from rest_framework import serializers
from .models import Message, Chatroom, AssignAstro, NotificationStore, ChatStarted

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = '__all__'

class ChatRoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chatroom
        fields = '__all__'

class AssignAstroSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssignAstro
        fields = '__all__'
        
class NotificationStoreSerializer(serializers.ModelSerializer):
    class Meta :
        model = NotificationStore
        fields = '__all__'

class ChatStartedSerializer(serializers.ModelSerializer):
    class Meta :
        model = ChatStarted
        fields = '__all__'