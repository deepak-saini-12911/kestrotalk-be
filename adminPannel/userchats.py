from django.shortcuts import render
from bookPooja.models import *
from bookPooja.serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.http.response import Http404
from rest_framework.response import Response
from astrologerprofile.models import AstrologerProfile
from astrologerprofile.serializer import AstrologerProfileSerializers
from rest_framework import status
from collections import defaultdict
from chat.models import Message
from chat.serializer import MessageSerializer
from userprofile.models import UserProfile




class MessagesByUserApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        astrologer_id = request.query_params.get('astrologer_id')
        
        if not astrologer_id:
            return Response({'detail': 'Astrologer ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            astrologer = AstrologerProfile.objects.get(pk=astrologer_id)
        except AstrologerProfile.DoesNotExist:
            raise Http404

        # Filter messages by astrologer
        messages = Message.objects.filter(recipient=astrologer).order_by('timestamp')

        # Group messages by sender
        grouped_messages = defaultdict(list)
        for message in messages:
            grouped_messages[message.sender.id].append(MessageSerializer(message).data)

        response_data = {
            'message': 'Messages retrieved successfully',
            'data': grouped_messages
        }

        return Response(response_data, status=status.HTTP_200_OK)
    

class UniqueSendersByUserApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.query_params.get('user_id')
        
        if not user_id:
            return Response({'detail': 'User ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = UserProfile.objects.get(pk=user_id)
        except UserProfile.DoesNotExist:
            raise Http404

        # Get distinct recipient (astrologer) IDs for messages sent by the specified user
        messages = Message.objects.filter(sender=user).values('recipient').distinct()
        unique_astrologer_ids = [message['recipient'] for message in messages]

        # Retrieve AstrologerProfile instances for the unique recipient IDs
        unique_astrologers = AstrologerProfile.objects.filter(id__in=unique_astrologer_ids)

        # Serialize the AstrologerProfile instances
        serializer = AstrologerProfileSerializers(unique_astrologers, many=True, context={'request': request})
        astrologer_data = [{'name': astrologer['name'], 'image': request.build_absolute_uri(astrologer['profile_picture']), 'astrologer_id':astrologer['id'], "user_id": user_id, 'user':True} for astrologer in serializer.data]

        response_data = {
            'message': 'Unique astrologers retrieved successfully',
            'unique_astrologers': astrologer_data
        }

        return Response(response_data, status=status.HTTP_200_OK)