from django.urls import path,include
from .views import *

urlpatterns = [
     path('user-profile/', UserProfileApiview.as_view(),name="UserProfileApiview"),
     path('user-profile/<int:pk>/', UserProfileApiview.as_view(),name="UserProfileApiview"),


     path('user-wallet/', WalletApiview.as_view(),name="WalletApiview"),
     path('user-wallet/<int:pk>/', WalletApiview.as_view(),name="WalletApiview"),

     path('astro-wallet/', WalletAstroApiview.as_view(),name="WalletApiview"),
     path('astro-wallet/<int:pk>/', WalletAstroApiview.as_view(),name="WalletApiview"),
    
]
