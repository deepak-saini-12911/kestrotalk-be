from rest_framework import serializers
from .models import *

class DailyPredictionSerializers(serializers.ModelSerializer):
    class Meta:
        model = DailyPrediction
        fields = "__all__"