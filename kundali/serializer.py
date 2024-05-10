from rest_framework import serializers
from .models import *
class DateField(serializers.ReadOnlyField):
    """
    A custom read-only field to convert datetime to date.
    """
    def to_representation(self, value):
        return value.date() if value else None

class DailyPredictionSerializers(serializers.ModelSerializer):
    created_at = DateField()
    class Meta:
        model = DailyPrediction
        fields = "__all__"


class ApiTokenTempSerializers(serializers.ModelSerializer):
    class Meta:
        model = ApiTokenTemp
        fields = "__all__"

class BirthDetailsSerializers(serializers.ModelSerializer):
    class Meta:
        model = BirthDetails
        fields = "__all__"