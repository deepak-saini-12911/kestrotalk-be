from django.shortcuts import render
from .models import *
from .serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status
from userprofile.models import UserProfile, Wallet
from astrologerprofile.models import AstrologerProfile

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
    

class SendGiftAPI(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, format=None):
        current_user = request.user
        mutable_data = request.data.copy()
        print(mutable_data['gift'])
        gift = Gifts.objects.get(id=mutable_data['gift'])
        price = gift.price
        serializer = SendGiftSerializer(data=mutable_data)
        user_profile = UserProfile.objects.get(pk=mutable_data['user'])
        user_wallet = Wallet.objects.get(user_profile=user_profile)
        amount = user_wallet.amount
        if amount<price:
            return Response({"error":"Insufficient balance."})
        
        user_wallet.amount = amount-price
        user_wallet.save()

        astro_profile = AstrologerProfile.objects.get(id=mutable_data['astrologer'])
        astro_wallet = Wallet.objects.get(user=astro_profile.user)
        amount = astro_wallet.amount
        astro_wallet.amount = amount+price
        astro_wallet.save()
        
        # Check if the data passed is valid
        serializer.is_valid(raise_exception=True)
        serializer.save()
        # Return Response to User

        response = Response()

        response.data = {
            'message': 'Gifts sent Successfully',
            'data': serializer.data
        }
        return response


