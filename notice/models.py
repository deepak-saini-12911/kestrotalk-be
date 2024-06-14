from django.db import models
from account.models import BaseModel,User
from astrologerprofile.models import AstrologerProfile
# Create your models here.
class Notice(BaseModel):
    astrloger = models.ManyToManyField(AstrologerProfile,blank=True)
    user = models.ForeignKey(User,models.CASCADE,null=True,blank=True)
    description = models.TextField(null=True,blank=True)
    
