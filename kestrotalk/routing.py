from channels.routing import ProtocolTypeRouter, URLRouter
from django.urls import path, re_path
# from userprofile.consumers import WinningConsumer
from channels.security.websocket import AllowedHostsOriginValidator
from chat import consumers
from django.urls import re_path
# from numbergame import views

websocket_urlpatterns = [
    # re_path(r'ws/bet/', BetConsumer.as_asgi()),
    # re_path(r'ws/timmer/', WinningConsumer.as_asgi()),
    #path(r"ws/enq/",views.BetConsumer.as_view()),
    re_path(r'ws/chat/$', consumers.ChatConsumer.as_asgi()),

]