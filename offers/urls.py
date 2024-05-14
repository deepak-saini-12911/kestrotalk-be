from django.urls import path,include
from .views import *

urlpatterns = [
     path('offer/', OffersAPIview.as_view(),name="OffersAPIview"),
     path('offer/<int:pk>/', OffersAPIview.as_view(),name="OffersAPIview"),

     

    
]
