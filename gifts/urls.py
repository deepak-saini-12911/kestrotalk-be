from django.urls import path,include
from .views import *

urlpatterns = [
     path('gi/', GiftsAPIview.as_view(),name="GiftsAPIview"),
     path('gi/<int:pk>/', GiftsAPIview.as_view(),name="GiftsAPIview"),

     

    
]
