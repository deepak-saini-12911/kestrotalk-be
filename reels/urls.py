from django.urls import path,include
from .views import *

urlpatterns = [
     path('reel/', ReelsAPIview.as_view(),name="ReelsAPIview"),
     path('reel/<int:pk>/', ReelsAPIview.as_view(),name="ReelsAPIview"),

     

    
]
