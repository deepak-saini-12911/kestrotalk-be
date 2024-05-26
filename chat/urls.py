from django.urls import path,include
from .views import *

urlpatterns = [
     path('get-chatroom/', ChatRoomApi.as_view(),name="ChatRoomApi"),
     path("room-timer/", ChatRoomTimer.as_view(), name="ChatRoomTimer"),
     path("chat-history/",ChatHistoryApi.as_view(), name="ChatHistory"),
     path("chat-history-list/",ChatHistoryListApi.as_view(), name="ChatHistory"),
     path("assgin-astrologer/",AssignAstroApi.as_view(), name="AssignAstroApi"),
     path("cancel-request/",AssignAstroCancelApi.as_view(), name="AssignAstroApi"),
     path('show-notification/',ShowNotificationAPIview.as_view()),
     path('video_call/', video_call, name='videocall'),
     path('pusher/auth/', pusher_auth, name='agora-pusher-auth'),
     path('token/', generate_agora_token, name='agora-token'),
     path('call-user/', call_user, name='agora-call-user'),
]
