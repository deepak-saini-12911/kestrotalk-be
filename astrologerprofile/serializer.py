from rest_framework import serializers
from .models import *
from django.core.exceptions import ObjectDoesNotExist
from django.contrib.sites.shortcuts import get_current_site
from django.urls import reverse
from django.db.models import F

# register serializers

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"


class FollowAstrologerSerializers(serializers.ModelSerializer):
    class Meta:
        model = FollowAstrologer
        fields = '__all__'
    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user_profile'] = self.get_user_name(instance)
        return response
    def get_user_name(self, instance):
        user_profile = instance.user_profile
        if user_profile:
            user = user_profile.user  # Accessing the related User object
            return f"{user.first_name} {user.last_name}" if user.first_name and user.last_name else user.username
        
class FollowAstrologerUserSerializers(serializers.ModelSerializer):
    class Meta:
        model = FollowAstrologer
        fields = '__all__'
    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['astrologer_name'] = self.get_astrologer_name(instance)
        return response

    def get_astrologer_name(self, instance):
        astrologer_profile = instance.astrologer_follow
        if astrologer_profile:
            return astrologer_profile.name  # Accessing the name field from the AstrologerProfile
        return None
    
class ReviewsSerializers(serializers.ModelSerializer):
    profile_picture = serializers.SerializerMethodField()
    class Meta:
        model = Reviews
        fields = '__all__'
    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user_profile'] = self.get_user_name(instance)
        return response
    def get_user_name(self, instance):
        user_profile = instance.user_profile
        if user_profile:
            user = user_profile.user  # Accessing the related User object
            return f"{user.first_name} {user.last_name}" if user.first_name and user.last_name else user.username
        
        return "Anonymous"
    def get_profile_picture(self, instance):
        user_profile = instance.user_profile
        if user_profile and user_profile.profile_picture:
            request = self.context.get('request')
            if request:
                # Get the absolute URL using the request object
                return request.build_absolute_uri(user_profile.profile_picture.url)
            else:
                # If request is not available, return only the relative URL
                return user_profile.profile_picture.url
        return None
    
    

class TopAstrologerSerializer(serializers.ModelSerializer):
    class Meta:
        model = TopAstrologer
        fields = "__all__"
# this serializer is realated to the user to double the price.
class AstrologerProfileSerializers(serializers.ModelSerializer):
    category_names = serializers.SerializerMethodField()
    celebrity = serializers.SerializerMethodField()
    top_choice = serializers.SerializerMethodField()
    rising_star = serializers.SerializerMethodField()
    charges_per_min = serializers.SerializerMethodField()

    class Meta:
        model = AstrologerProfile
        fields = '__all__'
        

    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user'] = self.get_user_name(instance)
        charges_per_min = instance.charges_per_min
        if charges_per_min is not None:
            response['charges_per_min'] *= 2  # Double the value
        
        response['celebrity'] = self.get_celebrity(instance)
        response['top_choice'] = self.get_top_choice(instance)
        response['rising_star'] = self.get_rising_star(instance)
        
        return response

    def get_user_name(self, instance):
        user = instance.user
        if user:
            return f"{user.first_name} {user.last_name}"
        return None

    def create(self, validated_data):
        # Check if a user with the same ID already exists
        user_id = validated_data.get('user').id
        existing_profile = AstrologerProfile.objects.filter(user_id=user_id).first()
        if existing_profile:
            raise serializers.ValidationError("Astrologer profile already exists.")

        # Create a new user profile if it doesn't exist
        return super().create(validated_data)

    def get_category_names(self, instance):
        categories = instance.category_names.all()
        return [category.category_name for category in categories]
    

    def get_celebrity(self, instance):
        try:
            top_astrologer = instance.topastrologer.first()
            print("Top Astrologer:", top_astrologer)  # Print the top astrologer object
            print("Celebrity:", top_astrologer.celebrity if top_astrologer else None)  #
            return top_astrologer.celebrity if top_astrologer and top_astrologer.celebrity else False
        except ObjectDoesNotExist:
            return False

    def get_top_choice(self, instance):
        try:
            top_astrologer = instance.topastrologer.first()
            print("Top Astrologer:", top_astrologer)  # Print the top astrologer object
            print("Celebrity:", top_astrologer.celebrity if top_astrologer else None)  #
            return top_astrologer.top_choice if top_astrologer and top_astrologer.top_choice else False
        except ObjectDoesNotExist:
            return False

    def get_rising_star(self, instance):
        try:
            top_astrologer = instance.topastrologer.first()
            print("Top Astrologer:", top_astrologer)  # Print the top astrologer object
            print("Celebrity:", top_astrologer.celebrity if top_astrologer else None)  # Print the value of celebrity
            return top_astrologer.rising_star if top_astrologer and top_astrologer.rising_star else False
        except ObjectDoesNotExist:
            return False

    def charges_per_min(self, instance):
        # Implement your logic to get the total number of minutes for chats with users
        return instance.charges_per_min * 2  # Double the value

   


class AstrologerProfileParticularSerializers(serializers.ModelSerializer):
    category_names = serializers.SerializerMethodField()
    celebrity = serializers.SerializerMethodField()
    top_choice = serializers.SerializerMethodField()
    rising_star = serializers.SerializerMethodField()
    price_celebrity = serializers.SerializerMethodField()
    price_top_choice = serializers.SerializerMethodField()
    price_rising_star = serializers.SerializerMethodField()

    class Meta:
        model = AstrologerProfile
        fields = '__all__'

    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user'] = self.get_user_name(instance)
        return response

    def get_user_name(self, instance):
        user = instance.user
        if user:
            return f"{user.first_name} {user.last_name}"
        return None

    def create(self, validated_data):
        # Check if a user with the same ID already exists
        user_id = validated_data.get('user').id
        existing_profile = AstrologerProfile.objects.filter(user_id=user_id).first()
        if existing_profile:
            raise serializers.ValidationError("Astrologer profile already exists.")

        # Create a new user profile if it doesn't exist
        return super().create(validated_data)

    def get_category_names(self, instance):
        categories = instance.category_names.all()
        return [category.category_name for category in categories]
    
    def get_price_info(self, instance):
        top_astrologer = instance.top_astrologer
        if top_astrologer:
            price_info = top_astrologer.price
            return price_info
        return None

    def get_celebrity(self, instance):
        top_astrologer = instance.top_astrologer
        return top_astrologer.celebrity if top_astrologer else False

    def get_top_choice(self, instance):
        top_astrologer = instance.top_astrologer
        return top_astrologer.top_choice if top_astrologer else False

    def get_rising_star(self, instance):
        top_astrologer = instance.top_astrologer
        return top_astrologer.rising_star if top_astrologer else False

    def get_price_celebrity(self, instance):
        price_info = self.get_price_info(instance)
        return price_info.price_celebrity if price_info else None

    def get_price_top_choice(self, instance):
        price_info = self.get_price_info(instance)
        return price_info.price_top_choice if price_info else None

    def get_price_rising_star(self, instance):
        price_info = self.get_price_info(instance)
        return price_info.price_rising_star if price_info else None


   