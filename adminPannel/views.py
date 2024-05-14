from django.shortcuts import render
from astrologerprofile.models import *
from astrologerprofile.serializer import *
from rest_framework.permissions import AllowAny,IsAuthenticated
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404

# Create your views here.


class AstrologerProfileAdminApiview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return AstrologerProfile.objects.get(pk=pk)
        except AstrologerProfile.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                data = self.get_object(pk)
                serializer = AstrologerProfileSerializers(data)
                return Response(serializer.data)

            else:
                data = AstrologerProfile.objects.all().order_by("-created_at")
                serializer = AstrologerProfileSerializers(data, many=True)
                response_data = {
                    'message': 'Astrologer Profile get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = AstrologerProfileSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Astrologer Profile Created Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
       
        AstrologerProfile_to_update = AstrologerProfile.objects.get(pk=pk)
        serializer = AstrologerProfileSerializers(AstrologerProfile_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Astrologer Profile updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        Carrer_to_delete =  AstrologerProfile.objects.get(pk=pk)

            # delete the todo
        Carrer_to_delete.delete()

        return Response({
            'message': 'Astrologer Profile Deleted Successfully'
        })