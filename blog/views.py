from django.shortcuts import render
from django.shortcuts import render
from .models import *
from .serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status


class BlogAPIview(APIView):
    permission_classes = [IsAuthenticated]
    def get_object(self, pk):
        try:
            return Blogs.objects.get(pk=pk)
        except Blogs.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                data = Blogs.objects.all().order_by('-created_at')
                serializer = BlogSerializers(data)
                return Response(serializer.data)

            else:
                data = Blogs.objects.all().order_by("-created_at")
                serializer = BlogSerializers(data, many=True)
                response_data = {
                    'message': 'BLog  Created Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
                
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = BlogSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'blog saved Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
           
        blogs_to_update = Blogs.objects.get(pk=pk)
        serializer = BlogSerializers(blogs_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Reviews updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        blogs_to_delete =  Blogs.objects.get(pk=pk)

            # delete the todo
        blogs_to_delete.delete()

        return Response({
            'message': 'Blogs Deleted Successfully'
        })
    

class LatestBlogAPIview(APIView):
    permission_classes = [IsAuthenticated]
    def get_object(self, pk):
        try:
            return Blogs.objects.get(pk=pk)
        except Blogs.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                data = Blogs.objects.all().order_by('-created_at')
                serializer = BlogSerializers(data)
                return Response(serializer.data)

            else:
                data = Blogs.objects.all().order_by("-created_at")[:5]
                serializer = BlogSerializers(data, many=True)
                response_data = {
                    'message': 'BLog  Created Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
                
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = BlogSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'blog saved Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
           
        blogs_to_update = Blogs.objects.get(pk=pk)
        serializer = BlogSerializers(blogs_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Reviews updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        blogs_to_delete =  Blogs.objects.get(pk=pk)

            # delete the todo
        blogs_to_delete.delete()

        return Response({
            'message': 'Blogs Deleted Successfully'
        })