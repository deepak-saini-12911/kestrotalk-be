from django.shortcuts import render
from bookPooja.models import *
from bookPooja.serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny,IsAuthenticated
from django.http.response import Http404
from rest_framework.response import Response

from astrologerprofile.models import AstrologerProfile,Reviews
from astrologerprofile.serializer import AstrologerProfile,ReviewsSerializers
from rest_framework import status
from kestrotalk.pagination import CommonPagination
from django.db.models import Avg
from collections import defaultdict
from chat.models import Message
from chat.serializer import MessageSerializer
from userprofile.models import UserProfile
from userprofile.serializer import UserProfileSerializers


class ReviewsAstrlogerWiseApiview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return Reviews.objects.get(pk=pk)
        except Reviews.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
        astrologer_id = request.query_params.get('astrologer_id')

        if pk:
            data = self.get_object(pk)
            serializer = ReviewsSerializers(data)
            return Response(serializer.data)
        else:
            if astrologer_id:
                data = Reviews.objects.filter(astrologer_reviews_id=astrologer_id).order_by("-created_at")
            else:
                # data = Reviews.objects.filter(delete=False).order_by("-created_at")
                return Response({'detail': 'Astrologer ID is required'}, status=status.HTTP_400_BAD_REQUEST)

            # Calculate average rating
            average_rating = data.aggregate(Avg('rating'))['rating__avg']

            # Calculate count of ratings for each star category
            one_star_count = data.filter(rating=1).count()
            two_star_count = data.filter(rating=2).count()
            three_star_count = data.filter(rating=3).count()
            four_star_count = data.filter(rating=4).count()
            five_star_count = data.filter(rating=5).count()

            # Serialize the reviews
            serializer = ReviewsSerializers(data, many=True)

            # Construct the response data
            response_data = {
                'message': 'Reviews Get Successfully',
                'data': serializer.data,
                'average_rating': average_rating,
                'one_star_count': one_star_count,
                'two_star_count': two_star_count,
                'three_star_count': three_star_count,
                'four_star_count': four_star_count,
                'five_star_count': five_star_count
            }

            return Response(response_data, status=status.HTTP_200_OK)
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            # if 'user_profile' not in mutable_data:
            #     mutable_data['user_profile'] = current_user.userprofile.id 
            
            serializer = ReviewsSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Reviews Created Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
       
        Reviews_to_update = Reviews.objects.get(pk=pk)
        serializer = ReviewsSerializers(Reviews_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Reviews updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        Carrer_to_delete =  Reviews.objects.get(pk=pk)

            # delete the todo
        Carrer_to_delete.delete()

        return Response({
            'message': 'Reviews Deleted Successfully'
        })
    


class MessagesByAstrologerApiView(APIView):
    permission_classes = [IsAuthenticated]

    # def get(self, request):
    #     user_id = request.query_params.get('user_id')
        
    #     if not user_id:
    #         return Response({'detail': 'User ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        
    #     try:
    #         user = UserProfile.objects.get(pk=user_id)
    #     except UserProfile.DoesNotExist:
    #         raise Http404

    #     messages = Message.objects.filter(sender=user).order_by('timestamp')

    #     # Group messages by astrologer
    #     grouped_messages = defaultdict(list)
    #     for message in messages:
    #         grouped_messages[message.recipient.id].append(MessageSerializer(message).data)

    #     response_data = {
    #         'message': 'Messages retrieved successfully',
    #         'data': grouped_messages
    #     }

    #     return Response(response_data, status=status.HTTP_200_OK)
    def get(self, request):
        user_id = request.query_params.get('user_id')
        astrologer_id = request.query_params.get('astrologer_id')
        
        if not user_id or not astrologer_id:
            return Response({'detail': 'Both User ID and Astrologer ID are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = UserProfile.objects.get(pk=user_id)
            astrologer = AstrologerProfile.objects.get(pk=astrologer_id)
        except UserProfile.DoesNotExist:
            raise Http404
        except AstrologerProfile.DoesNotExist:
            raise Http404

        messages = Message.objects.filter(sender=user, recipient=astrologer).order_by('timestamp')
        serialized_messages = [MessageSerializer(message).data for message in messages]

        response_data = {
            'message': 'Messages retrieved successfully',
            'data': serialized_messages
        }

        return Response(response_data, status=status.HTTP_200_OK)

    
    

class UniqueSendersByAstrologerApiView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        astrologer_id = request.query_params.get('astrologer_id')
        
        if not astrologer_id:
            return Response({'detail': 'Astrologer ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            astrologer = AstrologerProfile.objects.get(pk=astrologer_id)
        except AstrologerProfile.DoesNotExist:
            raise Http404

        messages = Message.objects.filter(recipient=astrologer).values('sender').distinct()
        unique_senders_ids = [message['sender'] for message in messages]
        unique_senders = UserProfile.objects.filter(id__in=unique_senders_ids)

        serializer = UserProfileSerializers(unique_senders, many=True, context={'request': request})
        sender_data = [{'name': sender['full_name'], 'image': sender['profile_picture'],'user_id':sender['id'], 'astrologer_id': astrologer_id,'astrologer': True} for sender in serializer.data]

        response_data = {
            'message': 'Unique senders retrieved successfully',
            'unique_senders': sender_data
        }

        return Response(response_data, status=status.HTTP_200_OK)