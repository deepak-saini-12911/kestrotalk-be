from rest_framework import serializers
from .models import *

class DailyPredictionSerializers(serializers.ModelSerializer):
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