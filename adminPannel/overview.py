from django.shortcuts import render
from bookPooja.models import *
from bookPooja.serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny,IsAuthenticated
from django.http.response import Http404
from rest_framework.response import Response
from userprofile.models import UserProfile,Wallet
from astrologerprofile.models import AstrologerProfile
from rest_framework import status
from kestrotalk.pagination import CommonPagination
from django.db.models import Sum
from django.utils import timezone
from django.db.models import Sum, Q
from django.db.models import Count
from chat.models import ChatStarted, CallStarted
from collections import defaultdict
class TotalNumberOfuser(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        total_users = UserProfile.objects.count()
        response_data = {
            'total_users': total_users
        }
        return Response(response_data)

class TotalNumberOfAstrloger(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, format=None):
        total_users = AstrologerProfile.objects.count()
        verified_count = AstrologerProfile.objects.filter(is_verified=True).count()
        unverified_count = total_users - verified_count

        response_data = {
            'total_users': total_users,
            'verified_count': verified_count,
            'unverified_count': unverified_count,
        }
        return Response(response_data)

class TotalNumberOfCalls(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, format=None):
        total_calls = AstrologerProfile.objects.aggregate(total_calls=models.Sum('total_number_of_call_chat_with_user'))['total_calls'] or 0
        
        user_calls = AstrologerProfile.objects.values('user__first_name').annotate(total_user_calls=models.Sum('total_number_of_call_chat_with_user'))

        page = request.query_params.get('page')
        if page:
            paginator = CommonPagination()
          
            result_page = paginator.paginate_queryset(user_calls, request)
            response_data = {
                'total_calls': total_calls,
                'user_calls': result_page,
            }
            return paginator.get_paginated_response(response_data)
        else:
            response_data = {
                'total_calls': total_calls,
                'user_calls': user_calls,
            }
            return Response(response_data)

class TotalNumberOfChats(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, format=None):
        total_chats = AstrologerProfile.objects.aggregate(total_chats=Sum('total_number_of_min_chat_with_user'))['total_chats'] or 0
        
        user_chats = AstrologerProfile.objects.values('name').annotate(total_user_chats=Sum('total_number_of_min_chat_with_user'))

        page = request.query_params.get('page')
        if page:
            paginator = CommonPagination()
          
            result_page = paginator.paginate_queryset(user_chats, request)
            response_data = {
                'total_chats': total_chats,
                'user_chats': result_page,
            }
            return paginator.get_paginated_response(response_data)
        else:
            response_data = {
                'total_chats': total_chats,
                'user_chats': user_chats,
            }
            return Response(response_data)

class TotalEarningOfAstrloger(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        today = timezone.now().date()
        start_of_month = today.replace(day=1)
        astrologer = request.GET.get('astrologer')
        user = request.GET.get('user')
        # Calculate lifetime, monthly, and today's earnings grouped by user
        # earnings = Wallet.objects.filter(user_profile=None).values('name').annotate(
        #     lifetime_earnings=Sum('amount'),
        #     monthly_earnings=Sum('amount', filter=Q(created_at__gte=start_of_month)),
        #     todays_earnings=Sum('amount', filter=Q(created_at__date=today))
        # )
        if not astrologer and not user:
        # Calculate total earnings from chats
            total_chat_earnings = ChatStarted.objects.aggregate(
                total_lifetime_earnings=Sum('astro_charge'),
                total_monthly_earnings=Sum('astro_charge', filter=Q(started_at__gte=start_of_month)),
                total_todays_earnings=Sum('astro_charge', filter=Q(started_at__date=today))
            )

            # Calculate total earnings from calls
            total_call_earnings = CallStarted.objects.aggregate(
                total_lifetime_earnings=Sum('astro_charge'),
                total_monthly_earnings=Sum('astro_charge', filter=Q(started_at__gte=start_of_month)),
                total_todays_earnings=Sum('astro_charge', filter=Q(started_at__date=today))
            )

            # Combine the total earnings
            total_earnings = {
                'total_chat_lifetime_earnings': total_chat_earnings['total_lifetime_earnings'] or 0,
                'total_chat_monthly_earnings': total_chat_earnings['total_monthly_earnings'] or 0,
                'total_chat_todays_earnings': total_chat_earnings['total_todays_earnings'] or 0,
                'total_call_lifetime_earnings': total_call_earnings['total_lifetime_earnings'] or 0,
                'total_call_monthly_earnings': total_call_earnings['total_monthly_earnings'] or 0,
                'total_call_todays_earnings': total_call_earnings['total_todays_earnings'] or 0,
                'total_lifetime_earnings': (total_chat_earnings['total_lifetime_earnings'] or 0) + (total_call_earnings['total_lifetime_earnings'] or 0),
                'total_monthly_earnings': (total_chat_earnings['total_monthly_earnings'] or 0) + (total_call_earnings['total_monthly_earnings'] or 0),
                'total_todays_earnings': (total_chat_earnings['total_todays_earnings'] or 0) + (total_call_earnings['total_todays_earnings'] or 0),
            }
            total_earnings = {
                key: value * 2 for key, value in total_earnings.items()
            }
            return Response(total_earnings) 

        earnings = defaultdict(lambda: defaultdict(lambda: {
            'lifetime_earnings': 0,
            'monthly_earnings': 0,
            'todays_earnings': 0
        }))
        # Calculate chat earnings
        chat_earnings = ChatStarted.objects.filter(Q(astrologer=astrologer) | Q(user=user)).values('astrologer__name', 'user__full_name').annotate(
            lifetime_earnings=Sum('astro_charge'),
            monthly_earnings=Sum('astro_charge', filter=Q(started_at__gte=start_of_month)),
            todays_earnings=Sum('astro_charge', filter=Q(started_at__date=today))
        )

        # Calculate call earnings
        call_earnings = CallStarted.objects.filter(Q(astrologer=astrologer) | Q(user=user)).values('astrologer__name', 'user__full_name').annotate(
            lifetime_earnings=Sum('astro_charge'),
            monthly_earnings=Sum('astro_charge', filter=Q(started_at__gte=start_of_month)),
            todays_earnings=Sum('astro_charge', filter=Q(started_at__date=today))
        )
        multi_val = 1
        if not astrologer and user:
            multi_val = 2
        # Combine chat earnings
        for chat in chat_earnings:
            astrologer_name = chat['astrologer__name']
            user_name = chat['user__full_name']
            if chat['lifetime_earnings']:
                earnings[astrologer_name][user_name]['lifetime_earnings'] += chat['lifetime_earnings'] * multi_val or 0
            if chat['monthly_earnings']:
                earnings[astrologer_name][user_name]['monthly_earnings'] += chat['monthly_earnings'] * multi_val or 0
            if chat['todays_earnings']:
                earnings[astrologer_name][user_name]['todays_earnings'] += chat['todays_earnings'] * multi_val or 0

        # Combine call earnings
        for call in call_earnings:
            astrologer_name = call['astrologer__name']
            user_name = call['user__full_name']
            if call['lifetime_earnings']:
                earnings[astrologer_name][user_name]['lifetime_earnings'] += call['lifetime_earnings'] * multi_val or 0
            if call['monthly_earnings']:
                earnings[astrologer_name][user_name]['monthly_earnings'] += call['monthly_earnings'] * multi_val or 0
            if call['todays_earnings']:
                earnings[astrologer_name][user_name]['todays_earnings'] += call['todays_earnings'] * multi_val or 0

        # Convert to list of dicts if needed
        earnings = [
            {
                'astrologer_name': astrologer_name,
                'user_name': user_name,
                **earnings_data
            }
            for astrologer_name, user_earnings in earnings.items()
            for user_name, earnings_data in user_earnings.items()
        ]
        
        page = request.query_params.get('page')
        if page:
            paginator = CommonPagination()
            # paginator.page_size = 10  # Set your desired page size
            result_page = paginator.paginate_queryset(earnings, request)
            return paginator.get_paginated_response(result_page)
        else:
            response_data = {
                'earnings': earnings,
            }
            return Response(response_data) 


class TotalSpendingMoneyByUser(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        today = timezone.now().date()
        start_of_month = today.replace(day=1)

        # Calculate lifetime, monthly, and today's earnings grouped by user
        spending = Wallet.objects.filter(user=None).values('user__first_name').annotate(
            lifetime_spending=Sum('amount'),
            monthly_spending=Sum('amount', filter=Q(created_at__gte=start_of_month)),
            todays_spending=Sum('amount', filter=Q(created_at__date=today))
        )

        page = request.query_params.get('page')
        if page:
            paginator = CommonPagination()
            # paginator.page_size = 10  # Set your desired page size
            result_page = paginator.paginate_queryset(spending, request)
            return paginator.get_paginated_response(result_page)
        else:
            response_data = {
                'Spending': spending,
            }
            return Response(response_data)  


class TotalPoojaBooking(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, format=None):
        # Retrieve total count of pooja bookings
        total_pooja_count = JoinPooja.objects.count()

        # Retrieve user-wise count of pooja bookings
        user_wise_pooja_count = JoinPooja.objects.values('user_name__first_name').annotate(
            pooja_count=Count('id')
        )

        # Apply pagination if page parameter is provided
        page = request.query_params.get('page')
        if page:
            paginator = CommonPagination()
           
            user_wise_pooja_count_page = paginator.paginate_queryset(user_wise_pooja_count, request)
            return paginator.get_paginated_response({
                'total_pooja_count': total_pooja_count,
                'user_wise_pooja_count': user_wise_pooja_count_page
            })

        return Response({
            'total_pooja_count': total_pooja_count,
            'user_wise_pooja_count': user_wise_pooja_count
        })