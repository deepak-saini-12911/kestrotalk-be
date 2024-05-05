from django.urls import path,include
from .views import DailyPredictionAPI

urlpatterns = [
     path('daily-prediction/', DailyPredictionAPI.as_view(),name="DailyPredictionAPI"),
    
]
