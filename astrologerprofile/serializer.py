from rest_framework import serializers
from .models import *
from django.core.exceptions import ObjectDoesNotExist
from django.contrib.sites.shortcuts import get_current_site
from django.urls import reverse
from django.db.models import F
from django.conf import settings
from offers.models import Offers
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
            # user = user_profile.user  # Accessing the related User object
            # return f"{user.first_name} {user.last_name}" if user.first_name and user.last_name else user.username
            return user_profile.full_name
        else:
            return None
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
    
    
class PriceofStarAstrologerSerializer(serializers.ModelSerializer):
    class Meta:
        model = PriceofStarAstrologer
        fields = "__all__"

class TopAstrologerSerializer(serializers.ModelSerializer):
    price_celebrity = serializers.FloatField(source='price.price_celebrity', read_only=True)
    price_top_choice = serializers.FloatField(source='price.price_top_choice', read_only=True)
    price_rising_star = serializers.FloatField(source='price.price_rising_star', read_only=True)
    astrologer_name = serializers.SerializerMethodField()
    class Meta:
        model = TopAstrologer
        fields = "__all__"

    def get_astrologer_name(self, obj):
        # Accessing the related AstrologerProfile instance
        try:
            astrologer_profile = obj.astrologerprofile.first()
            if astrologer_profile:
                return astrologer_profile.name
        except AstrologerProfile.DoesNotExist:
            return None
        return None



# this serializer is realated to the user to double the price.
class AstrologerProfileSerializers(serializers.ModelSerializer):
    category_names = serializers.SerializerMethodField()
    charges_per_min = serializers.SerializerMethodField()
    profile_picture = serializers.SerializerMethodField()
    profile_picture1 = serializers.SerializerMethodField()
    profile_picture2 = serializers.SerializerMethodField()
    profile_picture3 = serializers.SerializerMethodField()
    profile_picture4 = serializers.SerializerMethodField()
    offer_price = serializers.SerializerMethodField()
    class Meta:
        model = AstrologerProfile
        fields = '__all__'
        

    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user'] = self.get_user_name(instance)
        response['user'] = self.get_user_phone(instance)
        charges_per_min = instance.charges_per_min
        if charges_per_min is not None:
            response['charges_per_min'] *= 2  # Double the value
        
        response['top_astrologer'] = TopAstrologerSerializer(instance.top_astrologer).data
        
        return response

    def get_user_name(self, instance):
        user = instance.user
        if user:
            return f"{user.first_name} {user.last_name}"
        return None
    
    def get_user_phone(self, instance):
        user = instance.user
        if user:
            return f"{user.phone_no}"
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
    

    def charges_per_min(self, instance):
        # Implement your logic to get the total number of minutes for chats with users
        return instance.charges_per_min * 2  # Double the value

    def get_profile_picture(self, instance):
        if instance.profile_picture:
            # Return the relative URL for the profile image
            return f"{settings.MEDIA_URL}{instance.profile_picture}"
        return None

    def get_profile_picture1(self, instance):
        if instance.profile_picture1:
            # Return the relative URL for the profile image
            return f"{settings.MEDIA_URL}{instance.profile_picture1}"
        return None
    
    def get_profile_picture2(self, instance):
        if instance.profile_picture2:
            # Return the relative URL for the profile image
            return f"{settings.MEDIA_URL}{instance.profile_picture2}"
        return None
    
    def get_profile_picture3(self, instance):
        if instance.profile_picture3:
            # Return the relative URL for the profile image
            return f"{settings.MEDIA_URL}{instance.profile_picture3}"
        return None
    
    def get_profile_picture4(self, instance):
        if instance.profile_picture4:
            # Return the relative URL for the profile image
            return f"{settings.MEDIA_URL}{instance.profile_picture4}"
        return None

    def get_offer_price(self, instance):
        offers = Offers.objects.filter(user=instance, active=True, delete=False)
        if offers.exists():
            # Assume there's only one active offer per astrologer, adjust if multiple offers are possible
            offer = offers.first()
            original_price = instance.charges_per_min
            discount = (original_price * offer.percentage_off) / 100
            offer_price = original_price - discount
            return offer_price
        return instance.charges_per_min  # Return the original price if no active offers


class AstrologerProfileParticularSerializers(serializers.ModelSerializer):
    category_names = serializers.SerializerMethodField()
    celebrity = serializers.SerializerMethodField()
    top_choice = serializers.SerializerMethodField()
    rising_star = serializers.SerializerMethodField()
    price_celebrity = serializers.SerializerMethodField()
    price_top_choice = serializers.SerializerMethodField()
    price_rising_star = serializers.SerializerMethodField()
    phone_no = serializers.SerializerMethodField()  # Add this line to include phone number
    is_followed = serializers.SerializerMethodField()

    class Meta:
        model = AstrologerProfile
        fields = '__all__'

    def to_representation(self, instance):
        response = super().to_representation(instance)
        response['user'] = self.get_user_name(instance)
        response['phone_no'] = self.get_phone_no(instance)  # Add this line to include phone number in the response
        response['is_followed'] = self.get_is_followed(instance)
        return response

    def get_user_name(self, instance):
        user = instance.user
        if user:
            return f"{user.first_name} {user.last_name}"
        return None
    
    def get_phone_no(self, instance):
        user = instance.user
        if user:
            return user.phone_no  # Assuming the User model has a phone_number field
        return None

    def get_is_followed(self, instance):
        user_profile = self.context.get('user_profile')
        if user_profile:
            follow_instance = FollowAstrologer.objects.filter(
                astrologer_follow=instance,
                user_profile=user_profile,
                is_followed=True
            ).first()
            return follow_instance is not None
        return False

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


   

class FollowAstrologerUserSerializers(serializers.ModelSerializer):
    class Meta:
        model = FollowAstrologer
        fields = '__all__'
    def to_representation(self, instance):
        response = super().to_representation(instance)
        # response['astrologer_name'] = self.get_astrologer_name(instance)
        response['astrologer_follow'] = AstrologerProfileSerializers(instance.astrologer_follow).data
        return response

    # def get_astrologer_name(self, instance):
    #     astrologer_profile = instance.astrologer_follow
    #     if astrologer_profile:
    #         return astrologer_profile.name  # Accessing the name field from the AstrologerProfile
    #     return None