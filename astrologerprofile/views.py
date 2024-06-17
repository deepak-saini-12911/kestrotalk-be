from django.shortcuts import render
from .models import *
from .serializer import *
from rest_framework.permissions import AllowAny,IsAuthenticated
from django.http.response import Http404
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from django.db.models import Avg, Count, F, ExpressionWrapper, DurationField, Sum
from django.shortcuts import get_object_or_404
from userprofile.models import UserProfile, Wallet
from chat.fcm_manager import sendPush
from account.models import User, FCMTokens
from chat.models import ChatStarted, CallStarted
from datetime import timedelta
# Create your views here.

class AstrologerProfileApiview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return AstrologerProfile.objects.get(pk=pk)
        except AstrologerProfile.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                data = self.get_object(pk)
                serializer = AstrologerProfileSerializers(data)
                data_new = serializer.data.copy() 
                data_new['phone_no'] = data.user.phone_no

                return Response(data_new)

            else:
                data = AstrologerProfile.objects.filter(is_verified=True).order_by("-created_at")
                serializer = AstrologerProfileSerializers(data, many=True)
                response_data = {
                    'message': 'Astrologer Profile get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = AstrologerProfileSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User
            wallet = Wallet.objects.create(user=request.user)

            response = Response()

            response.data = {
                'message': 'Astrologer Profile Created Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
       
        AstrologerProfile_to_update = AstrologerProfile.objects.get(pk=pk)
        serializer = AstrologerProfileSerializers(AstrologerProfile_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Astrologer Profile updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        Carrer_to_delete =  AstrologerProfile.objects.get(pk=pk)

            # delete the todo
        Carrer_to_delete.delete()

        return Response({
            'message': 'Astrologer Profile Deleted Successfully'
        })


class AstrologerParticularProfileApiview(APIView):
    permission_classes = [IsAuthenticated]
    def get_object(self, pk):
        try:
            return AstrologerProfile.objects.get(pk=pk)
        except AstrologerProfile.DoesNotExist:
            raise Http404
        
    def get(self, request, format=None):
        current_user = request.user

        # Fetch the associated AstrologerProfile for the current user
        astrologer_profile = AstrologerProfile.objects.filter(user=current_user).first()

        if astrologer_profile:
            serializer = AstrologerProfileParticularSerializers(astrologer_profile)
            response_data = {
                'message': 'Astrologer Profile for current user retrieved successfully',
                'data': serializer.data
            }
            return Response(response_data)
        else:
            return Response({'detail': 'Astrologer profile not found for current user'}, status=status.HTTP_404_NOT_FOUND)
            
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = AstrologerProfileParticularSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Astrologer Profile Created Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
           
        AstrologerProfile_to_update = AstrologerProfile.objects.get(pk=pk)
        serializer = AstrologerProfileParticularSerializers(AstrologerProfile_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Astrologer Profile updated Successfully',
            'data': serializer.data
        }
        msg = ""
        if 'chat' in request.data:
            if request.data['chat']:
                msg = 'Astrologer is now avaliable for chats.'
        if 'call' in request.data:
            if request.data['call']:
                msg = 'Astrologer is now avaliable for calls.'
        
        if 'video_call' in request.data:
            if request.data['video_call']:
                msg = 'Astrologer is now avaliable for video calls.'

        if msg!="":
            users = User.objects.filter(user=True)
            tokens = FCMTokens.objects.filter(user__in=users)
            fcm_tokens = [i.device_token for i in tokens]
            
            try:      
                sendPush(AstrologerProfile_to_update.name, msg, fcm_tokens)
            except:
                print("Failed to send notifications.")
                
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        Carrer_to_delete =  AstrologerProfile.objects.get(pk=pk)

            # delete the todo
        Carrer_to_delete.delete()

        return Response({
            'message': 'Astrologer Profile Deleted Successfully'
        })

class ReviewsApiview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return Reviews.objects.get(pk=pk)
        except Reviews.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                data = self.get_object(pk)
                serializer = ReviewsSerializers(data)
                return Response(serializer.data)

            else:
                data = Reviews.objects.filter(delete=False).order_by("-created_at")

                # Calculate average rating
                average_rating = data.aggregate(Avg('rating'))['rating__avg']

                # Calculate count of ratings for each star category
                one_star_count = data.filter(rating=1).count()
                two_star_count = data.filter(rating=2).count()
                three_star_count = data.filter(rating=3).count()
                four_star_count = data.filter(rating=4).count()
                five_star_count = data.filter(rating=5).count()

                # Serialize the reviews
                serializer = ReviewsSerializers(data, many=True)

                # Construct the response data
                response_data = {
                    'message': 'Reviews Get Successfully',
                    'data': serializer.data,
                    'average_rating': average_rating,
                    'one_star_count': one_star_count,
                    'two_star_count': two_star_count,
                    'three_star_count': three_star_count,
                    'four_star_count': four_star_count,
                    'five_star_count': five_star_count
                }

                return Response(response_data)
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            if 'user_profile' not in mutable_data:
                mutable_data['user_profile'] = current_user.userprofile.id 
            
            serializer = ReviewsSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Reviews Created Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
       
        Reviews_to_update = Reviews.objects.get(pk=pk)
        serializer = ReviewsSerializers(Reviews_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Reviews updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        Carrer_to_delete =  Reviews.objects.get(pk=pk)

            # delete the todo
        Carrer_to_delete.delete()

        return Response({
            'message': 'Reviews Deleted Successfully'
        })
    
class ReviewsAstrologerApiview(APIView):
    permission_classes = [AllowAny]
    def get(self, request, format=None):
        astrologer_id = request.query_params.get('astrologer_id')
        if astrologer_id:
            # Fetch reviews for the specified astrologer
            reviews = Reviews.objects.filter(astrologer_reviews_id=astrologer_id,delete=False).order_by("-created_at")

            # Calculate average rating
            average_rating = reviews.aggregate(Avg('rating'))['rating__avg']

            # Calculate count of ratings for each star category
            one_star_count = reviews.filter(rating=1).count()
            two_star_count = reviews.filter(rating=2).count()
            three_star_count = reviews.filter(rating=3).count()
            four_star_count = reviews.filter(rating=4).count()
            five_star_count = reviews.filter(rating=5).count()
            # Serialize the reviews
            serializer = ReviewsSerializers(reviews, many=True)

            # Construct the response data
            response_data = {
                'message': f'Reviews for Astrologer ID {astrologer_id} fetched successfully',
                'data': serializer.data,
                'average_rating': average_rating,
                'one_star_count': one_star_count,
                'two_star_count': two_star_count,
                'three_star_count': three_star_count,
                'four_star_count': four_star_count,
                'five_star_count': five_star_count
            }
            return Response(response_data)
        else:
            # If astrologer_id is not provided, return a bad request response
            return Response({'detail': 'Astrologer ID not provided'}, status=status.HTTP_400_BAD_REQUEST)
        
    def patch(self, request, pk=None, format=None):
        review_instance = get_object_or_404(Reviews, pk=pk)
        serializer = ReviewsSerializers(review_instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        
        # Get the original value of the delete field
        original_delete_value = review_instance.delete
        
        # Save the updated review
        serializer.save()
        
        # If the delete field was changed, update the delete_count
        if original_delete_value != serializer.validated_data.get('delete', original_delete_value):
            astrologer = review_instance.astrologer_reviews  # Get the astrologer of the review
            
            # Count the deleted reviews for the specific astrologer
            deleted_reviews_count = Reviews.objects.filter(
                astrologer_reviews=astrologer,
                delete=True
            ).count()
            
            response_data = {
                'message': 'Review updated successfully',
                'data': serializer.data,
                'deleted_reviews_count': deleted_reviews_count
            }
            return Response(response_data, status=status.HTTP_200_OK)

        # If the delete field was not changed, return the response without counting the deleted reviews
        response_data = {
            'message': 'Review updated successfully',
            'data': serializer.data
        }  
        return Response(response_data, status=status.HTTP_200_OK)





class ReviewsPersonalAstrologerApiview(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        # Get the personal astrologer associated with the current user
        personal_astrologer = get_object_or_404(AstrologerProfile, user=request.user)

        # Fetch reviews for the personal astrologer
        reviews = Reviews.objects.filter(astrologer_reviews=personal_astrologer).order_by("-created_at")

        # Calculate average rating
        average_rating = reviews.aggregate(Avg('rating'))['rating__avg']

        # Calculate count of ratings for each star category
        one_star_count = reviews.filter(rating=1).count()
        two_star_count = reviews.filter(rating=2).count()
        three_star_count = reviews.filter(rating=3).count()
        four_star_count = reviews.filter(rating=4).count()
        five_star_count = reviews.filter(rating=5).count()

        # Serialize the reviews
        serializer = ReviewsSerializers(reviews, many=True)

        # Construct the response data
        response_data = {
            'message': f'Reviews for personal astrologer fetched successfully',
            'data': serializer.data,
            'average_rating': average_rating,
            'one_star_count': one_star_count,
            'two_star_count': two_star_count,
            'three_star_count': three_star_count,
            'four_star_count': four_star_count,
            'five_star_count': five_star_count
        }
        return Response(response_data)



class FollowAstrologerApiview(APIView):
    permission_classes = [AllowAny]

    def get_object(self, pk):
        try:
            return FollowAstrologer.objects.get(pk=pk)
        except FollowAstrologer.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
        astro_id = request.GET.get('astrologer')
        if pk:
            data = self.get_object(pk)
            serializer = FollowAstrologerUserSerializers(data)
            return Response(serializer.data)
        elif astro_id:
            user_prof = UserProfile.objects.get(user=request.user)
            data = FollowAstrologer.objects.filter(astrologer_follow=astro_id, user_profile=user_prof)
            if len(data)>0:
                return Response({"data":"Following"}, status=status.HTTP_200_OK)
            else:
                return Response({"data":"Not Following"}, status=status.HTTP_200_OK)

        else:
            current_user_profile = get_object_or_404(UserProfile, user=request.user)
            data = FollowAstrologer.objects.filter(user_profile=current_user_profile).order_by("-created_at")
            serializer = FollowAstrologerUserSerializers(data, many=True)
            total_followers = data.count()
            response_data = {
                'message': 'Follow Astrologer Get Successfully',
                'data': serializer.data,
                'total_followers': total_followers  # Add total followers count to the response data
            }
            return Response(response_data)

    def post(self, request, format=None):
        current_user = request.user
        user_profile = get_object_or_404(UserProfile, user=current_user)  # Retrieve UserProfile instance

        mutable_data = request.data.copy()
        mutable_data['user_profile'] = user_profile.id  # Use UserProfile instance instead of user ID
        instance = FollowAstrologer.objects.filter(astrologer_follow=AstrologerProfile.objects.get(id=mutable_data['astrologer_follow']),user_profile=user_profile)
        if len(instance)>0:
            return Response({'message': 'You are already following this astrologer.'}, status=status.HTTP_200_OK)

        serializer = FollowAstrologerUserSerializers(data=mutable_data)

        # Check if the data passed is valid
        serializer.is_valid(raise_exception=True)
        serializer.save()

        # Return Response to User
        response_data = {
            'message': 'Follow Astrologer Created Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_201_CREATED)

    
    def patch(self, request, pk=None, format=None):
       
        FollowAstrologer_to_update = FollowAstrologer.objects.get(pk=pk)
        serializer = FollowAstrologerSerializers(FollowAstrologer_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Follow Astrologer updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        Carrer_to_delete =  FollowAstrologer.objects.get(pk=pk)

            # delete the todo
        Carrer_to_delete.delete()

        return Response({
            'message': 'FollowAstrologer Deleted Successfully'
        })
    
class UnFollowUserAPI(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        astro_id = request.data['astrologer']
        user_prof = UserProfile.objects.get(user=request.user)

        data = FollowAstrologer.objects.filter(astrologer_follow=astro_id, user_profile=user_prof)
        data.delete()

        return Response({"message":"Astrologer Unfollowed"})

class FollowAstrologerUserApiview(APIView):
    permission_classes = [AllowAny]

    def get_object(self, pk):
        try:
            return FollowAstrologer.objects.get(pk=pk)
        except FollowAstrologer.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
        if pk:
            data = self.get_object(pk)
            serializer = FollowAstrologerSerializers(data)
            return Response(serializer.data)
        else:
            current_astrologer_follow = get_object_or_404(AstrologerProfile, user=request.user)
            data = FollowAstrologer.objects.filter(astrologer_follow=current_astrologer_follow).order_by("-created_at")
            serializer = FollowAstrologerSerializers(data, many=True)
            total_followers = data.count()
            response_data = {
                'message': 'Follow Astrologer Get Successfully',
                'data': serializer.data,
                'total_followers': total_followers  # Add total followers count to the response data
            }
            return Response(response_data)

    def post(self, request, format=None):
        current_user = request.user
        Astrologer_Profile = get_object_or_404(AstrologerProfile, user=current_user)  # Retrieve UserProfile instance

        mutable_data = request.data.copy()
        mutable_data['Astrologer_Profile'] = AstrologerProfile.id  # Use UserProfile instance instead of user ID

        serializer = FollowAstrologerUserSerializers(data=mutable_data)

        # Check if the data passed is valid
        serializer.is_valid(raise_exception=True)
        serializer.save()

        # Return Response to User
        response_data = {
            'message': 'Follow Astrologer Created Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_201_CREATED)

    
    def patch(self, request, pk=None, format=None):
       
        FollowAstrologer_to_update = FollowAstrologer.objects.get(pk=pk)
        serializer = FollowAstrologerUserSerializers(FollowAstrologer_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Follow Astrologer updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        Carrer_to_delete =  FollowAstrologer.objects.get(pk=pk)

            # delete the todo
        Carrer_to_delete.delete()

        return Response({
            'message': 'FollowAstrologer Deleted Successfully'
        })
    


# follow astrologer 

class FollowAstrologerPersonalApiview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return FollowAstrologer.objects.get(pk=pk)
        except FollowAstrologer.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                data = self.get_object(pk)
                serializer = FollowAstrologerSerializers(data)
                return Response(serializer.data)

            else:
                current_user = request.user
                data = FollowAstrologer.objects.filter(user = current_user).order_by("-created_at")
                serializer = FollowAstrologerSerializers(data, many=True)
                response_data = {
                    'message': 'Follow Astrologer  Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = FollowAstrologerSerializers(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Follow Astrologer Created Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
       
        FollowAstrologer_to_update = FollowAstrologer.objects.get(pk=pk)
        serializer = FollowAstrologerSerializers(FollowAstrologer_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Follow Astrologer updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        Carrer_to_delete =  FollowAstrologer.objects.get(pk=pk)

            # delete the todo
        Carrer_to_delete.delete()

        return Response({
            'message': 'FollowAstrologer Deleted Successfully'
        })

class CategoryProfileApiview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return Category.objects.get(pk=pk)
        except AstrologerProfile.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                data = self.get_object(pk)
                serializer = CategorySerializer(data)
                return Response(serializer.data)

            else:
                data = Category.objects.all().order_by("-created_at")
                serializer = CategorySerializer(data, many=True)
                response_data = {
                    'message': 'category fetch Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = CategorySerializer(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'category Created Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
       
        category_to_update = Category.objects.get(pk=pk)
        serializer = CategorySerializer(category_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'category updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        category_to_delete =  Category.objects.get(pk=pk)

            # delete the todo
        category_to_delete.delete()

        return Response({
            'message': 'category Deleted Successfully'
        })
    

class TopAstrologerApiview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return TopAstrologer.objects.get(pk=pk)
        except TopAstrologer.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                data = self.get_object(pk)
                serializer = TopAstrologerSerializer(data)
                return Response(serializer.data)

            else:
                data = TopAstrologer.objects.all().order_by("-created_at")
                serializer = TopAstrologerSerializer(data, many=True)
                response_data = {
                    'message': 'top Astrologer Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = TopAstrologerSerializer(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Top Astrologer Created Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
       
        AstrologerProfile_to_update = TopAstrologer.objects.get(pk=pk)
        serializer = TopAstrologerSerializer(AstrologerProfile_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Top Astrologer updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        astrologer_to_delete =  TopAstrologer.objects.get(pk=pk)
        astrologer_to_delete.delete()

        return Response({
            'message': 'TOp Astrologer  Deleted Successfully'
        })


class AstrologerPerformance(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        astro_id = request.GET.get("astrologer")
        astro_profile = AstrologerProfile.objects.get(id=astro_id)

        reviews = Reviews.objects.filter(astrologer_reviews=astro_profile, delete=False)

        average_rating = reviews.aggregate(Avg('rating'))['rating__avg']
    
        # Handle the case where there are no reviews
        if average_rating is None:
            average_rating = 0

        # Calculate total chat minutes
        chats = ChatStarted.objects.filter(astrologer=astro_profile)
        chats = chats.annotate(duration=ExpressionWrapper(F('ended_at') - F('started_at'), output_field=DurationField()))
        total_chat_minutes = chats.aggregate(total=Sum('duration'))['total']
        
        if total_chat_minutes is None:
            total_chat_minutes = timedelta(0)
        
        total_chat_minutes = total_chat_minutes.total_seconds() / 60  # Convert to minutes

        # Calculate total call minutes
        calls = CallStarted.objects.filter(astrologer=astro_profile)
        calls = calls.annotate(duration=ExpressionWrapper(F('ended_at') - F('started_at'), output_field=DurationField()))
        total_call_minutes = calls.aggregate(total=Sum('duration'))['total']
        
        if total_call_minutes is None:
            total_call_minutes = timedelta(0)
        
        total_call_minutes = total_call_minutes.total_seconds() / 60  # Convert to minutes

        # Calculate average minutes per chat
        total_chats = chats.count()
        avg_minutes_per_chat = total_chat_minutes / total_chats if total_chats > 0 else 0

        # Calculate average minutes per call
        total_calls = calls.count()
        avg_minutes_per_call = total_call_minutes / total_calls if total_calls > 0 else 0

        followers = FollowAstrologer.objects.filter(astrologer_follow=astro_profile, is_followed=True).count()

        return Response({
            'average_rating': average_rating,
            'total_chat_minutes': total_chat_minutes,
            'total_call_minutes': total_call_minutes,
            'avg_minutes_per_chat': avg_minutes_per_chat,
            'avg_minutes_per_call': avg_minutes_per_call,
            "followers":followers
        })

class TopAstrologerPriceApiview(APIView):
    permission_classes = [AllowAny]
    def get_object(self, pk):
        try:
            return PriceofStarAstrologer.objects.get(pk=pk)
        except PriceofStarAstrologer.DoesNotExist:
            raise Http404
        
    def get(self, request, pk=None, format=None):
            if pk:
                data = self.get_object(pk)
                serializer = PriceofStarAstrologerSerializer(data)
                return Response(serializer.data)

            else:
                data = PriceofStarAstrologer.objects.all().order_by("-created_at")
                serializer = PriceofStarAstrologerSerializer(data, many=True)
                response_data = {
                    'message': 'top Astrologer price Get Successfully',
                    'data': serializer.data
                }

                return Response(response_data)
    def post(self, request, format=None):
            current_user = request.user
            mutable_data = request.data.copy()
            mutable_data['user'] = current_user.id 
            
            serializer = PriceofStarAstrologerSerializer(data=mutable_data)

            # Check if the data passed is valid
            serializer.is_valid(raise_exception=True)
            serializer.save()
            # Return Response to User

            response = Response()

            response.data = {
                'message': 'Top Astrologer price Created Successfully',
                'data': serializer.data
            }
            return response
    
    def patch(self, request, pk=None, format=None):
       
        AstrologerProfile_to_update = PriceofStarAstrologer.objects.get(pk=pk)
        serializer = PriceofStarAstrologerSerializer(AstrologerProfile_to_update, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        response_data = {
            'message': 'Top Astrologer price updated Successfully',
            'data': serializer.data
        }
        return Response(response_data, status=status.HTTP_200_OK)

        
    def delete(self, request, pk, format=None):
        astrologer_to_delete =  PriceofStarAstrologer.objects.get(pk=pk)
        astrologer_to_delete.delete()

        return Response({
            'message': 'TOp Astrologer  price  Deleted Successfully'
        })