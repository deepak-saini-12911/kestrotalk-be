from rest_framework import serializers
from .models import AstrologerProfile,Reviews,FollowAstrologer,Category

# register serializers

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"

class AstrologerProfileSerializers(serializers.ModelSerializer):
    class Meta:
        model = AstrologerProfile
        fields = '__all__'
    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user'] = self.get_user_name(instance)
        return response

    def get_user_name(self, instance):
        user = instance.user
        if user:
            return f"{user.first_name} {user.last_name}"
        return None
    
class FollowAstrologerSerializers(serializers.ModelSerializer):
    class Meta:
        model = FollowAstrologer
        fields = '__all__'
    
class ReviewsSerializers(serializers.ModelSerializer):
    class Meta:
        model = Reviews
        fields = '__all__'
    