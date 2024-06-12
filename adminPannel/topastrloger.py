from django.shortcuts import render
from bookPooja.models import *
from bookPooja.serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.http.response import Http404
from rest_framework.response import Response
from astrologerprofile.models import AstrologerProfile,TopAstrologer,PriceofStarAstrologer
from astrologerprofile.serializer import AstrologerProfileSerializers,TopAstrologerSerializer,PriceofStarAstrologerSerializer
from rest_framework import status
from kestrotalk.pagination import CommonPagination
from rest_framework import generics
from rest_framework.filters import OrderingFilter, SearchFilter
from astrologerprofile.models import AstrologerProfile
from django_filters.rest_framework import DjangoFilterBackend
from astrologerprofile.filters import AstrologerProfileTopFilter


class TopAstrologerAdminGetFilterApiview(generics.ListAPIView):
    permission_classes = [IsAuthenticated,]
    serializer_class = TopAstrologerSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    filterset_class = AstrologerProfileTopFilter
    pagination_class = CommonPagination

    def get_queryset(self):
        # user = self.request.user
        queryset = TopAstrologer.objects.all().order_by("-created_at")
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)  # Use paginate_queryset to get the paginated queryset
        
        serializer = self.get_serializer(queryset, many=True)
        return self.get_paginated_response(serializer.data or [])

class TopAstrologerAdminApiview(APIView):
    permission_classes = [IsAuthenticated]
    def get_object(self, pk):
        try:
            return TopAstrologer.objects.get(pk=pk)
        except TopAstrologer.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                data = self.get_object(pk)
                serializer = TopAstrologerSerializer(data)
                return Response(serializer.data)

            else:
                data = TopAstrologer.objects.all().order_by("-created_at")
                serializer = TopAstrologerSerializer(data, many=True)
                response_data = {
                    'message': 'top Astrologer Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = TopAstrologerSerializer(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Top Astrologer Created Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
       
        AstrologerProfile_to_update = TopAstrologer.objects.get(pk=pk)
        serializer = TopAstrologerSerializer(AstrologerProfile_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Top Astrologer updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        astrologer_to_delete =  TopAstrologer.objects.get(pk=pk)
        astrologer_to_delete.delete()

        return Response({
            'message': 'TOp Astrologer  Deleted Successfully'
        })
    

class TopAstrologerPriceAdminApiview(APIView):
    permission_classes = [IsAuthenticated]
    def get_object(self, pk):
        try:
            return PriceofStarAstrologer.objects.get(pk=pk)
        except PriceofStarAstrologer.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                data = self.get_object(pk)
                serializer = PriceofStarAstrologerSerializer(data)
                return Response(serializer.data)

            else:
                data = PriceofStarAstrologer.objects.all().order_by("-created_at")
                serializer = PriceofStarAstrologerSerializer(data, many=True)
                response_data = {
                    'message': 'Price of top Astrologer Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = PriceofStarAstrologerSerializer(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Price of astrloger  Created Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
       
        AstrologerProfile_to_update = PriceofStarAstrologer.objects.get(pk=pk)
        serializer = PriceofStarAstrologerSerializer(AstrologerProfile_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Price of astrloger updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        astrologer_to_delete =  PriceofStarAstrologer.objects.get(pk=pk)
        astrologer_to_delete.delete()

        return Response({
            'message': 'Price of astrologer  Deleted Successfully'
        })