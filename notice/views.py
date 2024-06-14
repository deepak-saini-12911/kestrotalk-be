from django.shortcuts import render
from .models import *
from .serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny,IsAuthenticated
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
# Create your views here.


class NoticeAPIview(APIView):
    permission_classes = [IsAuthenticated]
    def get_object(self, pk):
        try:
            return Notice.objects.get(pk=pk)
        except Notice.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
        user = request.user
        try:
            astrologer_profile = AstrologerProfile.objects.get(user=user)
        except AstrologerProfile.DoesNotExist:
            return Response({'detail': 'Astrologer profile not found'}, status=404)

        if pk:
            notice_instance = self.get_object(pk)
            if astrologer_profile in notice_instance.astrloger.all():
                serializer = NoticeSerializers(notice_instance)
                return Response(serializer.data)
            else:
                return Response({'detail': 'Not authorized to view this notice'}, status=403)
        else:
            notices = Notice.objects.filter(
                Q(astrloger__isnull=True) | Q(astrloger=astrologer_profile)
            ).distinct().order_by("-created_at")
            serializer = NoticeSerializers(notices, many=True)
            response_data = {
                'message': 'Notice Get Successfully',
                'data': serializer.data
            }
            return Response(response_data)
                
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = NoticeSerializers(data=mutable_data)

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
           
        blogs_to_update = Notice.objects.get(pk=pk)
        serializer = NoticeSerializers(blogs_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Notice updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        blogs_to_delete =  Notice.objects.get(pk=pk)

            # delete the todo
        blogs_to_delete.delete()

        return Response({
            'message': 'Notice Deleted Successfully'
        })
    


class NoticeForAdminAPIview(APIView):
    permission_classes = [IsAuthenticated]
    def get_object(self, pk):
        try:
            return Notice.objects.get(pk=pk)
        except Notice.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                blog_instance = self.get_object(pk)
                serializer = NoticeSerializers(blog_instance)
                return Response(serializer.data)

            else:
                data = Notice.objects.all().order_by("-created_at")
                serializer = NoticeSerializers(data, many=True)
                response_data = {
                    'message': 'Notice  Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)