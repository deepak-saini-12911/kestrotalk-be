from django.urls import path,include
from .views import *

urlpatterns = [
     path('get-chatroom/', ChatRoomApi.as_view(),name="ChatRoomApi"),
     path("room-timer/", ChatRoomTimer.as_view(), name="ChatRoomTimer"),
     path("chat-history/",ChatHistoryApi.as_view(), name="ChatHistory"),
     path("chat-history-list/",ChatHistoryListApi.as_view(), name="ChatHistory"),
     path("call-history-list/",CallHistoryListApi.as_view(), name="ChatHistory"),
     path("assgin-astrologer/",AssignAstroApi.as_view(), name="AssignAstroApi"),
     path("cancel-request/",AssignAstroCancelApi.as_view(), name="AssignAstroApi"),
     path("call-start-end/",CallStartAPI.as_view(), name="AssignAstroApi"),
     path("deduct-call-charge/",DeductBalance.as_view(), name="AssignAstroApi"),
     path('show-notification/',ShowNotificationAPIview.as_view()),
     path('video_call/', video_call, name='videocall'),
     path('pusher/auth/', PusherAuth.as_view(), name='agora-pusher-auth'),
     path('token/', GenerateAgoraToken.as_view(), name='agora-token'),
     path('call-user/', CallUserAPI.as_view(), name='agora-call-user'),
     path('user-details/', UserDetailsApi.as_view(), name='userdeails'),
     path('astro-earings/', AstrologerHistoryList.as_view(), name='AstrologerHistoryList'),
     path('msg-attachment/', UploadImages.as_view(), name='UploadImages'),
     path('get-chatroom-support/', ChatRoomSupportApi.as_view(),name="ChatRoomApi"),
     path('assign-agent/',AssignAgentView.as_view(), name="AssignAgentView"),
     path('supportquery/',SupportqueryApi.as_view(), name='SupportqueryApi'),
     path('live-session/',LiveSessionApi.as_view(), name="LiveSessionApi"),
]
