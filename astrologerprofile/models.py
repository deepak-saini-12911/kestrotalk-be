from django.db import models
from account.models import User,BaseModel
from userprofile.models import UserProfile
from django.utils import timezone
# Create your models here.

class Category(BaseModel):
    category_name = models.CharField(max_length=100,null=True,blank=True)
    # def __str__(self):
    #     return self.category_name


class PriceofStarAstrologer(BaseModel):
    price_celebrity = models.FloatField(null=True,blank=True)
    price_top_choice = models.FloatField(null=True,blank=True)
    price_rising_star = models.FloatField(null=True,blank=True)

class TopAstrologer(BaseModel):
    user = models.ForeignKey(User,models.CASCADE,null=True,blank=True)
    price = models.ForeignKey(PriceofStarAstrologer,models.CASCADE,null=True,blank=True)
    celebrity = models.BooleanField(default=False)
    top_choice = models.BooleanField(default=False)
    rising_star = models.BooleanField(default=False)
    from_date = models.DateField(null=True,blank=True)
    to_date = models.DateField(null=True,blank=True)
    payment_done = models.BooleanField(default=False)

    def check_and_update_status(self):
        today = timezone.now().date()
        if self.to_date and self.to_date < today:
            if self.celebrity or self.rising_star:
                self.celebrity = False
                self.rising_star = False
                self.save(update_fields=['celebrity', 'rising_star'])

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.check_and_update_status()


class AstrologerProfile(BaseModel):
    user = models.ForeignKey(User,models.CASCADE)
    name = models.CharField(max_length=100,null=True,blank=True)
    is_verified = models.BooleanField(default=False)
    profile_picture = models.ImageField(blank=True,null=True)
    profile_picture1 = models.ImageField(blank=True,null=True)
    profile_picture2 = models.ImageField(blank=True,null=True)
    profile_picture3 = models.ImageField(blank=True,null=True)
    profile_picture4 = models.ImageField(blank=True,null=True)
    top_astrologer = models.ForeignKey(TopAstrologer, models.CASCADE, blank=True,null=True)

    years_of_experience = models.IntegerField(null=True,blank=True)
    charges_per_min = models.IntegerField(null=True,blank=True)
    charges_per_min_approved = models.BooleanField(default=False)
    #offer_charges_per_min = models.IntegerField(null=True,blank=True)
    language = models.CharField(max_length=100,blank=True)
    specialization = models.CharField(max_length=100,blank=True)
    total_number_of_orders = models.IntegerField(null=True,blank=True)

    total_number_of_min_chat_with_user = models.IntegerField(null=True,blank=True)  #  this will calculate automatically its not going to show user
    total_number_of_call_chat_with_user = models.IntegerField(null=True,blank=True) #  this will calculate automatically its not going to show user
    age = models.IntegerField(null=True,blank=True) 

    bio = models.TextField(null=True,blank=True)
    country = models.CharField(max_length=100,null=True,blank=True)
    state = models.CharField(max_length=100,null=True,blank=True)
    address = models.CharField(max_length=100,null=True,blank=True)
    certificate_of_astrology = models.FileField(null=True,blank=True)
    category_names = models.ManyToManyField(Category,null=True,blank=True)
    gender = models.CharField(max_length=100,null=True,blank=True)
    # chat and calls online, offine 
    call = models.BooleanField(default=False, null=True, blank=True)
    chat = models.BooleanField(default=False, null=True, blank=True)
    video_call = models.BooleanField(default=False, null=True, blank=True)
    chat_time = models.TimeField(null=True,blank=True)  # online time
    call_time = models.TimeField(null=True,blank=True) # online time
    video_call_time = models.TimeField(null=True,blank=True) # online time
    emergency_call = models.BooleanField(default=False)
    emergency_chat = models.BooleanField(default=False)
    # Profile
    # Qualification
    highest_qualification = models.CharField(max_length=100,null=True,blank=True)
    degree = models.CharField(max_length=100,null=True,blank=True)
    School_college_university = models.CharField(max_length=100,null=True,blank=True)
    form_where_learn_astrologer = models.CharField(max_length=100,null=True,blank=True)
    # social media links
    instagram = models.URLField(null=True,blank=True)
    facebook = models.URLField(null=True,blank=True)
    linkdin = models.URLField(null=True,blank=True)
    youtube_channel = models.URLField(null=True,blank=True)
    website = models.URLField(null=True,blank=True)
    free_mins = models.IntegerField(default=15, null=True, blank=True)

class Reviews(BaseModel):
    astrologer_reviews = models.ForeignKey(AstrologerProfile,models.CASCADE,blank=True,null=True)
    user_profile = models.ForeignKey(UserProfile,models.CASCADE,blank=True,null=True)
    review = models.TextField(null=True,blank=True)
    rating = models.IntegerField(null=True,blank=True)
    reply = models.TextField(null=True, blank=True)  # New field for reply to the review
    delete = models.BooleanField(default=False)
    delete_count = models.IntegerField(null=True,default=0)

class FollowAstrologer(BaseModel):
    astrologer_follow = models.ForeignKey(AstrologerProfile,models.CASCADE,blank=True,null=True)
    user_profile = models.ForeignKey(UserProfile,models.CASCADE,blank=True,null=True)
    is_followed = models.BooleanField(default=False)
    
