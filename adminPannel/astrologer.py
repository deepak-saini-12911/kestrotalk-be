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
from django.db.models import Avg, Sum, Min, Max
from chat.models import ChatStarted, CallStarted
from datetime import timedelta
from django.utils import timezone
from rest_framework.response import Response
import pandas as pd
from io import BytesIO
from django.http import HttpResponse
from openpyxl import Workbook
from datetime import datetime
from rest_framework import status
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

#     def get(self, request):
#         astro_id = request.GET.get('astrologer')
#         astr_profile = AstrologerProfile.objects.get(id=astro_id)
#         astro_ser = AstrologerProfileSerializers(astr_profile)

#         response = {}
#         response['basic_details'] = astro_ser.data
#         review = Reviews.objects.filter(astrologer_reviews=astr_profile, delete=False)
#         response['ratings'] = ReviewsSerializers(review, many=True).data
#         average_rating = review.aggregate(average_rating=Avg('rating'))['average_rating']
#         response['average_rating'] = average_rating
#         chats = ChatStarted.objects.filter(astrologer=astr_profile)
#         # Initialize total minutes
        
#         total_minutes = 0
#         total_earning = chats.filter(started_at=timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)).aggregate(total=Sum('astro_charge'))['total']
#         if total_earning is None:
#             total_earning = 0

#         # Calculate lifetime earning for all chats
#         lifetime_earning = chats.aggregate(total=Sum('astro_charge'))['total']
#         if lifetime_earning is None:
#             lifetime_earning = 0
        
#         # Iterate over each chat record to calculate the duration in minutes
#         for chat in chats:
#             if chat.started_at and chat.ended_at:
#                 duration = chat.ended_at - chat.started_at
#                 total_minutes += duration.total_seconds() / 60

#         date_range = chats.aggregate(
#             earliest_start=Min('started_at'),
#             latest_end=Max('ended_at')
#         )

#         earliest_start = date_range['earliest_start']
#         latest_end = date_range['latest_end']

#         # Calculate the difference in days between the earliest start and latest end
#         if earliest_start and latest_end:
#             total_days = (latest_end - earliest_start).days
#         else:
#             total_days = 0

#         response['total_mins_chat'] = total_minutes
#         try:
#             response['daily_mins_chat'] = total_minutes/total_days
#         except:
#             response['daily_mins_chat'] = 0

#         today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
#         today_end = today_start + timedelta(days=1)
#         chats_today = chats.filter(started_at__gte=today_start, started_at__lt=today_end)

#         # Calculate total earning for today's chats
#         total_earning_today = chats_today.aggregate(total=Sum('astro_charge'))['total']
#         if total_earning_today is None:
#             total_earning_today = 0
        
#         lifetime_earning = chats.aggregate(total=Sum('astro_charge'))['total']
#         if lifetime_earning is None:
#             lifetime_earning = 0
#         response['total_earning_chat'] = total_minutes
#         response['today_earning_chat'] = total_earning_today

#         calls = CallStarted.objects.filter(astrologer=astr_profile)
#         # Initialize total minutes
#         total_minutes = 0

#         # Iterate over each chat record to calculate the duration in minutes
#         for call in calls:
#             if call.started_at and call.ended_at:
#                 duration = call.ended_at - call.started_at
#                 total_minutes += duration.total_seconds() / 60

#         date_range = calls.aggregate(
#             earliest_start=Min('started_at'),
#             latest_end=Max('ended_at')
#         )

#         earliest_start = date_range['earliest_start']
#         latest_end = date_range['latest_end']

#         # Calculate the difference in days between the earliest start and latest end
#         if earliest_start and latest_end:
#             total_days = (latest_end - earliest_start).days
#         else:
#             total_days = 0

#         response['total_mins_call'] = total_minutes
#         try:
#             response['daily_mins_call'] = total_minutes/total_days
#         except:
#             response['daily_mins_call'] = 0

#         call_today = calls.filter(started_at__gte=today_start, started_at__lt=today_end)

#         # Calculate total earning for today's chats
#         total_earning_today = call_today.aggregate(total=Sum('astro_charge'))['total']
#         if total_earning_today is None:
#             total_earning_today = 0
        
#         lifetime_earning = calls.aggregate(total=Sum('astro_charge'))['total']
#         if lifetime_earning is None:
#             lifetime_earning = 0
#         response['total_earning_call'] = total_minutes
#         response['today_earning_call'] = total_earning_today

#         basic_details = response["basic_details"]
#         required_details = {
#             "name": basic_details["name"],
#             "is_verified": basic_details["is_verified"],
#             "years_of_experience": basic_details["years_of_experience"],
#             "charges_per_min": basic_details["charges_per_min"],
#             "charges_per_min_approved": basic_details["charges_per_min_approved"],
#             "language": basic_details["language"],
#             "specialization": basic_details["specialization"],
#             "total_number_of_orders": basic_details["total_number_of_orders"],
#             "total_number_of_min_chat_with_user": basic_details["total_number_of_min_chat_with_user"],
#             "total_number_of_call_chat_with_user": basic_details["total_number_of_call_chat_with_user"],
#             "average_rating": response["average_rating"],
#             "total_mins_chat": response["total_mins_chat"],
#             "daily_mins_chat": response["daily_mins_chat"],
#             "total_earning_chat": response["total_earning_chat"],
#             "today_earning_chat": response["today_earning_chat"],
#             "total_mins_call": response["total_mins_call"],
#             "daily_mins_call": response["daily_mins_call"],
#             "total_earning_call": response["total_earning_call"],
#             "today_earning_call": response["today_earning_call"]
#         }

#         # Convert to DataFrame
#         df = pd.DataFrame([required_details])
    
#         # Create an Excel workbook and add a worksheet
#         buffer = BytesIO()
#         with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
#             df.to_excel(writer, index=False, sheet_name='Report')

#         # Prepare HTTP response with Excel file
#         buffer.seek(0)
#         response = HttpResponse(buffer, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
#         response['Content-Disposition'] = f'attachment; filename=Astrologer_report_{basic_details["name"]}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'

#         return response
    def get(self, request):
        astro_id = request.GET.get('astrologer')
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
        else:
            start_date = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)

        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        else:
            end_date = timezone.now() + timedelta(days=1)

        if astro_id:
            astrologers = AstrologerProfile.objects.filter(id=astro_id)
        else:
            astrologers = AstrologerProfile.objects.all()

        response_list = []

        for astr_profile in astrologers:
            astro_ser = AstrologerProfileSerializers(astr_profile)
            response = {}
            response['basic_details'] = astro_ser.data

            review = Reviews.objects.filter(astrologer_reviews=astr_profile, delete=False)
            response['ratings'] = ReviewsSerializers(review, many=True).data
            average_rating = review.aggregate(average_rating=Avg('rating'))['average_rating']
            response['average_rating'] = average_rating

            chats = ChatStarted.objects.filter(astrologer=astr_profile, started_at__gte=start_date, started_at__lt=end_date)
            calls = CallStarted.objects.filter(astrologer=astr_profile, started_at__gte=start_date, started_at__lt=end_date)

            total_minutes_chat = sum([(chat.ended_at - chat.started_at).total_seconds() / 60 for chat in chats if chat.started_at and chat.ended_at])
            total_minutes_call = sum([(call.ended_at - call.started_at).total_seconds() / 60 for call in calls if call.started_at and call.ended_at])

            total_earning_chat = chats.aggregate(total=Sum('astro_charge'))['total'] or 0
            total_earning_call = calls.aggregate(total=Sum('astro_charge'))['total'] or 0

            date_range_chat = chats.aggregate(earliest_start=Min('started_at'), latest_end=Max('ended_at'))
            earliest_start_chat = date_range_chat['earliest_start']
            latest_end_chat = date_range_chat['latest_end']
            total_days_chat = (latest_end_chat - earliest_start_chat).days if earliest_start_chat and latest_end_chat else 1

            date_range_call = calls.aggregate(earliest_start=Min('started_at'), latest_end=Max('ended_at'))
            earliest_start_call = date_range_call['earliest_start']
            latest_end_call = date_range_call['latest_end']
            total_days_call = (latest_end_call - earliest_start_call).days if earliest_start_call and latest_end_call else 1

            response['total_mins_chat'] = total_minutes_chat
            response['daily_mins_chat'] = total_minutes_chat / total_days_chat
            response['total_earning_chat'] = total_earning_chat
            response['today_earning_chat'] = total_earning_chat  # Assuming this is for the current date range

            response['total_mins_call'] = total_minutes_call
            response['daily_mins_call'] = total_minutes_call / total_days_call
            response['total_earning_call'] = total_earning_call
            response['today_earning_call'] = total_earning_call  # Assuming this is for the current date range

            response_list.append(response)

        # Create DataFrame for all astrologers
        all_details = []
        for final_response in response_list:
            basic_details = final_response["basic_details"]
            required_details = {
                "name": basic_details["name"],
                "is_verified": basic_details["is_verified"],
                "years_of_experience": basic_details["years_of_experience"],
                "charges_per_min": basic_details["charges_per_min"],
                "charges_per_min_approved": basic_details["charges_per_min_approved"],
                "language": basic_details["language"],
                "specialization": basic_details["specialization"],
                "total_number_of_orders": basic_details["total_number_of_orders"],
                "total_number_of_min_chat_with_user": basic_details["total_number_of_min_chat_with_user"],
                "total_number_of_call_chat_with_user": basic_details["total_number_of_call_chat_with_user"],
                "average_rating": final_response["average_rating"],
                "total_mins_chat": final_response["total_mins_chat"],
                "daily_mins_chat": final_response["daily_mins_chat"],
                "total_earning_chat": final_response["total_earning_chat"],
                "today_earning_chat": final_response["today_earning_chat"],
                "total_mins_call": final_response["total_mins_call"],
                "daily_mins_call": final_response["daily_mins_call"],
                "total_earning_call": final_response["total_earning_call"],
                "today_earning_call": final_response["today_earning_call"]
            }
            all_details.append(required_details)

        # Convert to DataFrame
        df = pd.DataFrame(all_details)

        # Create an Excel workbook and add a worksheet
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Report')

        # Prepare HTTP response with Excel file
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename=Astrologer_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'

        return response