from django.db import models
from account.models import User,BaseModel
from tinymce.models import HTMLField
# Create your models here.


class BookPooja(BaseModel):
    user = models.ForeignKey(User,models.CASCADE,null=True,blank=True)
    seats = models.IntegerField(null=True,blank=True)
    time = models.TimeField(null=True,blank=True)
    date = models.DateField(null=True,blank=True)
    title = models.CharField(max_length=100,null=True,blank=True)
    tumbnail = models.ImageField(null=True,blank=True)
    description = HTMLField()
    price = models.FloatField(null=True,blank=True)


class JoinPooja(BaseModel):
    user_name = models.ForeignKey(User,models.CASCADE,null=True,blank=True)
    payment_done = models.BooleanField(default=False)
    book_pooja = models.ForeignKey(BookPooja,models.CASCADE,null=True,blank=True)


class Remedy(BaseModel):
    user = models.ForeignKey(User,models.CASCADE,null=True,blank=True)
    seats = models.IntegerField(null=True,blank=True)
    time = models.TimeField(null=True,blank=True)
    date = models.DateField(null=True,blank=True)
    title = models.CharField(max_length=100,null=True,blank=True)
    tumbnail = models.ImageField(null=True,blank=True)
    description = HTMLField()
    price = models.FloatField(null=True,blank=True)
    category_rem = models.CharField(max_length=255, blank=True, null=True)