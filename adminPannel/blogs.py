from django.shortcuts import render
from blog.models import *
from blog.serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status

class BlogAPIview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return Blogs.objects.get(pk=pk)
        except Blogs.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                blog_instance = self.get_object(pk)
                serializer = BlogSerializers(blog_instance)
                return Response(serializer.data)

            else:
                queryset = Blogs.objects.all().order_by("-created_at")
                first_name = request.query_params.get('user_first_name')
                created_at_gte = request.query_params.get('created_at_gte')
                created_at_lte = request.query_params.get('created_at_lte')
                title = request.query_params.get('title')
                if first_name:
                    queryset = queryset.filter(user__first_name__icontains=first_name)
                if created_at_gte:
                    queryset = queryset.filter(created_at__gte=created_at_gte)
                if created_at_lte:
                    queryset = queryset.filter(created_at__lte=created_at_lte)
                if title:
                    queryset = queryset.filter(title__icontains=title)
                serializer = BlogSerializers(queryset, many=True)
                response_data = {
                    'message': 'BLog  Get Successfully',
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