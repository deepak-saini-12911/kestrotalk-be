from django.shortcuts import render
from bookPooja.models import *
from bookPooja.serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny,IsAuthenticated
from django.http.response import Http404
from rest_framework.response import Response
from userprofile.models import UserProfile,Wallet
from astrologerprofile.models import AstrologerProfile
from astrologerprofile.serializer import AstrologerProfileSerializers
from rest_framework import status
from kestrotalk.pagination import CommonPagination
from django.utils import timezone
from django.db.models import Sum, Q, Count, ExpressionWrapper, DurationField, F, Avg
from django.db.models.functions import TruncMonth, Coalesce, TruncHour, TruncDay, TruncWeek
from chat.models import ChatStarted, CallStarted, LiveSession
from collections import defaultdict
from gifts.models import SendGift
from itertools import chain
from datetime import datetime, timedelta
from django.utils.dateparse import parse_datetime
from dateutil.relativedelta import relativedelta
import calendar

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

class TotalRevenue(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        today = timezone.now().date()
        start_of_month = today.replace(day=1)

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

        total_gift_sum = SendGift.objects.aggregate(
            total=Sum('gift__price'),
            total_monthly=Sum('gift__price', filter=Q(created_at__gte=start_of_month)),
            total_todays=Sum('gift__price', filter=Q(created_at__gte=today)),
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

        print(total_gift_sum)
        total_earnings['total_gift_lifetime'] = total_gift_sum['total'] or 0
        total_earnings['total_gift_monthly'] = total_gift_sum['total_monthly'] or 0
        total_earnings['total_gift_todays'] = total_gift_sum['total_todays'] or 0
        total_earnings['total_lifetime_earnings'] += (total_gift_sum['total'] or 0)
        total_earnings['total_monthly_earnings'] += (total_gift_sum['total_monthly'] or 0)
        total_earnings['total_todays_earnings'] += (total_gift_sum['total_todays'] or 0)

        return Response(total_earnings)

class ActiveUser(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        
        if not start_date and not end_date:
            start_date = timezone.now().date()
            end_date = timezone.now().date() - relativedelta(months=1)

        chat_users = UserProfile.objects.filter(
            user_chat__started_at__gte=start_date,
            user_chat__ended_at__lte=end_date
        ).distinct()

        # Filter UserProfile instances in CallStarted within the date range
        call_users = UserProfile.objects.filter(
            user_call__started_at__gte=start_date,
            user_call__ended_at__lte=end_date
        ).distinct()

        # Combine the two querysets
        combined_users = chat_users | call_users

        # Get unique UserProfile instances
        unique_users = combined_users.distinct()

        return Response({"activate_users":len(unique_users)})

class TopAstroMonth(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        astro_id = request.GET.get('astrologer')

        astro = AstrologerProfile.objects.get(pk=astro_id)
        
        today = timezone.now().date()

        end_date = today - relativedelta(months=12)

        # Count activities in ChatStarted
        chat_counts = ChatStarted.objects.filter(
            astrologer=astro,
            started_at__date__range=(end_date, today),
        ).annotate(month=TruncMonth('started_at')) \
            .values('month') \
            .annotate(revenue=Sum('astro_charge'), session=Count('id')) \
            .order_by('month')

        # Count activities in CallStarted
        call_counts = CallStarted.objects.filter(
            astrologer=astro,
            started_at__date__range=(end_date, today),
        ).annotate(month=TruncMonth('started_at')) \
            .values('month') \
            .annotate(revenue=Sum('astro_charge'), session=Count('id')) \
            .order_by('month')

        # Count activities in LiveSession where user is the astrologer
        live_counts = LiveSession.objects.filter(
            user=astro.user,
            created_at__date__range=(end_date, today),
        ).annotate(month=TruncMonth('created_at')) \
            .values('month') \
            .annotate(session=Count('id')) \
            .order_by('month')

        # Aggregate data
        monthly_activity = defaultdict(lambda: {'revenue': 0, 'chat_revenue':0, 'call_revenue':0, 'chat_sessions': 0, 'call_sessions': 0, 'live_sessions': 0})

        # Sum up the revenues and sessions from chat sessions
        for entry in chat_counts:
            month = entry['month']
            monthly_activity[month]['revenue'] += entry.get('revenue', 0)
            monthly_activity[month]['chat_revenue'] += entry.get('revenue', 0)
            monthly_activity[month]['chat_sessions'] += entry.get('session', 0)

        # Sum up the revenues and sessions from call sessions
        for entry in call_counts:
            month = entry['month']
            monthly_activity[month]['revenue'] += entry.get('revenue', 0)
            monthly_activity[month]['call_revenue'] += entry.get('revenue', 0)
            monthly_activity[month]['call_sessions'] += entry.get('session', 0)

        # Sum up the sessions from live sessions
        for entry in live_counts:
            month = entry['month']
            monthly_activity[month]['live_sessions'] += entry.get('session', 0)

        # Prepare the response data
        response_data = [
            {
                'date': month.isoformat(),
                'total_revenue': data['revenue'],
                'chat_revenue': data['chat_revenue'],
                'call_revenue': data['call_revenue'],
                'chat_sessions': data['chat_sessions'],
                'call_sessions': data['call_sessions'],
                'live_sessions': data['live_sessions']
            }
            for month, data in sorted(monthly_activity.items())
        ]

        return Response(response_data)

        # Combine and aggregate the counts manually
        activity_counts = defaultdict(lambda: {'chat_count': 0, 'call_count': 0, 'live_count': 0, 'total_activity': 0})

        for entry in chat_counts:
            activity_counts[entry['astrologer']]['chat_count'] += entry['chat_count']
            activity_counts[entry['astrologer']]['total_activity'] += entry['chat_count']

        for entry in call_counts:
            activity_counts[entry['astrologer']]['call_count'] += entry['call_count']
            activity_counts[entry['astrologer']]['total_activity'] += entry['call_count']

        for entry in live_counts:
            activity_counts[entry['astrologer']]['live_count'] += entry['live_count']
            activity_counts[entry['astrologer']]['total_activity'] += entry['live_count']

        # Find the astrologer with the maximum activity
        max_activity_astrologer_id = max(activity_counts, key=lambda k: activity_counts[k]['total_activity'], default=None)

        # Get the actual AstrologerProfile instance
        if max_activity_astrologer_id:
            astrologer_with_max_activity = AstrologerProfile.objects.get(pk=max_activity_astrologer_id)
            serializer = AstrologerProfileSerializers(astrologer_with_max_activity)
            return Response({'top_astrologer': serializer.data})
        else:
            return Response({'top_astrologer': "No data yet"})

class RevenueGrowthRate(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        today = timezone.now().date()
        start_of_month = today.replace(day=1)
        curr_month = start_of_month.month

        prev_month = today.replace(day=1, month=curr_month-1)

        # Calculate total earnings from chats
        total_chat_earnings = ChatStarted.objects.aggregate(
            total_curr_month=Sum('astro_charge', filter=Q(started_at__gte=start_of_month)),
            total_prev_month=Sum('astro_charge', filter=Q(started_at__date=prev_month))
        )

        # Calculate total earnings from calls
        total_call_earnings = CallStarted.objects.aggregate(
            total_curr_month=Sum('astro_charge', filter=Q(started_at__gte=start_of_month)),
            total_prev_month=Sum('astro_charge', filter=Q(started_at__date=prev_month))
        )

        total_gift_sum = SendGift.objects.aggregate(
            total_curr_month=Sum('gift__price', filter=Q(created_at__gte=start_of_month)),
            total_prev_month=Sum('gift__price', filter=Q(created_at__gte=prev_month)),
        )

        # Replace None with 0 in the aggregation results
        total_chat_earnings = {k: v if v is not None else 0 for k, v in total_chat_earnings.items()}
        total_call_earnings = {k: v if v is not None else 0 for k, v in total_call_earnings.items()}
        total_gift_sum = {k: v if v is not None else 0 for k, v in total_gift_sum.items()}

        current_revenue = (
            total_chat_earnings.get('total_curr_month', 0) * 2 +
            total_call_earnings.get('total_curr_month', 0) * 2 +
            total_gift_sum.get('total_curr_month', 0) * 2
        )

        prev_revenue = (
            total_chat_earnings.get('total_prev_month', 0) +
            total_call_earnings.get('total_prev_month', 0) +
            total_gift_sum.get('total_prev_month', 0)
        )

        if prev_revenue != 0:
            percentage_change = ((current_revenue - prev_revenue) / prev_revenue) * 100
        else:
            percentage_change = None

        return Response({'revenue_growth':percentage_change})


class RevenueMonthly(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        if not start_date and not end_date:
            start_date = timezone.now().date()
            end_date = timezone.now().date() - relativedelta(months=1)

        chat_revenue_by_month = (
            ChatStarted.objects.filter(started_at__gte=start_date, started_at__lte=end_date)
            .annotate(month=TruncMonth('started_at'))
            .values('month')
            .annotate(total_revenue=Sum('astro_charge'))
            .order_by('month')
        )

        # Aggregate revenue by month from CallStarted
        call_revenue_by_month = (
            CallStarted.objects.filter(started_at__gte=start_date, started_at__lte=end_date)
            .annotate(month=TruncMonth('started_at'))
            .values('month')
            .annotate(total_revenue=Sum('astro_charge'))
            .order_by('month')
        )

        # Aggregate revenue by month from CallStarted
        gift_revenue_by_month = (
            SendGift.objects.filter(created_at__gte=start_date, created_at__lte=end_date)
            .annotate(month=TruncMonth('created_at'))
            .values('month')
            .annotate(total_revenue=Sum('gift__price'))
            .order_by('month')
        )

        monthly_revenue = defaultdict(int)

        # Sum up the revenues from chat sessions
        for entry in chat_revenue_by_month:
            monthly_revenue[entry['month']] += entry.get('total_revenue', 0) *2

        # Sum up the revenues from call sessions
        for entry in call_revenue_by_month:
            monthly_revenue[entry['month']] += entry.get('total_revenue', 0) *2

        # Sum up the revenues from call sessions
        for entry in gift_revenue_by_month:
            monthly_revenue[entry['month']] += entry.get('total_revenue', 0)

        # Convert to a sorted list of tuples for easier processing
        monthly_revenue = {str(i):{"total_revenue":j,"date":str(i)} for i,j in monthly_revenue.items()}
        
        # Sum up the revenues from chat sessions
        for entry in chat_revenue_by_month:
            monthly_revenue[str(entry['month'])]['chat'] = entry.get('total_revenue', 0) *2

        # Sum up the revenues from call sessions
        for entry in call_revenue_by_month:
            monthly_revenue[str(entry['month'])]['call'] = entry.get('total_revenue', 0) *2

        # Sum up the revenues from call sessions
        for entry in gift_revenue_by_month:
            monthly_revenue[str(entry['month'])]['gift'] = entry.get('total_revenue', 0) *2

        return Response(monthly_revenue.values())

class RevenueService(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Aggregate total revenue from ChatStarted
        chat_total_revenue = ChatStarted.objects.aggregate(total_revenue=Sum('astro_charge'))['total_revenue'] or 0

        # Aggregate total revenue from CallStarted
        call_total_revenue = CallStarted.objects.aggregate(total_revenue=Sum('astro_charge'))['total_revenue'] or 0

        # Aggregate total revenue from Gift
        gift_total_revenue = SendGift.objects.aggregate(total_revenue=Sum('gift__price'))['total_revenue'] or 0

        # Create a defaultdict to store revenue by type
        revenue = defaultdict(int)

        # Store total revenue for chat and call
        revenue['chat'] = chat_total_revenue
        revenue['call'] = call_total_revenue
        revenue['gift'] = gift_total_revenue

        return Response(revenue)

class UserAct(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Get the start_date and end_date from query parameters
        start_date_str = request.query_params.get('start_date')
        end_date_str = request.query_params.get('end_date')

        # Default to today and one month ago if dates are not provided
        if not start_date_str or not end_date_str:
            end_date = timezone.now().date()
            start_date = end_date - timedelta(days=30)
        else:
            try:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            except (TypeError, ValueError):
                raise ValidationError("Invalid date format. Use 'YYYY-MM-DD'.")

            if start_date > end_date:
                raise ValidationError("start_date must be before end_date.")

        # Calculate daily active users
        chat_users_daily = ChatStarted.objects.filter(started_at__date__range=(start_date, end_date)) \
            .annotate(day=TruncDay('started_at')) \
            .values('day') \
            .annotate(count=Count('user', distinct=True))

        call_users_daily = CallStarted.objects.filter(started_at__date__range=(start_date, end_date)) \
            .annotate(day=TruncDay('started_at')) \
            .values('day') \
            .annotate(count=Count('user', distinct=True))

        # Combine daily chat and call users
        daily_active_users = {}
        for entry in chat_users_daily:
            day = entry['day']
            daily_active_users[day] = daily_active_users.get(day, 0) + entry['count']

        for entry in call_users_daily:
            day = entry['day']
            daily_active_users[day] = daily_active_users.get(day, 0) + entry['count']

        # Calculate monthly active users
        chat_users_monthly = ChatStarted.objects.filter(started_at__date__range=(start_date, end_date)) \
            .annotate(month=TruncMonth('started_at')) \
            .values('month') \
            .annotate(count=Count('user', distinct=True))

        call_users_monthly = CallStarted.objects.filter(started_at__date__range=(start_date, end_date)) \
            .annotate(month=TruncMonth('started_at')) \
            .values('month') \
            .annotate(count=Count('user', distinct=True))

        # Combine monthly chat and call users
        monthly_active_users = {}
        for entry in chat_users_monthly:
            month = entry['month']
            monthly_active_users[month] = monthly_active_users.get(month, 0) + entry['count']

        for entry in call_users_monthly:
            month = entry['month']
            monthly_active_users[month] = monthly_active_users.get(month, 0) + entry['count']

        # Prepare the response data
        response_data = {
            'daily_active_users': [{str(day): count} for day, count in daily_active_users.items()],
            'monthly_active_users': [{str(month): count} for month, count in monthly_active_users.items()],
        }

        return Response(response_data)

class UsageDuration(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Calculate session durations and average duration for chats
        chat_durations = ChatStarted.objects.annotate(
            duration=ExpressionWrapper(F('ended_at') - F('started_at'), output_field=DurationField())
        ).values_list('duration', flat=True)

        average_chat_duration = chat_durations.aggregate(Avg('duration'))['duration__avg'] or timedelta(0)

        # Calculate session durations and average duration for calls
        call_durations = CallStarted.objects.annotate(
            duration=ExpressionWrapper(F('ended_at') - F('started_at'), output_field=DurationField())
        ).values_list('duration', flat=True)

        average_call_duration = call_durations.aggregate(Avg('duration'))['duration__avg'] or timedelta(0)

        return Response({
            "avg_chat_duration":average_chat_duration,
            "avg_call_duration":average_call_duration,
            "avg_duration":(average_chat_duration+average_call_duration)/2
        })

class TopAstrlogerPerformance(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')

        if not start_date or not end_date:
            return Response({'error': 'Please provide both start_date and end_date'}, status=status.HTTP_400_BAD_REQUEST)

        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()

        if start_date > end_date:
            return Response({'error': 'start_date cannot be greater than end_date'}, status=status.HTTP_400_BAD_REQUEST)

        monthly_aggregates = []

        current_date = start_date
        while current_date <= end_date:
            first_day_of_month = current_date.replace(day=1)
            _, last_day_of_month = calendar.monthrange(current_date.year, current_date.month)
            last_day_of_month = current_date.replace(day=last_day_of_month)

            if last_day_of_month > end_date:
                last_day_of_month = end_date

            chat = ChatStarted.objects.filter(started_at__date__gte=first_day_of_month, started_at__date__lte=last_day_of_month)
            call = CallStarted.objects.filter(started_at__date__gte=first_day_of_month, started_at__date__lte=last_day_of_month)

            chat_aggregates = chat.values('astrologer__id', 'astrologer__name', 'astrologer__profile_picture').annotate(
                total_sessions=Count('id'),
                total_revenue=Sum('astro_charge')
            )

            call_aggregates = call.values('astrologer__id', 'astrologer__name', 'astrologer__profile_picture').annotate(
                total_sessions=Count('id'),
                total_revenue=Sum('astro_charge')
            )

            combined_aggregates = defaultdict(lambda: {'total_sessions': 0, 'total_revenue': 0})

            for item in chain(chat_aggregates, call_aggregates):
                astro_id = item['astrologer__id']
                astro_name = item['astrologer__name']
                profile_picture = item['astrologer__profile_picture']
                combined_aggregates[astro_id]['astrologer_name'] = astro_name
                combined_aggregates[astro_id]['profile_picture'] = "/media/" + profile_picture
                combined_aggregates[astro_id]['total_sessions'] += item['total_sessions']
                combined_aggregates[astro_id]['total_revenue'] += item['total_revenue']

            combined_aggregates_list = [
                {
                    'astrologer_id': astro_id,
                    'astrologer_name': data['astrologer_name'],
                    'profile': data['profile_picture'],
                    'total_sessions': data['total_sessions'],
                    'total_revenue': data['total_revenue'],
                    'month': first_day_of_month.strftime('%Y-%m')
                }
                for astro_id, data in combined_aggregates.items()
            ]

            sorted_by_sessions = sorted(combined_aggregates_list, key=lambda x: x['total_sessions'], reverse=True)[:10]
            sorted_by_revenue = sorted(combined_aggregates_list, key=lambda x: x['total_revenue'], reverse=True)[:10]

            monthly_aggregates.append({
                'month': first_day_of_month.strftime('%Y-%m'),
                'sessions_top': sorted_by_sessions,
                'revenue_top': sorted_by_revenue
            })

            current_date = (last_day_of_month + timedelta(days=1)).replace(day=1)

        return Response(monthly_aggregates, status=status.HTTP_200_OK)


class ServicePopulatrity(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        chats = ChatStarted.objects.all().count()
        call = CallStarted.objects.all().count()
        live = LiveSession.objects.all().count()

        service_popularity = [
            {'service': 'chat', 'count': chats},
            {'service': 'call', 'count': call},
            {'service': 'live', 'count': live}
        ]

        # Sort the service popularity data
        sorted_service_popularity = sorted(service_popularity, key=lambda x: x['count'], reverse=True)

        # response_data = {
        #     'service': sorted_service_popularity
        # }

        return Response(sorted_service_popularity)

class TimeBasedAna(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        period = 'hourly'

        if period == 'hourly':
            # Aggregate chat and call requests by hour
            chat_data = ChatStarted.objects.annotate(hour=TruncHour('started_at')).values('hour').annotate(count=Count('id'))
            call_data = CallStarted.objects.annotate(hour=TruncHour('started_at')).values('hour').annotate(count=Count('id'))
            aggregated_data = self.aggregate_data(chat_data, call_data, period)

            # Format period as time (HH:00)
            formatted_data = [{'period': period, 'engagement_count': count} for period, count in aggregated_data.items()]

            # Find the maximum engagement period
            max_engagement = self.find_max_engagement(aggregated_data)

            response_data = {
                'engagement_stats': formatted_data,
                'max_engagement': max_engagement
            }

            return Response(response_data, status=status.HTTP_200_OK)

        else:
            return Response({"error": "Invalid period specified. Use 'hourly'."}, status=status.HTTP_400_BAD_REQUEST)

    def aggregate_data(self, chat_data, call_data, period_type):
        combined_data = defaultdict(int)

        if period_type=='hourly':
            period_type = 'hour'

        for item in chat_data:
            period = item[period_type]
            if isinstance(period, str):
                period = datetime.strptime(period, '%Y-%m-%d %H:%M:%S')
            period_str = period.strftime('%H:00')
            combined_data[period_str] += item['count']

        for item in call_data:
            period = item[period_type]
            if isinstance(period, str):
                period = datetime.strptime(period, '%Y-%m-%d %H:%M:%S')
            period_str = period.strftime('%H:00')
            combined_data[period_str] += item['count']

        return combined_data

    def find_max_engagement(self, aggregated_data):
        if not aggregated_data:
            return {'period': '', 'engagement_count': 0}

        max_period = max(aggregated_data, key=aggregated_data.get)
        return {
            'period': max_period,
            'engagement_count': aggregated_data[max_period]
        }

class TimeBasedAnaDaily(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        period = request.query_params.get('period', 'daily')

        if period == 'daily':
            chat_data = ChatStarted.objects.annotate(period=TruncDay('started_at')).values('period').annotate(count=Count('id'))
            call_data = CallStarted.objects.annotate(period=TruncDay('started_at')).values('period').annotate(count=Count('id'))
        elif period == 'weekly':
            chat_data = ChatStarted.objects.annotate(period=TruncWeek('started_at')).values('period').annotate(count=Count('id'))
            call_data = CallStarted.objects.annotate(period=TruncWeek('started_at')).values('period').annotate(count=Count('id'))
        else:
            return Response({"error": "Invalid period specified. Use 'hourly', 'daily', or 'weekly'."}, status=status.HTTP_400_BAD_REQUEST)

        aggregated_data = self.aggregate_data(chat_data, call_data, period)

        formatted_data = [{'period': self.format_period(period, period_type=period), 'engagement_count': count} for period, count in aggregated_data.items()]

        max_engagement = self.find_max_engagement(aggregated_data, period_type=period)

        response_data = {
            'engagement_stats': formatted_data,
            'max_engagement': max_engagement
        }

        return Response(response_data, status=status.HTTP_200_OK)

    def aggregate_data(self, chat_data, call_data, period_type):
        combined_data = defaultdict(int)

        for item in chat_data:
            period = item['period']
            if isinstance(period, str):
                period = datetime.strptime(period, '%Y-%m-%d %H:%M:%S')
            combined_data[period] += item['count']

        for item in call_data:
            period = item['period']
            if isinstance(period, str):
                period = datetime.strptime(period, '%Y-%m-%d %H:%M:%S')
            combined_data[period] += item['count']

        return combined_data

    def format_period(self, period, period_type):
        if period_type == 'hourly':
            return period.strftime('%H:00')
        elif period_type == 'daily':
            return period.strftime('%Y-%m-%d')
        elif period_type == 'weekly':
            # Format the start of the week to a readable string
            week_start = period - timedelta(days=period.weekday())
            return week_start.strftime('%Y-%m-%d')
        else:
            return period

    def find_max_engagement(self, aggregated_data, period_type):
        if not aggregated_data:
            return {'period': '', 'engagement_count': 0}

        max_period = max(aggregated_data, key=aggregated_data.get)
        return {
            'period': self.format_period(max_period, period_type),
            'engagement_count': aggregated_data[max_period]
        }