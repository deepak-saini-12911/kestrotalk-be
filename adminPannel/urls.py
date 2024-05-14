from django.urls import path,include
from .views import *


urlpatterns = [
     path('astrologer-profile/', AstrologerProfileAdminApiview.as_view(),name="AstrologerProfileAdminApiview"),
     path('astrologer-profile/<int:pk>/', AstrologerProfileAdminApiview.as_view(),name="AstrologerProfileAdminApiview"),

     

    
]
