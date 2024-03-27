from django.shortcuts import render
from .models import UserProfile
from rest_framework.views import APIView
from .serializer import UserProfileSerializers
from rest_framework.permissions import IsAuthenticated
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status

class UserProfileApiview(APIView):
    permission_classes = [IsAuthenticated]
    def get_object(self, pk):
        try:
            return UserProfile.objects.get(pk=pk)
        except UserProfile.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                data = self.get_object(pk)
                serializer = UserProfileSerializers(data)
                return Response(serializer.data)

            else:
                user = request.user
                data = UserProfile.objects.filter(user=user).order_by("-created_at")
                serializer = UserProfileSerializers(data, many=True)
                response_data = {
                    'message': 'UserProfile Created Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = UserProfileSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'UserProfile Created Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
       
        UserProfile_to_update = UserProfile.objects.get(pk=pk)
        serializer = UserProfileSerializers(UserProfile_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'User Profile updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        Carrer_to_delete =  UserProfile.objects.get(pk=pk)

            # delete the todo
        Carrer_to_delete.delete()

        return Response({
            'message': 'User Profile Deleted Successfully'
        })