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




class UserLoginWithPasswordSerializer(serializers.ModelSerializer):
    phone_no = serializers.CharField(max_length=12, min_length=3)
    password = serializers.CharField(max_length=68, min_length=6, write_only=True)
    tokens = serializers.SerializerMethodField()

    def get_tokens(self, obj):
        user = models.User.objects.get(phone_no=obj['phone_no'])

        return {
            'refresh': user.tokens()['refresh'],
            'access': user.tokens()['access']
        }

    class Meta:
        model = models.User
        fields = ['phone_no', 'password', 'tokens', 'admin']

    def validate(self, attrs):
        phone_no = attrs.get('phone_no', '')
        password = attrs.get('password', '')
        filtered_user_by_phone_no = models.User.objects.filter(phone_no=phone_no)
        user = auth.authenticate(phone_no=phone_no, password=password)

        if filtered_user_by_phone_no.exists() and filtered_user_by_phone_no[0].auth_provider != 'phone_no':
            raise AuthenticationFailed(
                detail='Please continue your login using ' + filtered_user_by_phone_no[0].auth_provider)
        if not user:
            raise AuthenticationFailed('Invalid credentials, try again')
        if not user.is_active:
            raise AuthenticationFailed('Account disabled, contact admin')
        
        #Check if the user is verified (uncomment this if you have this field)
        
        if user.auth_provider != 'phone_no':
            raise AuthenticationFailed(f'Please continue your login using {user.auth_provider}')
        
        # frt_team_id = None  # Initialize frt_team_id
        # if user.FTR or user.RNOC:
        #     # Retrieve the first FRTTeam associated with the user
        #     frt_team = user.frtteam_set.first()
        #     if frt_team:
        #         frt_team_id = frt_team.id
        return {
            'phone_no': user.phone_no,
            'tokens': user.tokens,
            #'payment_status': Payment.objects.filter(user=user).last().status if user else None,
         
        }

        return super().validate(attrs)
       
        # if user.admin:
        #     if user.check_password(password):
        #         user_type = 'user'
        #         return {
        #             'phone_no': user.phone_no,
        #             'user_type': user_type,
        #             'tokens': user.tokens(),
        #             'userLogin': user.userLogin,
        #             'id': user.id,
        #             'first_name': user.first_name
        #         }
        # elif user.FTR:
        #     user_type = 'FTR'
        #     return {
        #         'phone_no': user.phone_no,  # Use 'phone_no' instead of 'phone_no'
        #         'user_type': user_type,
        #         'tokens': user.tokens(),
        #         "id": user.id,
        #         'FTR': user.FTR,
        #         'first_name': user.first_name,
        #         # 'frt_team_id': frt_team_id
        #     }
        # elif user.RNOC:
        #     user_type = 'FTR'
        #     return {
        #         'phone_no': user.phone_no,  # Use 'phone_no' instead of 'phone_no'
        #         'user_type': user_type,
        #         'tokens': user.tokens(),
        #         "id": user.id,
        #         'RNOC': user.RNOC,
        #         'first_name': user.first_name,
        #         #  'frt_team_id': frt_team_id
        #     }
        # else:
        #     raise AuthenticationFailed('Invalid authentication type')