from rest_framework import serializers
from .models import *

# register serializers

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"




    
class FollowAstrologerSerializers(serializers.ModelSerializer):
    class Meta:
        model = FollowAstrologer
        fields = '__all__'
    
class ReviewsSerializers(serializers.ModelSerializer):
    class Meta:
        model = Reviews
        fields = '__all__'
    

class TopAstrologerSerializer(serializers.ModelSerializer):
    class Meta:
        model = TopAstrologer
        fields = "__all__"

class AstrologerProfileSerializers(serializers.ModelSerializer):
    category_names = serializers.SerializerMethodField()
    top_astrologers = TopAstrologerSerializer(many=True, read_only=True)
    celebrity = serializers.BooleanField(source='topastrologer.celebrity')
    top_choice = serializers.BooleanField(source='topastrologer.top_choice')
    rising_star = serializers.BooleanField(source='topastrologer.rising_star')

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

    def create(self, validated_data):
        # Check if a user with the same ID already exists
        user_id = validated_data.get('user').id
        existing_profile = AstrologerProfile.objects.filter(user_id=user_id).first()
        if existing_profile:
            raise serializers.ValidationError("Astrologer profile already exists.")

        # Create a new user profile if it doesn't exist
        return super().create(validated_data)

    def get_category_names(self, instance):
        categories = instance.category_names.all()
        return [category.category_name for category in categories]