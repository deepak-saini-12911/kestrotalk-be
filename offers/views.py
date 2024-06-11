from django.shortcuts import render
from .models import *
from .serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status
from  astrologerprofile.models import AstrologerProfile
# Create your views here.


class OffersAPIview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return Offers.objects.get(pk=pk)
        except Offers.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                blog_instance = self.get_object(pk)
                serializer = OfferSerializers(blog_instance)
                return Response(serializer.data)

            else:
                astrologer_profile = AstrologerProfile.objects.filter(user=request.user).first()
                if not astrologer_profile:
                    return Response({
                        'message': 'Astrologer profile not found for the logged-in user.'
                    }, status=404)
                
                # Get the offers for the astrologer
                data = Offers.objects.filter(user=astrologer_profile, delete=False).order_by("-created_at")
                
                # Serialize the data
                serializer = OfferSerializers(data, many=True)
                
                # Prepare the response data
                response_data = {
                    'message': 'Offers Get Successfully',
                    'data': serializer.data
                }

                # Return the response
                return Response(response_data)
                
                 
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            mutable_data['user'] = AstrologerProfile.objects.get(pk=mutable_data['user']).id
            serializer = OfferSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Offer saved Successfully',
                'data': serializer.data
            }
            return response    
    def patch(self, request, pk=None, format=None):
           
        blogs_to_update = Offers.objects.get(pk=pk)
        serializer = OfferSerializers(blogs_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'offers updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        blogs_to_delete =  Offers.objects.get(pk=pk)

            # delete the todo
        blogs_to_delete.delete()

        return Response({
            'message': 'offers Deleted Successfully'
        })