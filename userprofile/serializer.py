from rest_framework import serializers
from .models import UserProfile,Wallet

# register serializers
class UserProfileSerializers(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = "__all__"
        
    def get_user(self, instance):
        return instance.user.phone_no if instance.user else None
    
    def get_user_gender(self, instance):
        return instance.user.gender if instance.user else None

    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user'] = self.get_user(instance)
        response['user_gender'] = self.get_user_gender(instance)
        return response
    def create(self, validated_data):
        # Check if a user with the same ID already exists
        user_id = validated_data.get('user').id
        existing_profile = UserProfile.objects.filter(user_id=user_id).first()
        if existing_profile:
            raise serializers.ValidationError("User profile already exists.")

        # Create a new user profile if it doesn't exist
        return super().create(validated_data)



class WalletSerializers(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = "__all__"
    # def create(self, validated_data):
    #     amount = validated_data.get('amount')
    #     gst_amount = validated_data.get('gst')

    #     # Deduct the GST amount from the total amount
    #     actual_amount = amount - gst_amount

    #     # Update the validated data with the actual amount
    #     validated_data['amount'] = actual_amount

    #     return super().create(validated_data)