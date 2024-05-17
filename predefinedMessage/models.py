from django.db import models
from account.models import BaseModel,User
# Create your models here.


class PredefinedMessage(BaseModel):
    user = models.ForeignKey(User,models.CASCADE,null=True,blank=True)
    message = models.CharField(max_length=100)