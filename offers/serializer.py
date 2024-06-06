from rest_framework import serializers
from .models import *

# register serializers
class OfferSerializers(serializers.ModelSerializer):
    class Meta:
        model = Offers
        fields = "__all__"
    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user'] = self.get_user_name(instance)
        return response
    def get_user_name(self, instance):
        return instance.user.user.first_name if instance.user else None  # Access the User model through AstrologerProfile