from rest_framework import serializers
from .models import Gifts, SendGift

# register serializers
class GiftsSerializers(serializers.ModelSerializer):
    class Meta:
        model = Gifts
        fields = "__all__"
    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user'] = self.get_user_name(instance)
        return response
    def get_user_name(self, instance):
        return instance.user.first_name if instance.user else None

class SendGiftSerializer(serializers.ModelSerializer):
    class Meta:
        model = SendGift
        fields = '__all__'
        