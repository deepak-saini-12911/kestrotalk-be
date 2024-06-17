from .serializer import UserSerializers,PasswordResetSerializer,OTPVerificationSerializers, FCMSerializer,UserLoginWithPasswordSerializer
from rest_framework.response import Response
from .models import User, FCMTokens # import models
from rest_framework.permissions import AllowAny,IsAuthenticated
from rest_framework import status
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User,OneTimePassword
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.generics import RetrieveUpdateAPIView
from django.contrib.auth.forms import PasswordResetForm
from django.utils.crypto import get_random_string
from datetime import datetime, timedelta
from astrologerprofile.models import AstrologerProfile
from astrologerprofile.serializer import AstrologerProfileSerializers
from userprofile.serializer import UserProfileSerializers
from twilio.rest import Client
from django.conf import settings
from userprofile.models import UserProfile
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
    
class Register(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = UserSerializers

    def generate_otp(self):
        return get_random_string(6, '0123456789')
    def send_otp_sms(self, phone_no, otp):
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        message = client.messages.create(
            body=f"This is your Jyotiish OTP: {otp}",
            from_=settings.TWILIO_PHONE_NUMBER,
            to=phone_no
        )
        return message

    def post(self, request):
        user_data = request.data
        phone_no = user_data.get('phone_no')

        # Check if user with provided phone number already exists
        try:
            user = User.objects.get(phone_no=phone_no)
            already_exists = True
        except User.DoesNotExist:
            # If user does not exist, create a new user
            serializer = self.serializer_class(data=user_data)
            serializer.is_valid(raise_exception=True)
            user = serializer.save()
            already_exists = False

        # Generate and save OTP
        otp = self.generate_otp()
        OneTimePassword.objects.create(user=user, otp=otp)
        self.send_otp_sms(phone_no, otp)

        # Determine user type (existing or new)
      #  user_type = 'existing' if already_exists else 'new'

        # Return response with phone number, message, already_exits flag, and user type
        response_data = {
            'phone_no': phone_no,
            'message': 'OTP sent successfully and User is registered',
            'otp':otp,
            'already_exists': already_exists,
           # 'user_type': user_type
        }
        return Response(response_data, status=status.HTTP_201_CREATED)

# otp verfication
    
class OTPVerificationView(APIView):
    permission_classes = [AllowAny]

    def get_or_create_profile(self, user):
        user_profile, created = UserProfile.objects.get_or_create(user=user)
        # if created:
        #     # Optional: Initialize any default values if needed
        #     user_profile.full_name = "Default Name"
        #     user_profile.save()
        return user_profile

    def post(self, request):
        serializer = OTPVerificationSerializers(data=request.data)
        serializer.is_valid(raise_exception=True)
        phone_no = serializer.validated_data.get('phone_no')
        otp = serializer.validated_data.get('otp')

        # Retrieve the user and OTP instance
        user = User.objects.filter(phone_no=phone_no).first()
        otp_instance = OneTimePassword.objects.filter(user=user).order_by('-created_at').first()

        if not user or not otp_instance:
            return Response({'detail': 'Invalid phone number'}, status=status.HTTP_400_BAD_REQUEST)
        
        # If the OTP is the static OTP "0000", allow login
        astrologer_profile = None
        user_profile = None
        if otp == "000000":
            refresh = RefreshToken.for_user(user)
            user_type = "user"
            phone_number = user.phone_no  # Get the phone number of the user
            
            if user.admin:
                user_type = "admin"
            elif user.astrologer:
                user_type = "astrologer"
                astrologer_profile = user.astrologerprofile_set.first()
            elif user.user:
                user_type = "user"
                user_profile = self.get_or_create_profile(user)
                print(user_profile)
                print(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user_type': user_type,
                'phone_number': phone_number,
                'astrologer_profile': AstrologerProfileSerializers(astrologer_profile).data if astrologer_profile else None,
                'user_profile': UserProfileSerializers(user_profile).data if user_profile else None
            }, status=status.HTTP_200_OK)

        # Check if the OTP is expired
        if otp_instance.is_expired:
            return Response({'detail': 'OTP has expired'}, status=status.HTTP_400_BAD_REQUEST)

        # Verify the OTP
        if otp == otp_instance.otp:
            # Mark OTP as expired
            otp_instance.expired = False
            otp_instance.save()

            # Generate tokens
            refresh = RefreshToken.for_user(user)
            user_type = "user"
            phone_number = user.phone_no  # Get the phone number of the user
            if user.admin:
                user_type = "admin"
            elif user.astrologer:
                user_type = "astrologer"
                astrologer_profile = user.astrologerprofile_set.first()
            elif user.user:
                user_type = "user"
                user_profile = self.get_or_create_profile(user)
           
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user_type': user_type,
                'phone_number': phone_number,
                'astrologer_profile': AstrologerProfileSerializers(astrologer_profile).data if astrologer_profile else None,
                'user_profile': UserProfileSerializers(user_profile).data if user_profile else None
            }, status=status.HTTP_200_OK)

        return Response({'detail': 'Invalid OTP'}, status=status.HTTP_400_BAD_REQUEST)
    

# resend OTP verification code
class ResendOTPAPIview(APIView):
    permission_classes = [AllowAny]

    def generate_otp(self):
        return get_random_string(6, '0123456789')

    def send_otp_sms(self, phone_no, otp):
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        message = client.messages.create(
            body=f"This is your Barncops OTP: {otp}",
            from_=settings.TWILIO_PHONE_NUMBER,
            to=phone_no
        )
        return message

    def post(self, request):
        phone_no = request.data.get('phone_no')
        
        # Check if the phone number exists in the database
        user = User.objects.filter(phone_no=phone_no).first()
        if not user:
            return Response({'detail': 'User with this phone number does not exist'}, status=status.HTTP_400_BAD_REQUEST)

        # Generate a new OTP
        new_otp = self.generate_otp()
        OneTimePassword.objects.create(user=user, otp=new_otp)
        self.send_otp_sms(phone_no, new_otp)

        # Send the OTP to the user's phone number (implement this part)

        return Response({'detail': 'New OTP sent successfully'}, status=status.HTTP_200_OK)

class LoginPassword(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = UserLoginWithPasswordSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
        
        

    
    

class userData(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        serializer = UserSerializers(self.request.user)
        return Response(serializer.data)

# update the user details
class update_profile(RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializers
    def update(self, request, *args, **kwargs):
        serializer = self.serializer_class(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
    


class PasswordResetAPIView(generics.GenericAPIView):
    serializer_class = PasswordResetSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        form = PasswordResetForm(serializer.validated_data)
        if form.is_valid():
            form.save(request=request)
            return Response({'detail': 'Password reset email has been sent.'}, status=status.HTTP_200_OK)
        else:
            return Response({'detail': 'Failed to send password reset email.'}, status=status.HTTP_400_BAD_REQUEST)

class FCMTokenView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk):
        try:
            return FCMTokens.objects.filter(user__pk=pk)
        except FCMTokens.DoesNotExist:
            raise status.HTTP_404_NOT_FOUND
        
    def get(self, request,pk=None,format=None):
        user_id = request.user.pk
        queryset = self.get_object(user_id)
        serializer = FCMSerializer(queryset,many=True)

        return Response(serializer.data)
    
    def post(self, request):
        data = request.data.copy()
        data['user'] = request.user.pk

        serializer = FCMSerializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors)
        
        serializer.save()

        response = Response()

        response.data = {
            'message': 'Device token saved Successfully',
            'data': serializer.data
        }

        return response


class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            # Blacklist the refresh token
            refresh_token = request.data.get('refresh_token')
            if refresh_token is not None:
                token = RefreshToken(refresh_token)
                token.blacklist()

            # Delete the FCM token
            FCMTokens.objects.filter(user=request.user).delete()

            return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class DeleteAccountAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        user = request.user

        try:
            # Blacklist all refresh tokens for the user
            tokens = OutstandingToken.objects.filter(user=user)
            for token in tokens:
                BlacklistedToken.objects.get_or_create(token=token)
            
            # Delete the FCM tokens
            FCMTokens.objects.filter(user=user).delete()
            
            # Delete the user account
            user.delete()

            return Response({"detail": "Account deleted successfully."}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)