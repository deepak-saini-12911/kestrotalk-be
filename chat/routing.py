from channels.routing import ProtocolTypeRouter, URLRouter
from django.urls import path, re_path
# from userprofile.consumers import WinningConsumer
from channels.security.websocket import AllowedHostsOriginValidator
from . import consumers
from django.urls import re_path
# from numbergame import views

websocket_urlpatterns = [
    path('ws/chat/<str:room_name>/', consumers.ChatConsumer.as_asgi()),
]