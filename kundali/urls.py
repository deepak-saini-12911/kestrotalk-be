from django.urls import path,include
from .views import *

urlpatterns = [
     path('daily-prediction/', DailyPredictionAPI.as_view(),name="DailyPredictionAPI"),
     path('match/', NorthMatchApi.as_view(),name="NorthMatchApi"),
     path('ext-horoscope/', ExtHoroscopeApi.as_view(),name="ExtHoroscopeApi"),
     path('birth-details/', BirthDetailsApi.as_view(),name="BirthDetailsApi"),
     path('planet-details/', PlanetDetailsApi.as_view(),name="PlanetDetailsApi"),
     path('nakshatra-details/', NakshatraVastuApi.as_view(),name="NakshatraVastuApi"),
     path('numerology/', NumerologyApi.as_view(),name="NumerologyApi"),
     path('panchang/', PanchangApi.as_view(),name="PanchangApi"),
     path('panchang-monthly/', PanchangMonthlyApi.as_view(),name="PanchangMonthlyApi"),
    
]
