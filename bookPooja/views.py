from django.shortcuts import render
from .models import *
from .serializer import *
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny,IsAuthenticated
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status



class BookPoojaAPIview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return BookPooja.objects.get(pk=pk)
        except BookPooja.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                pooja_instance = self.get_object(pk)
                serializer = BookPoojaSerializers(pooja_instance)
                return Response(serializer.data)

            else:
                data = BookPooja.objects.all().order_by("-created_at")
                serializer = BookPoojaSerializers(data, many=True)
                response_data = {
                    'message': 'Book Pooja  Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
                
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = BookPoojaSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Book Pooja saved Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
           
        pooja_to_update = BookPooja.objects.get(pk=pk)
        serializer = BookPoojaSerializers(pooja_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Book Pooja updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        pooja_to_delete =  BookPooja.objects.get(pk=pk)

            # delete the todo
        pooja_to_delete.delete()

        return Response({
            'message': 'Book Pooja Deleted Successfully'
        })
    


class BookPoojaAstrologerAPIview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return BookPooja.objects.get(pk=pk)
        except BookPooja.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                pooja_instance = self.get_object(pk)
                serializer = BookPoojaSerializers(pooja_instance)
                return Response(serializer.data)

            else:
                data = BookPooja.objects.filter(user=request.user).order_by("-created_at")
                serializer = BookPoojaSerializers(data, many=True)
                response_data = {
                    'message': 'Book Pooja  Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
                
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = BookPoojaSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Book Pooja saved Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
           
        pooja_to_update = BookPooja.objects.get(pk=pk)
        serializer = BookPoojaSerializers(pooja_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Book Pooja updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        pooja_to_delete =  BookPooja.objects.get(pk=pk)

            # delete the todo
        pooja_to_delete.delete()

        return Response({
            'message': 'Book Pooja Deleted Successfully'
        })
class JoinPoojaAPIview(APIView):
    permission_classes = [IsAuthenticated]
    def get_object(self, pk):
        try:
            return JoinPooja.objects.get(pk=pk)
        except JoinPooja.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                current_user = request.user
                pooja_instance = self.get_object(pk)
                serializer = JoinPoojaSerializers(pooja_instance)
                return Response(serializer.data)

            else:
                data = JoinPooja.objects.filter(user=current_user).order_by("-created_at")
                serializer = JoinPoojaSerializers(data, many=True)
                response_data = {
                    'message': 'join pooja  Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
                
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = JoinPoojaSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': ' Pooja Join Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
           
        pooja_to_update = JoinPooja.objects.get(pk=pk)
        serializer = JoinPoojaSerializers(pooja_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'join Pooja updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        pooja_to_delete =  JoinPooja.objects.get(pk=pk)

            # delete the todo
        pooja_to_delete.delete()

        return Response({
            'message': 'join Pooja Deleted Successfully'
        })

class RemedyAPIview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return Remedy.objects.get(pk=pk)
        except Remedy.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                pooja_instance = self.get_object(pk)
                serializer = RemedySerializers(pooja_instance)
                return Response(serializer.data)

            else:
                data = Remedy.objects.all().order_by("-created_at")
                serializer = RemedySerializers(data, many=True)
                response_data = {
                    'message': 'Book Pooja  Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
                
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = RemedySerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Book Pooja saved Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
           
        pooja_to_update = Remedy.objects.get(pk=pk)
        serializer = RemedySerializers(pooja_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Book Pooja updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        pooja_to_delete =  Remedy.objects.get(pk=pk)

            # delete the todo
        pooja_to_delete.delete()

        return Response({
            'message': 'Book Pooja Deleted Successfully'
        })