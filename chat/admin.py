from django.contrib import admin
from .models import Message, Chatroom, ChatStarted, AssignAstro
# Register your models here.

admin.site.register(Message)
admin.site.register(Chatroom)
admin.site.register(ChatStarted)
admin.site.register(AssignAstro)
