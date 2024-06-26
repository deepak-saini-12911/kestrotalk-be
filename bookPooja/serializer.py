from rest_framework import serializers
from .models import BookPooja,JoinPooja,Remedy

# register serializers
class BookPoojaSerializers(serializers.ModelSerializer):
    class Meta:
        model = BookPooja
        fields = "__all__"
    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user'] = self.get_user_name(instance)
        return response
    def get_user_name(self, instance):
        return instance.user.first_name if instance.user else None
    

class JoinPoojaSerializers(serializers.ModelSerializer):
    class Meta:
        model = JoinPooja
        fields = "__all__"
    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user_name'] = self.get_user_name(instance)
        return response
    def get_user_name(self, instance):
        return instance.user_name.first_name if instance.user_name else None

class RemedySerializers(serializers.ModelSerializer):
    class Meta:
        model = Remedy
        fields = "__all__"
    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user'] = self.get_user_name(instance)
        return response
    def get_user_name(self, instance):
        return instance.user.first_name if instance.user else None