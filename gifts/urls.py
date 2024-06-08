from django.urls import path,include
from .views import *

urlpatterns = [
     path('gifts/', GiftsAPIview.as_view(),name="GiftsAPIview"),
     path('gifts/<int:pk>/', GiftsAPIview.as_view(),name="GiftsAPIview"),
     path('gift-send/', SendGiftAPI.as_view(),name="SendGiftAPI"),

]
