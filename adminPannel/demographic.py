from rest_framework.views import APIView
from rest_framework.permissions import AllowAny,IsAuthenticated
from rest_framework.response import Response
from astrologerprofile.models import AstrologerProfile
from django.db.models import Count
from django.db.models import Count, Avg
from userprofile.models import UserProfile
from datetime import date,datetime



class TotalAgeGenderAstrloger(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        # Get the total number of astrologers
        total_astrologers = AstrologerProfile.objects.count()

        # Count male and female astrologers
        gender_counts = AstrologerProfile.objects.values('gender').annotate(count=Count('gender'))
        male_count = gender_counts.filter(gender='male').first()['count'] if gender_counts.filter(gender='male').exists() else 0
        female_count = gender_counts.filter(gender='female').first()['count'] if gender_counts.filter(gender='female').exists() else 0

        # Calculate percentage
        male_percentage = (male_count / total_astrologers) * 100 if total_astrologers > 0 else 0
        female_percentage = (female_count / total_astrologers) * 100 if total_astrologers > 0 else 0

        # Calculate average age
        average_age = AstrologerProfile.objects.aggregate(average_age=Avg('age'))['average_age']

        response_data = {
            'total_astrologers': total_astrologers,
            'male_count': male_count,
            'female_count': female_count,
            'male_percentage': male_percentage,
            'female_percentage': female_percentage,
            'average_age': average_age
        }

        return Response(response_data)
    

class TotalAgeGenderUser(APIView):
    permission_classes = [IsAuthenticated]
    def calculate_age(self, birth_date):
        today = date.today()
        return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    def get(self, request):
        # Get the total number of users
        total_users = UserProfile.objects.count()

        # Count male and female users
        gender_counts = UserProfile.objects.values('gender').annotate(count=Count('gender'))
        male_count = next((item['count'] for item in gender_counts if item['gender'] == 'male'), 0)
        female_count = next((item['count'] for item in gender_counts if item['gender'] == 'female'), 0)

        # Calculate percentage
        male_percentage = (male_count / total_users) * 100 if total_users > 0 else 0
        female_percentage = (female_count / total_users) * 100 if total_users > 0 else 0

        # Calculate average age
        ages = []
        for user in UserProfile.objects.exclude(date_of_birth__isnull=True).exclude(date_of_birth__exact=''):
            if user.date_of_birth:
                try:
                    age = self.calculate_age(datetime.strptime(str(user.date_of_birth),"%d-%m-%Y"))
                except:
                    age = self.calculate_age(datetime.strptime(str(user.date_of_birth),"%Y-%m-%d"))
                ages.append(age)

        average_age = sum(ages) / len(ages) if ages else 0

        response_data = {
            'total_users': total_users,
            'male_count': male_count,
            'female_count': female_count,
            'male_percentage': male_percentage,
            'female_percentage': female_percentage,
            'average_age': average_age
        }

        return Response(response_data)