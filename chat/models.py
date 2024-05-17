from django.db import models
from account.models import BaseModel,User
from userprofile.models import UserProfile
from astrologerprofile.models import AstrologerProfile
import uuid
# Create your models here.


class Message(models.Model):
    sender = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(AstrologerProfile, on_delete=models.CASCADE, related_name='received_messages')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

class Chatroom(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='chats')
    room_code = models.CharField(max_length=255,unique=True, default=uuid.uuid4)