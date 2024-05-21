from django.db import models
from account.models import BaseModel,User
from userprofile.models import UserProfile
from astrologerprofile.models import AstrologerProfile
import uuid
# Create your models here.

class ChatStarted(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='user_chat')
    astrologer = models.ForeignKey(AstrologerProfile, on_delete=models.CASCADE, related_name='astrologer_chat')
    started_at = models.DateTimeField(blank=True, null=True)
    ended_at = models.DateTimeField(blank=True, null=True)

class Message(models.Model):
    sender = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(AstrologerProfile, on_delete=models.CASCADE, related_name='received_messages')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    chatstart = models.ForeignKey(ChatStarted, on_delete=models.CASCADE, related_name="chat_start")
    msg_from = models.CharField(max_length=100, blank=True, null=True)
    
class Chatroom(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='chats')
    room_code = models.CharField(max_length=255,unique=True, default=uuid.uuid4)

class AssignAstro(models.Model):
    astrologer = models.ForeignKey(AstrologerProfile, on_delete=models.CASCADE, related_name='astrologer_assigned')
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='user_assigned')
    accepted = models.BooleanField(default=False)
