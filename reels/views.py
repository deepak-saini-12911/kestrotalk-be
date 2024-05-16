from django.shortcuts import render
from .models import *
from .serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status
# Create your views here.


class ReelsAPIview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return Reels.objects.get(pk=pk)
        except Reels.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                blog_instance = self.get_object(pk)
                serializer = ReelsSerializers(blog_instance)
                return Response(serializer.data)

            else:
                data = Reels.objects.all().order_by("-created_at")
                serializer = ReelsSerializers(data, many=True)
                response_data = {
                    'message': 'Reels Deatils Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
                
                 
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = ReelsSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Reels Deatils saved Successfully',
                'data': serializer.data
            }
            return response    
    def patch(self, request, pk=None, format=None):
           
        blogs_to_update = Reels.objects.get(pk=pk)
        serializer = ReelsSerializers(blogs_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Reels Deatils updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        blogs_to_delete =  Reels.objects.get(pk=pk)

            # delete the todo
        blogs_to_delete.delete()

        return Response({
            'message': 'Bank Deatils Deleted Successfully'
        })