from rest_framework import serializers
from .models import *
from chat.serializer import UserDetailsSerializer

class DateField(serializers.ReadOnlyField):
    """
    A custom read-only field to convert datetime to date.
    """
    def to_representation(self, value):
        return value.date() if value else None

class DailyPredictionSerializers(serializers.ModelSerializer):
    # created_at = DateField()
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

class MatchSerializers(serializers.ModelSerializer):
    class Meta:
        model = Match
        fields = "__all__"

class ExtHoroscopeSerializers(serializers.ModelSerializer):
    class Meta:
        model = ExtHoroscope
        fields = "__all__"

class PlanetDetailsSerializers(serializers.ModelSerializer):

    class Meta:
        model = PlanetDetails
        fields = "__all__"
    
class NakshatraVastuSerializers(serializers.ModelSerializer):
    class Meta:
        model = NakshatraVastu
        fields = "__all__"

class NumerologySerialziers(serializers.ModelSerializer):
    class Meta:
        model = Numerology
        fields = "__all__"

class PanchangSerialziers(serializers.ModelSerializer):
    class Meta:
        model = Panchang
        fields = "__all__"

class PanchangMonthlySerialziers(serializers.ModelSerializer):
    class Meta:
        model = PanchangMonthly
        fields = "__all__"

class MangalDoshSerialziers(serializers.ModelSerializer):
    class Meta:
        model = MangalDosh
        fields = "__all__"

class KaalsarpDoshSerialziers(serializers.ModelSerializer):
    class Meta:
        model = KaalsarpDosh
        fields = "__all__"

class ManglikDoshSerialziers(serializers.ModelSerializer):
    class Meta:
        model = ManglikDosh
        fields = "__all__"        

class PitraDoshSerialziers(serializers.ModelSerializer):
    class Meta:
        model = PitraDosh
        fields = "__all__"

class PapasamyaSerialziers(serializers.ModelSerializer):
    class Meta:
        model = Papasamya
        fields = "__all__"    
    
class KundaliUserSerialziers(serializers.ModelSerializer):
    user_details = UserDetailsSerializer(read_only=True)

    class Meta:
        model = KundaliUser
        fields = "__all__"
