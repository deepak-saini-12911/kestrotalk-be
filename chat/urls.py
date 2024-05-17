from django.urls import path,include
from .views import *

urlpatterns = [
     path('get-chatroom/', ChatRoomApi.as_view(),name="ChatRoomApi"),
    
]
