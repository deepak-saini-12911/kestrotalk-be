from django.urls import path,include
from .views import DailyPredictionAPI, BirthDetailsApi

urlpatterns = [
     path('daily-prediction/', DailyPredictionAPI.as_view(),name="DailyPredictionAPI"),
     path('birth-details/', BirthDetailsApi.as_view(),name="BirthDetailsApi"),
    
]
