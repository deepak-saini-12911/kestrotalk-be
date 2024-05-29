from rest_framework import serializers
from .models import Message, Chatroom, AssignAstro, NotificationStore, ChatStarted, CallStarted, TempCallToken
from astrologerprofile.serializer import AstrologerProfileSerializer
from userprofile.serializer import UserProfileSerializer

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = '__all__'

class ChatRoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chatroom
        fields = '__all__'

class CallStartedSerializer(serializers.ModelSerializer):
    user = UserProfileSerializer(read_only=True)
    astrologer = AstrologerProfileSerializer(read_only=True)
    class Meta:
        model = CallStarted
        fields = '__all__'

class TempCallTokenSerializer(serializers.ModelSerializer):
    class Meta:
        model = TempCallToken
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
    user = UserProfileSerializer(read_only=True)
    astrologer = AstrologerProfileSerializer(read_only=True)

    class Meta :
        model = ChatStarted
        fields = '__all__'