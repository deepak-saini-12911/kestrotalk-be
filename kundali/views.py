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
            query = DailyPrediction.objects.get(pk=pk)
        else:
            query = DailyPrediction.objects.all()
        try:
            if pk: 
                serializer = DailyPredictionSerializer(query)
            else:
                serializer = DailyPredictionSerializer(query, many=True)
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
        
# class 