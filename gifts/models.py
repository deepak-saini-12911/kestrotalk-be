from django.db import models
from account.models import BaseModel,User
from astrologerprofile.models import AstrologerProfile

# Create your models here.
class Gifts(BaseModel):
    user = models.ForeignKey(User,models.CASCADE,null=True,blank=True)
    astrologer = models.ForeignKey(AstrologerProfile, models.CASCADE, null=True, blank=True)
    img = models.ImageField(null=True,blank=True)
    name = models.CharField(max_length=100,null=True,blank=True)
    price = models.IntegerField(null=True,blank=True)

    def __str__(self):
        return self.name