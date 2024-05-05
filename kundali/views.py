from django.shortcuts import render
from .models import *
from .serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status
from .helper import *

# Create your views here.
class DailyPredictionAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        pk = request.GET.get("pk")
        if pk is None:
            # return Response({"error":"None value have no data"}, status=status.HTTP_404_NOT_FOUND)
            query = DailyPrediction.objects.all()
        else:
            query = DailyPrediction.objects.get(pk=pk)
        try:
            if pk: 
                serializer = DailyPredictionSerializers(query)
            else:
                serializer = DailyPredictionSerializers(query, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except DailyPrediction.DoesNotExist:
            return Response({"error":"No data found"}, status=status.HTTP_404_NOT_FOUND)

    def post(self, request):
        token = get_auth()
        data = get_daily_prediction(token, request.data['sign'])
        if data is None:
            return Response({"error":"No data found"}, status=status.HTTP_404_NOT_FOUND)
        print(data)
        serializer = DailyPredictionSerializers(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_404_NOT_FOUND)
        
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
        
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
        data = get_birth_details(token, request.data['ayanamsa'], loc_cor, request.data['birthdatetime'], request.data['timezone'])
        data = data['data']
        data["coordinates"] = loc_cor
        serializer = BirthDetailsSerializers(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_404_NOT_FOUND)
        
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
