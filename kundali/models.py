from django.db import models
from .authentication.models import BaseModel

# Create your models here.
class ApiTokenTemp(models.Model):
    token = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'api_token_temp'
    
class DailyPrediction(BaseModel):
    daily_prediction = models.JSONField(blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    