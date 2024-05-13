from django.db import models
from account.models import BaseModel,User
from  astrologerprofile.models import AstrologerProfile
from userprofile.models import UserProfile
# Create your models here.

class Offers(BaseModel):
    user = models.ForeignKey(AstrologerProfile,models.CASCADE,null=True,blank=True)
    offer_name = models.CharField(max_length=100,null=True,blank=True)
    display_name = models.CharField(max_length=100,null=True,blank=True)
    offer_name = models.CharField(max_length=100,null=True,blank=True)
    percentage_off = models.IntegerField(null=True,blank=True)
    active = models.BooleanField(default=False)
