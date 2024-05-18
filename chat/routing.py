from channels.routing import ProtocolTypeRouter, URLRouter
from django.urls import path, re_path
# from userprofile.consumers import WinningConsumer
from channels.security.websocket import AllowedHostsOriginValidator
from . import consumers
from django.urls import re_path
# from numbergame import views

from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/chat/(?P<room_name>\w+)/$', consumers.ChatConsumer.as_asgi()),
]