from django.shortcuts import render
from .models import *
from .serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status
from .helper import *
from datetime import datetime, timedelta
from django.utils import timezone
import time
# Create your views here.
class DailyPredictionAPI(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        pk = request.GET.get("pk")
        day = request.GET.get('day')
        token = get_auth()
        if pk is None:
            if day:        
                if day.lower()=='today':
                    dte = datetime.today()
                elif day.lower()=='yesterday':
                    dte = datetime.today() - timedelta(days=1)
                elif day.lower()=="tomorrow":
                    dte = datetime.today() + timedelta(days=1)
                dte = dte.date()
                sign_data = DailyPrediction.objects.filter(created_at=dte).count()
                if not sign_data:
                    for i in ['aries', 'leo', 'sagittarius', 'taurus', 'virgo', 'capricorn', 'gemini','libra','aquarius','cancer','scorpio','pisces']:
                        print(i)
                        data = get_daily_prediction(i, day)
                        data = {"daily_prediction":data}
                        time.sleep(10)
                        try:
                            data["created_at"] = dte
                            # data = {"daily_prediction": {"sign_id": 0,"sign_name": i,"date": "2024-05-05","prediction": "You are up for a challenge today! There is no time to procrastinate. Use your intelligence and ace the task entrusted to you."},"created_at":dte},
                            if data is None:
                                return Response({"error":"No data found"}, status=status.HTTP_404_NOT_FOUND)
                            try:
                                serializer = DailyPredictionSerializers(data=data)
                                if not serializer.is_valid():
                                    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
                                
                                serializer.save()
                            except Exception as e:
                                print(e)
                                return Response({"error":"Kundali api error."}, status=status.HTTP_400_BAD_REQUEST)
                        except:
                            print(data)
                            return Response({"error":"Kundali api error."}, status=status.HTTP_400_BAD_REQUEST)
        else:
            query = DailyPrediction.objects.get(pk=pk)
        
        if day:        
            query = DailyPrediction.objects.filter(created_at=dte)
        elif not pk:
            query = DailyPrediction.objects.all()
        try:
            if pk: 
                serializer = DailyPredictionSerializers(query)
            else:
                serializer = DailyPredictionSerializers(query, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except DailyPrediction.DoesNotExist:
            return Response({"error":"No data found"}, status=status.HTTP_404_NOT_FOUND)


    # def post(self, request):
    #     token = get_auth()
    #     data = get_daily_prediction(token, request.data['sign'])
    #     if data is None:
    #         return Response({"error":"No data found"}, status=status.HTTP_404_NOT_FOUND)
    #     print(data)
    #     serializer = DailyPredictionSerializers(data=data)
    #     if not serializer.is_valid():
    #         return Response(serializer.errors, status=status.HTTP_404_NOT_FOUND)
        
    #     serializer.save()
    #     return Response(serializer.data, status=status.HTTP_201_CREATED)
        
class BirthDetailsApi(APIView):
    permission_classes = [AllowAny]

    def get_lat_long(self, city, state, country):
        # Concatenate location string
        location_str = f"{city}, {state}, {country}"

        # Define the URL for the Nominatim API
        url = f"https://nominatim.openstreetmap.org/search?format=json&q={location_str}"
        headers = {"User-Agent": "MyGeolocationApp/1.0"}

        # Make a GET request to the API
        response = requests.get(url, headers=headers)
        data = response.json()

        # Extract latitude and longitude from the response
        if data:
            lat = data[0]['lat']
            lon = data[0]['lon']
            return lat+","+lon
        else:
            return ""
    
    def get(self, request):
        pk = request.GET.get("pk")
        if pk is None:
            # return Response({"error":"None value have no data"}, status=status.HTTP_404_NOT_FOUND)
            query = BirthDetails.objects.all()
        else:
            query = BirthDetails.objects.get(pk=pk)
        try:
            if pk: 
                serializer = BirthDetailsSerializers(query)
            else:
                serializer = BirthDetailsSerializers(query, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except BirthDetails.DoesNotExist:
            return Response({"error":"No data found"}, status=status.HTTP_404_NOT_FOUND)
    
    def post(self, request):

        loc_cor = self.get_lat_long(request.data['city'], request.data['state'], request.data['country'])
        token = get_auth()
        data = get_birth_details(token, request.data['ayanamsa'], loc_cor, request.data['birthdatetime'], "+05:30")
        data = data['data']
        data["coordinates"] = loc_cor
        data['user'] = request.user.id
        serializer = BirthDetailsSerializers(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_404_NOT_FOUND)
        
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class NorthMatchApi(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        pk = request.GET.get('pk')
        query = Match.objects.all()
        serializer = MatchSerializers(query, many=True)

        if pk:
            query = Match.objects.get(pk=pk)
            serializer = MatchSerializers(query)
        
        return Response(serializer.data, statu=status.HTTP_200_OK)
        
    def post(self, request):

        data = match_north(request.data['boy_dob'], request.data['boy_tob'], request.data['boy_tz'], request.data['boy_lat'], request.data['boy_long'], request.data['girl_dob'], request.data['girl_tob'], request.data['girl_tz'], request.data['girl_lat'], request.data['girl_long'], request.data['match_type'].lower())

        data = {"match_details":data, "match_type":request.data['match_type']}
        serializer = MatchSerializers(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

class ExtHoroscopeApi(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = ext_horoscope(request.data['dob'], request.data['tob'], request.data['tz'], request.data['lat'], request.data['lon'])

        serializers = ExtHoroscopeSerializers(data=data)
        if not serializers.is_valid():
            return Response(serializers.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializers.save()
        return Response(serializers.data, status=status.HTTP_200_OK)
    
    def get(self, request):
        query = ExtHoroscope.objects.all()
        serializer = ExtHoroscopeSerializers(query, many=True)

        pk = request.GET.get('pk')
        if pk:
            query = ExtHoroscope.objects.get(pk=pk)
            serializer = ExtHoroscopeSerializers(query)
        
        return Response(serializer.data, status=status.HTTP_200_OK)


class PlanetDetailsApi(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = ext_horoscope(request.data['dob'], request.data['tob'], request.data['tz'], request.data['lat'], request.data['lon'])

        serializers = PlanetDetailsSerializers(data=data)
        if not serializers.is_valid():
            return Response(serializers.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializers.save()
        return Response(serializers.data, status=status.HTTP_200_OK)
    
    def get(self, request):
        query = PlanetDetails.objects.all()
        serializer = PlanetDetailsSerializers(query, many=True)

        pk = request.GET.get('pk')
        if pk:
            query = PlanetDetails.objects.get(pk=pk)
            serializer = PlanetDetailsSerializers(query)
        
        return Response(serializer.data, status=status.HTTP_200_OK)

class NakshatraVastuApi(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = nakshatra_vatuDetails(request.data['nakshatra'])

        serializers = NakshatraVastuSerializers(data=data)
        if not serializers.is_valid():
            return Response(serializers.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializers.save()
        return Response(serializers.data, status=status.HTTP_200_OK)
    
    def get(self, request):
        query = NakshatraVastu.objects.all()
        serializer = NakshatraVastuSerializers(query, many=True)

        pk = request.GET.get('pk')
        if pk:
            query = NakshatraVastu.objects.get(pk=pk)
            serializer = NakshatraVastuSerializers(query)
        
        return Response(serializer.data, status=status.HTTP_200_OK)

class NumerologyApi(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        data = numerology(request.data['name'], request.data['date'])

        serializers = NumerologySerialziers(data=data)
        if not serializers.is_valid():
            return Response(serializers.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializers.save()
        return Response(serializers.data, status=status.HTTP_200_OK)
    
    def get(self, request):
        query = Numerology.objects.all()
        serializer = NumerologySerialziers(query, many=True)

        pk = request.GET.get('pk')
        if pk:
            query = Numerology.objects.get(pk=pk)
            serializer = NumerologySerialziers(query)
        
        return Response(serializer.data, status=status.HTTP_200_OK)

class PanchangApi(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        data = panchang(request.data['date'], request.data['tz'], request.data['time'], request.data['lat'], request.data['lon'], "")
        serializers = PanchangSerialziers(data=data)
        if not serializers.is_valid():
            return Response(serializers.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializers.save()
        return Response(serializers.data, status=status.HTTP_200_OK)
    
    def get(self, request):
        query = Panchang.objects.all()
        serializer = PanchangSerialziers(query, many=True)

        pk = request.GET.get('pk')
        if pk:
            query = Panchang.objects.get(pk=pk)
            serializer = PanchangSerialziers(query)
        
        return Response(serializer.data, status=status.HTTP_200_OK)

class PanchangMonthlyApi(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        data = panchang(request.data['date'], request.data['tz'], request.data['time'], request.data['lat'], request.data['lon'], "monthly")

        serializers = PanchangMonthlySerialziers(data=data)
        if not serializers.is_valid():
            return Response(serializers.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializers.save()
        return Response(serializers.data, status=status.HTTP_200_OK)
    
    def get(self, request):
        query = PanchangMonthly.objects.all()
        serializer = PanchangMonthlySerialziers(query, many=True)

        pk = request.GET.get('pk')
        if pk:
            query = PanchangMonthly.objects.get(pk=pk)
            serializer = PanchangMonthlySerialziers(query)
        
        return Response(serializer.data, status=status.HTTP_200_OK)