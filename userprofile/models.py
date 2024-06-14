from django.db import models
from account.models import User,BaseModel
from account.models import User
# Create your models here.

class UserProfile(BaseModel):
    user = models.ForeignKey(User,models.CASCADE)
    profile_picture = models.ImageField(null=True,blank=True)
    full_name = models.CharField(max_length=100,null=True,blank=True)
    date_of_birth = models.CharField(max_length=100,null=True,blank=True)
    time_of_birth = models.CharField(max_length=100,null=True,blank=True)
    place_of_birth = models.CharField(max_length=100,null=True,blank=True)
    current_address = models.CharField(max_length=100,null=True,blank=True)
    pincode = models.IntegerField(null=True,blank=True)
    city_state_address = models.CharField(max_length=100,null=True,blank=True)
    first_free = models.BooleanField(default=False, null=True, blank=True)
    gender = models.CharField(max_length=100,null=True,blank=True)
    def get_profile_picture_url(self):
        if self.profile_picture:
            return self.profile_picture.url
        else:
            return static('images/default_profile_picture.jpg')
    # def __str__(self):
    #     return self.full_name
    

class Wallet(BaseModel):
    user_profile = models.ForeignKey(UserProfile,models.CASCADE,null=True,blank=True)
    user = models.ForeignKey(User,models.CASCADE,null=True,blank=True)  # astrloger wallet
    payment_done = models.BooleanField(default=True)
    amount = models.IntegerField(default=1,null=True,blank=True)
    amount_finished = models.BooleanField(default=False)
    gst = models.IntegerField(null=True,blank=True)

