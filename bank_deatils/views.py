from django.shortcuts import render
from .models import *
from .serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status
# Create your views here.


class BankDeatilsAPIview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return BankDeatils.objects.get(pk=pk)
        except BankDeatils.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                blog_instance = self.get_object(pk)
                serializer = BankDeatilsSerializers(blog_instance)
                return Response(serializer.data)

            else:
                data = BankDeatils.objects.filter(user=request.user).order_by("-created_at")
                serializer = BankDeatilsSerializers(data, many=True)
                response_data = {
                    'message': 'Bank Deatils Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
                
                 
    def post(self, request, format=None):
        current_user = request.user
        mutable_data = request.data.copy()
        mutable_data['user'] = current_user.id 
        
        serializer = BankDeatilsSerializers(data=mutable_data)

        # Check if the data passed is valid
        serializer.is_valid(raise_exception=True)
        
        # Check if a bank details record already exists for the current user
        existing_record = BankDeatils.objects.filter(user=current_user).first()
        
        if existing_record:
            # Update the existing record
            serializer = BankDeatilsSerializers(existing_record, data=mutable_data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            message = 'Bank Details updated Successfully'
        else:
            # Save the new record
            serializer.save()
            message = 'Bank Details saved Successfully'
        
        # Return Response to User
        response = Response()
        response.data = {
            'message': message,
            'data': serializer.data
        }
        return response
    
    def patch(self, request, pk=None, format=None):
           
        blogs_to_update = BankDeatils.objects.get(pk=pk)
        serializer = BankDeatilsSerializers(blogs_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Bank Deatils updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        blogs_to_delete =  BankDeatils.objects.get(pk=pk)

            # delete the todo
        blogs_to_delete.delete()

        return Response({
            'message': 'Bank Deatils Deleted Successfully'
        })