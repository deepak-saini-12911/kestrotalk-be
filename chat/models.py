from django.db import models
from account.models import BaseModel,User
from userprofile.models import UserProfile
from astrologerprofile.models import AstrologerProfile
import uuid
from django.utils import timezone   
# Create your models here.

class ChatStarted(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='user_chat')
    astrologer = models.ForeignKey(AstrologerProfile, on_delete=models.CASCADE, related_name='astrologer_chat')
    started_at = models.DateTimeField(blank=True, null=True)
    ended_at = models.DateTimeField(blank=True, null=True)
    astro_charge = models.BigIntegerField(default=0)

class CallStarted(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='user_call')
    astrologer = models.ForeignKey(AstrologerProfile, on_delete=models.CASCADE, related_name='astrologer_call')
    started_at = models.DateTimeField(blank=True, null=True)
    ended_at = models.DateTimeField(blank=True, null=True)
    astro_charge = models.BigIntegerField(default=0)

class MsgImages(BaseModel):
    img = models.ImageField(null=True, blank=True)
    callstart = models.ForeignKey(CallStarted, on_delete=models.CASCADE, blank=True, null=True)

class Message(models.Model):
    sender = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(AstrologerProfile, on_delete=models.CASCADE, related_name='received_messages')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    chatstart = models.ForeignKey(ChatStarted, on_delete=models.CASCADE, related_name="chat_start")
    msg_from = models.CharField(max_length=100, blank=True, null=True)
    image = models.ForeignKey(MsgImages, on_delete=models.CASCADE, blank=True, null=True)

class Chatroom(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chats', blank=True, null=True)
    room_code = models.CharField(max_length=255,unique=True, default=uuid.uuid4)
    is_support = models.BooleanField(default=False, blank=True, null=True)



class UserDetails(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    country = models.CharField(max_length=100, null=True, blank=True)
    dob = models.DateField(null=True, blank=True)
    tob = models.TimeField(null=True, blank=True)
    tz = models.CharField(max_length=50, null=True, blank=True)
    gender = models.CharField(max_length=50, null=True, blank=True)

class AssignAstro(models.Model):
    astrologer = models.ForeignKey(AstrologerProfile, on_delete=models.CASCADE, related_name='astrologer_assigned')
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='user_assigned')
    accepted = models.BooleanField(default=False)
    rejected = models.BooleanField(default=False)
    cancled = models.BooleanField(default=False)
    request_for = models.CharField(max_length=100, null=True, blank=True)
    user_details = models.ForeignKey(UserDetails, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)

class NotificationStore(models.Model):
    sent_to = models.ForeignKey(User,models.CASCADE,null=True,blank=True)
    head = models.CharField(max_length=250,null=True,blank=True)
    message = models.TextField(null=True,blank=True)
    created_at = models.DateTimeField(default=timezone.now,null=True,blank=True)
    updated_at = models.DateTimeField(auto_now_add=True,null=True,blank=True)
    seen = models.BooleanField(default=False,null=True,blank=True)

class CustomerSupport(BaseModel):
    message = models.CharField(max_length=255, blank=True, null=True)
    msg_from = models.CharField(max_length=100, blank=True, null=True)

class AssignAgent(BaseModel):
    chat_room = models.ForeignKey(Chatroom, on_delete=models.CASCADE, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    ended = models.BooleanField(default=False, blank=True, null=True)

class Supportquery(BaseModel):
    name = models.CharField(max_length=255, blank=True, null=True)
    phone_no = models.CharField(max_length=50, blank=True, null=True)
    query = models.CharField(max_length=255, blank=True, null=True)

class LiveSession(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    start = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    end = models.DateTimeField(null=True, blank=True)
    live_room = models.CharField(max_length=255,unique=True, default=uuid.uuid4)

class TempCallToken(models.Model):
    call_token = models.CharField(max_length=255, null=True, blank=True)
    chatroom = models.ForeignKey(Chatroom, on_delete=models.CASCADE, null=True, blank=True)
    livesession = models.ForeignKey(LiveSession, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)