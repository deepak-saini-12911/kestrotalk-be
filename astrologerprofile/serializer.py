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
    
class FollowAstrologerSerializers(serializers.ModelSerializer):
    class Meta:
        model = FollowAstrologer
        fields = '__all__'
    
class ReviewsSerializers(serializers.ModelSerializer):
    class Meta:
        model = Reviews
        fields = '__all__'
    