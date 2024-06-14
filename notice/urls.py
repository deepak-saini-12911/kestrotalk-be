from django.urls import path,include
from .views import *

urlpatterns = [
     path('notice/', NoticeAPIview.as_view(),name="NoticeAPIview"),
     path('notice/<int:pk>/', NoticeAPIview.as_view(),name="NoticeAPIview"),

     path('notice-for-admin/', NoticeForAdminAPIview.as_view(),name="NoticeForAdminAPIview"),



    
]
