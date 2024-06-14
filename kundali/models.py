from django.db import models
from account.models import User
from chat.models import UserDetails
# Create your models here.
class ApiTokenTemp(models.Model):
    token = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'api_token_temp'
    
class DailyPrediction(models.Model):
    daily_prediction = models.JSONField(blank=True,null=True)
    sign = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateField(auto_now_add=True)
    
class Match(models.Model):
    match_details = models.JSONField(blank=True, null=True)
    match_type = models.CharField(max_length=100, blank=True, null=True)

class BirthDetails(models.Model):
    nakshatra = models.JSONField(blank=True, null=True)
    chandra_rasi = models.JSONField(blank=True, null=True)
    soorya_rasi = models.JSONField(blank=True, null=True)
    zodiac = models.JSONField(blank=True, null=True)
    additional_info = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    coordinates = models.CharField(max_length=255, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

class ExtHoroscope(models.Model):
    response = models.JSONField(blank=True, null=True)
    created_at = models.DateField(auto_now=True)

class PlanetDetails(models.Model):
    response = models.JSONField(blank=True, null=True)
    created_at = models.DateField(auto_now=True)

class NakshatraVastu(models.Model):
    response = models.JSONField(blank=True, null=True)
    created_at = models.DateField(auto_now=True)

class Numerology(models.Model):
    response = models.JSONField(blank=True, null=True)
    created_at = models.DateField(auto_now=True)

class Panchang(models.Model):
    response = models.JSONField(blank=True, null=True)
    created_at = models.DateField(auto_now=True)

class PanchangMonthly(models.Model):
    response = models.JSONField(blank=True, null=True)
    created_at = models.DateField(auto_now=True)

class MangalDosh(models.Model):
    response = models.JSONField(blank=True, null=True)
    created_at = models.DateField(auto_now=True)

class KaalsarpDosh(models.Model):
    response = models.JSONField(blank=True, null=True)
    created_at = models.DateField(auto_now=True)

class ManglikDosh(models.Model):
    response = models.JSONField(blank=True, null=True)
    created_at = models.DateField(auto_now=True)

class PitraDosh(models.Model):
    response = models.JSONField(blank=True, null=True)
    created_at = models.DateField(auto_now=True)

class Papasamya(models.Model):
    response = models.JSONField(blank=True, null=True)
    created_at = models.DateField(auto_now=True)

class KundaliUser(models.Model):
    user_details = models.ForeignKey(UserDetails, on_delete=models.CASCADE, null=True, blank=True)
    match = models.JSONField(blank=True, null=True)
    pitradosh = models.JSONField(blank=True, null=True)
    manglikdosh = models.JSONField(blank=True, null=True)
    panchang = models.JSONField(blank=True, null=True)
    planetdetails = models.JSONField(blank=True, null=True)
    nakshatravastu = models.JSONField(blank=True, null=True)
    nakshatra = models.JSONField(blank=True, null=True)
    chandra_rasi = models.JSONField(blank=True, null=True)
    soorya_rasi = models.JSONField(blank=True, null=True)
    zodiac = models.JSONField(blank=True, null=True)
    additional_info = models.JSONField(blank=True, null=True)
    papasamya = models.JSONField(blank=True, null=True)
    mangdaldosh = models.JSONField(blank=True, null=True)
    horoscope_pdf = models.JSONField(blank=True, null=True)
    charts = models.JSONField(blank=True, null=True)