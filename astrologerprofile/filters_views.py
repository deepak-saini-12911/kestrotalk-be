from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import AstrologerProfile
from .serializer import AstrologerProfileSerializers
from rest_framework.permissions import IsAuthenticated,AllowAny
from .filters import AstrologerProfileFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import ListAPIView
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework import status
from django.db import models
from kestrotalk.pagination import CommonPagination

class AstrologerProfileFilterGeneric(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = AstrologerProfileSerializers
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    filterset_class = AstrologerProfileFilter
    queryset = AstrologerProfile.objects.filter(is_verified=True)
    ordering_fields = ['years_of_experience', 'total_number_of_orders', 'charges_per_min', 'rating', 'gender']
    search_fields = ['category_name', 'language', 'specialization', 'country', 'celebrity', 'top_choice', 'rising_star',
              'gender', 'call', 'chat', 'emergency_chat', 'emergency_call']
    
    pagination_class = CommonPagination  # Add pagination class here

    def get_queryset(self):
        # Ensuring the queryset respects the call and chat conditions
        
        return AstrologerProfile.objects.filter(
            models.Q(call=True) | models.Q(chat=True),
            is_verified=True
        )
    def list(self, request, *args, **kwargs):
        #user_profile = request.user.userprofile 
        queryset = self.filter_queryset(self.get_queryset())
        
        if not queryset.exists():
            return Response({'detail': 'No data found'}, status=status.HTTP_204_NO_CONTENT)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    