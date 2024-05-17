from django.urls import path,include
from .views import *

urlpatterns = [
     path('messages/', PredefinedMessageAPIview.as_view(),name="PredefinedMessageAPIview"),
     path('messages/<int:pk>/', PredefinedMessageAPIview.as_view(),name="PredefinedMessageAPIview"),

     

    
]
