from django.urls import path,include
from .views import UserProfileApiview

urlpatterns = [
     path('user-profile/', UserProfileApiview.as_view(),name="UserProfileApiview"),
     path('user-profile/<int:pk>/', UserProfileApiview.as_view(),name="UserProfileApiview"),
    
]
