from django.db import models
from account.models import BaseModel,User
from userprofile.models import UserProfile
from astrologerprofile.models import AstrologerProfile
# Create your models here.


class Message(models.Model):
    sender = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(AstrologerProfile, on_delete=models.CASCADE, related_name='received_messages')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
