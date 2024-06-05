from django.shortcuts import render
from .models import *
from .serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status


class GiftsAPIview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return Gifts.objects.get(pk=pk)
        except Gifts.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                blog_instance = self.get_object(pk)
                serializer = GiftsSerializers(blog_instance)
                return Response(serializer.data)

            else:
                data = Gifts.objects.all().order_by("-created_at")
                serializer = GiftsSerializers(data, many=True)
                response_data = {
                    'message': 'Gifts  Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
                
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = GiftsSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Gifts saved Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
           
        Gifts_to_update = Gifts.objects.get(pk=pk)
        serializer = GiftsSerializers(Gifts_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Gifts updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        Gifts_to_delete =  Gifts.objects.get(pk=pk)

            # delete the todo
        Gifts_to_delete.delete()

        return Response({
            'message': 'Gifts Deleted Successfully'
        })
    




