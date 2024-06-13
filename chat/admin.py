from django.contrib import admin
from .models import Message, Chatroom, ChatStarted, AssignAstro, TempCallToken, UserDetails, CallStarted, CustomerSupport, AssignAgent, LiveSession, NotificationStore
# Register your models here.

admin.site.register(Message)
admin.site.register(Chatroom)
admin.site.register(ChatStarted)
admin.site.register(AssignAstro)
admin.site.register(TempCallToken)
admin.site.register(UserDetails)
admin.site.register(CallStarted)
admin.site.register(CustomerSupport)
admin.site.register(AssignAgent)
admin.site.register(LiveSession)
admin.site.register(NotificationStore)