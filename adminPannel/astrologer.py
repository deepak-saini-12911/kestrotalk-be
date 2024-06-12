from django.shortcuts import render
from rest_framework.permissions import AllowAny,IsAuthenticated
from astrologerprofile.filters import AstrologerProfileFilter
from astrologerprofile.serializer import AstrologerProfileSerializers, ReviewsSerializers
from astrologerprofile.models import AstrologerProfile, Reviews
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.filters import OrderingFilter, SearchFilter
from kestrotalk.pagination import CommonPagination
from userprofile.models import UserProfile
from userprofile.serializer import UserProfileSerializers
from .filters import UserProfileFilter
from rest_framework.views import APIView
from django.db.models import Avg, Sum
from chat.models import ChatStarted, CallStarted
# Create your views here.

class AstrologerProfileAdminApiview(generics.ListAPIView):
    permission_classes = [IsAuthenticated,]
    serializer_class = AstrologerProfileSerializers
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    filterset_class = AstrologerProfileFilter
    pagination_class = CommonPagination

    def get_queryset(self):
        # user = self.request.user
        queryset = AstrologerProfile.objects.all().order_by("-created_at")
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)  # Use paginate_queryset to get the paginated queryset
        
        serializer = self.get_serializer(queryset, many=True)
        return self.get_paginated_response(serializer.data or [])
    



class AllUsersAdminApiview(generics.ListAPIView):
    permission_classes = [IsAuthenticated,]
    serializer_class = UserProfileSerializers
    filter_backends = [DjangoFilterBackend, OrderingFilter, SearchFilter]
    filterset_class = UserProfileFilter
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

    



class AstrologerProfileUpdateAPIView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated,]
    serializer_class = AstrologerProfileSerializers
    queryset = AstrologerProfile.objects.all()
    lookup_field = 'id'  # Assuming you are using 'id' as the lookup field



class AllUsersAdminUpdateAPIView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated,]
    serializer_class = UserProfileSerializers
    queryset = UserProfile.objects.all()
    lookup_field = 'id'  # Assuming you are using 'id' as the lookup field


class AstrologerDetailsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        astro_id = request.GET.get('astrologer')
        astr_profile = AstrologerProfile.objects.get(id=astro_id)
        astro_ser = AstrologerProfileSerializers(astr_profile)

        response = {}
        response['basic_details'] = astro_ser.data
        review = Reviews.objects.filter(astrologer_reviews=astr_profile, delete=False)
        response['ratings'] = ReviewsSerializers(review, many=True).data
        average_rating = reviews.aggregate(average_rating=Avg('rating'))['average_rating']
        response['average_rating'] = average_rating
        chats = ChatStarted.objecs.filter(astrologer=astr_profile)
        # Initialize total minutes
        
        total_minutes = 0
        total_earning = chats.filter(started_at=timezone.today()).aggregate(total=Sum('astro_charge'))['total']
        if total_earning is None:
            total_earning = 0

        # Calculate lifetime earning for all chats
        lifetime_earning = chats.aggregate(total=Sum('astro_charge'))['total']
        if lifetime_earning is None:
            lifetime_earning = 0
        
        # Iterate over each chat record to calculate the duration in minutes
        for chat in chats:
            if chat.started_at and chat.ended_at:
                duration = chat.ended_at - chat.started_at
                total_minutes += duration.total_seconds() / 60

        date_range = chats.aggregate(
            earliest_start=Min('started_at'),
            latest_end=Max('ended_at')
        )

        earliest_start = date_range['earliest_start']
        latest_end = date_range['latest_end']

        # Calculate the difference in days between the earliest start and latest end
        if earliest_start and latest_end:
            total_days = (latest_end - earliest_start).days
        else:
            total_days = 0

        response['total_mins_chat'] = total_minutes
        response['daily_mins_chat'] = total_minutes/total_days
        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        chats_today = chats.filter(started_at__gte=today_start, started_at__lt=today_end)

        # Calculate total earning for today's chats
        total_earning_today = chats_today.aggregate(total=Sum('astro_charge'))['total']
        if total_earning_today is None:
            total_earning_today = 0
        
        lifetime_earning = chats.aggregate(total=Sum('astro_charge'))['total']
        if lifetime_earning is None:
            lifetime_earning = 0
        response['total_earning_chat'] = total_minutes
        response['today_earning_chat'] = total_earning_today

        calls = CallStarted.objecs.filter(astrologer=astr_profile)
        # Initialize total minutes
        total_minutes = 0

        # Iterate over each chat record to calculate the duration in minutes
        for call in calls:
            if call.started_at and call.ended_at:
                duration = call.ended_at - call.started_at
                total_minutes += duration.total_seconds() / 60

        date_range = calls.aggregate(
            earliest_start=Min('started_at'),
            latest_end=Max('ended_at')
        )

        earliest_start = date_range['earliest_start']
        latest_end = date_range['latest_end']

        # Calculate the difference in days between the earliest start and latest end
        if earliest_start and latest_end:
            total_days = (latest_end - earliest_start).days
        else:
            total_days = 0

        response['total_mins_call'] = total_minutes
        response['daily_mins_call'] = total_minutes/total_days

        call_today = calls.filter(started_at__gte=today_start, started_at__lt=today_end)

        # Calculate total earning for today's chats
        total_earning_today = call_today.aggregate(total=Sum('astro_charge'))['total']
        if total_earning_today is None:
            total_earning_today = 0
        
        lifetime_earning = calls.aggregate(total=Sum('astro_charge'))['total']
        if lifetime_earning is None:
            lifetime_earning = 0
        response['total_earning_call'] = total_minutes
        response['today_earning_call'] = total_earning_today

        return response