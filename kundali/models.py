from django.db import models

# Create your models here.
class ApiTokenTemp(models.Model):
    token = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'api_token_temp'
    
class DailyPrediction(models.Model):
    daily_prediction = models.JSONField(blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
class BirthDetails(models.Model):
    nakshatra = models.JSONField(blank=True, null=True)
    chandra_rasi = models.JSONField(blank=True, null=True)
    soorya_rasi = models.JSONField(blank=True, null=True)
    zodiac = models.JSONField(blank=True, null=True)
    additional_info = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    coordinates = models.CharField(max_length=255, null=True, blank=True)
    