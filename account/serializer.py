from . import models
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from django.contrib import auth
from rest_framework_simplejwt.tokens import RefreshToken

# register serializers
class UserSerializers(serializers.ModelSerializer):
    class Meta:
        model = models.User
        fields = ['id', 'first_name','last_name','phone_no','subscription_based_user','user','admin','astrologer','gender']
        

class OTPVerificationSerializers(serializers.Serializer):
    phone_no = serializers.CharField(max_length=15)
    otp = serializers.CharField(max_length=6)
    


class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()

class FCMSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.FCMTokens
        fields = '__all__'



