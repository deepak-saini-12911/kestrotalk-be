from rest_framework import serializers
from .models import Message, Chatroom, AssignAstro, NotificationStore, ChatStarted, CallStarted, TempCallToken, UserDetails, MsgImages, AssignAgent, CustomerSupport, Supportquery, LiveSession
from astrologerprofile.serializer import AstrologerProfileSerializers
from userprofile.serializer import UserProfileSerializers

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = '__all__'

class ChatRoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chatroom
        fields = '__all__'

class CallStartedPOSTSerializer(serializers.ModelSerializer):
    class Meta:
        model = CallStarted
        fields = '__all__'

class CallStartedSerializer(serializers.ModelSerializer):
    user = UserProfileSerializers(read_only=True)
    astrologer = AstrologerProfileSerializers(read_only=True)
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
    user = UserProfileSerializers(read_only=True)
    astrologer = AstrologerProfileSerializers(read_only=True)

    class Meta :
        model = ChatStarted
        fields = '__all__'

class UserDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserDetails
        fields = '__all__'

class MsgImagesSerializer(serializers.ModelSerializer):
    class Meta:
        model = MsgImages
        fields = '__all__'

class AssignAgentSerialzier(serializers.ModelSerializer):
    class Meta:
        model = AssignAgent
        fields = '__all__'

class CustomerSupportSerialzier(serializers.ModelSerializer):
    class Meta:
        model = CustomerSupport
        fields = '__all__'
        
class SupportquerySerializer(serializers.ModelSerializer):
    class Meta:
        model = Supportquery
        fields = '__all__'

class LiveSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = LiveSession
        fields = '__all__'