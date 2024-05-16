from django.urls import path,include
from .views import *

urlpatterns = [
     path('bank/', BankDeatilsAPIview.as_view(),name="BankDeatilsAPIview"),
     path('bank/<int:pk>/', BankDeatilsAPIview.as_view(),name="BankDeatilsAPIview"),

     

    
]
