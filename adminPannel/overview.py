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
        
        user_chats = AstrologerProfile.objects.values('user__first_name').annotate(total_user_chats=Sum('total_number_of_min_chat_with_user'))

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

        # Calculate lifetime, monthly, and today's earnings grouped by user
        earnings = Wallet.objects.filter(user_profile=None).values('user__first_name').annotate(
            lifetime_earnings=Sum('amount'),
            monthly_earnings=Sum('amount', filter=Q(created_at__gte=start_of_month)),
            todays_earnings=Sum('amount', filter=Q(created_at__date=today))
        )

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
            lifetime_earnings=Sum('amount'),
            monthly_earnings=Sum('amount', filter=Q(created_at__gte=start_of_month)),
            todays_earnings=Sum('amount', filter=Q(created_at__date=today))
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