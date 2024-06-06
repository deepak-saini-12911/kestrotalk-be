from django.db import models
from django.contrib.auth.models import AbstractUser,PermissionsMixin
from django.utils.translation import gettext_lazy as _
from account.managers import CustomUserManager
from rest_framework_simplejwt.tokens import RefreshToken
# Create your models here.
from django.contrib.auth.models import User
from django.utils import timezone

AUTH_PROVIDERS = {'google': 'google','phone_no':'phone_no'}
class User(AbstractUser):
    username = None
    phone_no = models.CharField(blank=True,unique=True,max_length=15)
    subscription_based_user = models.BooleanField(default=False)
    user = models.BooleanField(default=False)
    admin = models.BooleanField(default=False)
    gender = models.CharField(max_length=100,null=True,blank=True)
    astrologer = models.BooleanField(default=False)
    agent = models.BooleanField(default=False)
    auth_provider = models.CharField(max_length=255, blank=False, null=False, default=AUTH_PROVIDERS.get('phone_no'))
    USERNAME_FIELD = 'phone_no'
    objects = CustomUserManager() 
    REQUIRED_FIELDS = []
    def __str__(self):
        return str(self.phone_no)
    def tokens(self):
        refresh = RefreshToken.for_user(self)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token)
        }


class BaseModel(models.Model):
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

class OneTimePassword(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    otp = models.CharField(max_length=6, blank=True, null=True)
    expired = models.BooleanField(default=False)

    @property
    def is_expired(self):
        return self.expired or (timezone.now() > self.created_at + timezone.timedelta(minutes=2))


class FCMTokens(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_token')
    device_token = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now, blank=True, null=True)