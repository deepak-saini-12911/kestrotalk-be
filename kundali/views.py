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
from chat.models import UserDetails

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
                # sign_data = DailyPrediction.objects.filter(created_at=dte).count()
                # print(sign_data)
                sign_data = False
                if not sign_data:
                    for i in ['aries', 'leo', 'sagittarius', 'taurus', 'virgo', 'capricorn', 'gemini','libra','aquarius','cancer','scorpio','pisces']:
                        query = DailyPrediction.objects.filter(created_at=dte, sign=i)
                        if not len(query)>0:
                            # sri = DailyPredictionSerializers(query, many=True)
                            # final_data = final_data+sri.data
                            data = get_daily_prediction(i, day)
                            data = {"daily_prediction":data}
                            time.sleep(10)
                            try:
                                data["created_at"] = dte
                                data['sign'] = i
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
        boy_lat, boy_lon = get_lat_long(request.data['boy_city'], request.data['boy_state'], request.data['boy_country'])
        girl_lat, girl_lon = get_lat_long(request.data['girl_city'], request.data['girl_state'], request.data['girl_country'])

        data = match_north(request.data['boy_dob'], request.data['boy_tob'], 5.5, boy_lat, boy_lon, request.data['girl_dob'], request.data['girl_tob'], 5.5, girl_lon, girl_lon, request.data['match_type'].lower())

        data = {"match_details":data, "match_type":request.data['match_type']}
        serializer = MatchSerializers(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

class ExtHoroscopeApi(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        lat, lon = get_lat_long(request.data['city'], request.data['state'], request.data['country'])

        data = ext_horoscope(request.data['dob'], request.data['tob'], 5.5, lat, lon)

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
        lat, lon = get_lat_long(request.data['city'], request.data['state'], request.data['country'])

        data = planet_details(request.data['dob'], request.data['tob'], 5.5, lat, lon)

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
        lat, lon = get_lat_long(request.data['city'], request.data['state'], request.data['country'])

        data = panchang(request.data['date'], 5.5, request.data['time'], lat, lon, "")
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
        lat, lon = get_lat_long(request.data['city'], request.data['state'], request.data['country'])

        data = panchang(request.data['date'], 5.5, request.data['time'], lat, lon, "monthly")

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

class MangalDoshApi(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        lat, lon = get_lat_long(request.data['city'], request.data['state'], request.data['country'])
        data = mangaldosh(request.data['dob'], request.data['tob'], lat, lon, 5.5)

        serializers = MangalDoshSerialziers(data=data)
        if not serializers.is_valid():
            return Response(serializers.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializers.save()
        return Response(serializers.data, status=status.HTTP_200_OK)
    
    def get(self, request):
        query = MangalDosh.objects.all()
        serializer = MangalDoshSerialziers(query, many=True)

        pk = request.GET.get('pk')
        if pk:
            query = MangalDosh.objects.get(pk=pk)
            serializer = MangalDoshSerialziers(query)
        
        return Response(serializer.data, status=status.HTTP_200_OK)

class KaalsarpDoshApi(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        lat, lon = get_lat_long(request.data['city'], request.data['state'], request.data['country'])
        data = kaalsarpdosh(request.data['dob'], request.data['tob'], lat, lon, 5.5)

        serializers = KaalsarpDoshSerialziers(data=data)
        if not serializers.is_valid():
            return Response(serializers.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializers.save()
        return Response(serializers.data, status=status.HTTP_200_OK)
    
    def get(self, request):
        query = KaalsarpDosh.objects.all()
        serializer = KaalsarpDoshSerialziers(query, many=True)

        pk = request.GET.get('pk')
        if pk:
            query = KaalsarpDosh.objects.get(pk=pk)
            serializer = KaalsarpDoshSerialziers(query)
        
        return Response(serializer.data, status=status.HTTP_200_OK)

class ManglikDoshApi(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        lat, lon = get_lat_long(request.data['city'], request.data['state'], request.data['country'])
        data = manglikdosh(request.data['dob'], request.data['tob'], lat, lon, 5.5)

        serializers = ManglikDoshSerialziers(data=data)
        if not serializers.is_valid():
            return Response(serializers.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializers.save()
        return Response(serializers.data, status=status.HTTP_200_OK)
    
    def get(self, request):
        query = ManglikDosh.objects.all()
        serializer = ManglikDoshSerialziers(query, many=True)

        pk = request.GET.get('pk')
        if pk:
            query = ManglikDosh.objects.get(pk=pk)
            serializer = ManglikDoshSerialziers(query)
        
        return Response(serializer.data, status=status.HTTP_200_OK)

class PitraDoshApi(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        lat, lon = get_lat_long(request.data['city'], request.data['state'], request.data['country'])
        data = pitradosh(request.data['dob'], request.data['tob'], lat, lon, 5.5)

        serializers = PitraDoshSerialziers(data=data)
        if not serializers.is_valid():
            return Response(serializers.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializers.save()
        return Response(serializers.data, status=status.HTTP_200_OK)
    
    def get(self, request):
        query = PitraDosh.objects.all()
        serializer = PitraDoshSerialziers(query, many=True)

        pk = request.GET.get('pk')
        if pk:
            query = PitraDosh.objects.get(pk=pk)
            serializer = PitraDoshSerialziers(query)
        
        return Response(serializer.data, status=status.HTTP_200_OK)

class PapasamyaApi(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        lat, lon = get_lat_long(request.data['city'], request.data['state'], request.data['country'])
        data = papasamya(request.data['dob'], request.data['tob'], lat, lon, 5.5)

        serializers = PapasamyaSerialziers(data=data)
        if not serializers.is_valid():
            return Response(serializers.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializers.save()
        return Response(serializers.data, status=status.HTTP_200_OK)
    
    def get(self, request):
        query = Papasamya.objects.all()
        serializer = PapasamyaSerialziers(query, many=True)

        pk = request.GET.get('pk')
        if pk:
            query = Papasamya.objects.get(pk=pk)
            serializer = PapasamyaSerialziers(query)
        
        return Response(serializer.data, status=status.HTTP_200_OK)

class AllKundaliUser(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        instance_id = request.GET.get('id')
        if instance_id:
            user_details = UserDetails.objects.get(id=instance_id)
            try:
                kundali = KundaliUser.objects.get(user_details=user_details)
                serializer = KundaliUserSerialziers(kundali)
            except Exception as e:
                data = {}
                lat, lon = get_lat_long(user_details.city, user_details.state, user_details.country)
                data['user_details'] = user_details.pk
                # data['match'] = match
                data['pitradosh'] = pitradosh(str(user_details.dob.strftime('%d/%m/%Y')), str(user_details.tob)[:-3], lat, lon,  user_details.tz)
                data['manglikdosh'] = manglikdosh(str(user_details.dob.strftime('%d/%m/%Y')), str(user_details.tob)[:-3], lat, lon,  user_details.tz)
                data['panchang'] = panchang(str(user_details.dob.strftime('%d/%m/%Y')),user_details.tz,str(user_details.tob)[:-3],lat,lon, None)
                data['planetdetails'] = planet_details(str(user_details.dob.strftime('%d/%m/%Y')), str(user_details.tob)[:-3], user_details.tz, lat, lon)
                # data['nakshatravastu'] = nakshatravastu
                # data['nakshatra'] = nakshatra
                # data['chandra_rasi'] = chandra_rasi
                # data['soorya_rasi'] = soorya_rasi
                # data['zodiac'] = zodiac
                # data['additional_info'] = additional_info
                data['papasamya'] = papasamya(str(user_details.dob.strftime('%d/%m/%Y')), str(user_details.tob)[:-3], lat, lon,  user_details.tz)
                data['mangdaldosh'] = mangaldosh(str(user_details.dob.strftime('%d/%m/%Y')), str(user_details.tob)[:-3], lat, lon,  user_details.tz)
                data['horoscope_pdf'] = get_pdf_horscope(str(user_details.name), str(user_details.gender), str(user_details.dob.day), str(user_details.dob.month), str(user_details.dob.year), str(user_details.tob.hour), str(user_details.tob.mins), lat, lon)
                if 'pdf_url' in data['horoscope_pdf']:
                    chart_pages = extract_chart_pages_from_pdf(data['horoscope_pdf']['pdf_url'], user_details.pk)
                    data['charts'] = chart_pages
                    
                serializer = KundaliUserSerialziers(data=data)
                if not serializer.is_valid():
                    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

                serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({"message": "Please provide id"}, status=status.HTTP_400_BAD_REQUEST)