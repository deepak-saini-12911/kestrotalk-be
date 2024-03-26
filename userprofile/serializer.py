from rest_framework import serializers
from .models import UserProfile

# register serializers
class UserProfileSerializers(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = "__all__"
    # def create(self, validated_data):
    #     user = validated_data.get('user')
        
    #     # Check if a profile already exists for the user
    #     existing_profile = UserProfile.objects.filter(user=user).first()
    #     if existing_profile:
    #         # If a profile already exists, return the existing profile
    #         return existing_profile
    #     else:
    #         # If no profile exists, create a new one
    #         return super().create(validated_data)
        
    def get_user(self, instance):
        return instance.user.phone_no if instance.user else None

    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user'] = self.get_user(instance)
        return response
