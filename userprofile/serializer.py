from rest_framework import serializers
from .models import UserProfile

# register serializers
class UserProfileSerializers(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['user','profile_picture','full_name','date_of_birth','time_of_birth','place_of_birth','current_address','pincode','city_state_address',
                  'created_at','updated_at']
    def create(self, validated_data):
        user = validated_data.get('user')
        
        # Check if a profile already exists for the user
        existing_profile = UserProfile.objects.filter(user=user).first()
        if existing_profile:
            # If a profile already exists, return the existing profile
            return existing_profile
        else:
            # If no profile exists, create a new one
            return super().create(validated_data)
