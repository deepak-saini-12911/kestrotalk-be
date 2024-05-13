from django.shortcuts import render

# Create your views here.
from rest_framework import generics
from .models import Message
from .serializer import MessageSerializer

class MessageListCreateAPIView(generics.ListCreateAPIView):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer