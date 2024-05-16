from django.db import models
from account.models import BaseModel,User

class BankDeatils(BaseModel):
    user = models.ForeignKey(User,models.CASCADE,null=True,blank=True)
    bank_account_name = models.CharField(max_length=100,null=True,blank=True)
    bank_account_number = models.IntegerField(null=True,blank=True)
    bank_name = models.CharField(max_length=100,null=True,blank=True)
    ifsc_code = models.CharField(max_length=100,null=True,blank=True)
    status = models.BooleanField(default=False)
    attachment = models.FileField(null=True,blank=True)