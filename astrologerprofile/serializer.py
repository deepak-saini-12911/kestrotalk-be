from rest_framework import serializers
from .models import AstrologerProfile,Reviews,FollowAstrologer

# register serializers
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
    