from django.shortcuts import render
from rest_framework.permissions import AllowAny,IsAuthenticated
from astrologerprofile.filters import AstrologerProfileFilter
from userprofile.serializer import UserProfileSerializers
from userprofile.models import UserProfile
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.filters import OrderingFilter, SearchFilter
from kestrotalk.pagination import CommonPagination
# Create your views here.

class UserAdminApiview(generics.ListAPIView):
    permission_classes = [IsAuthenticated,]
    serializer_class = UserProfileSerializers
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    filterset_class = AstrologerProfileFilter
    pagination_class = CommonPagination

    def get_queryset(self):
        # user = self.request.user
        queryset = UserProfile.objects.all().order_by("-created_at")
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)  # Use paginate_queryset to get the paginated queryset
        
        serializer = self.get_serializer(queryset, many=True)
        return self.get_paginated_response(serializer.data or [])