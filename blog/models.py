from django.db import models
from account.models import BaseModel,User
from tinymce.models import HTMLField
# Create your models here.

class Blogs(BaseModel):
    user = models.ForeignKey(User,models.CASCADE,null=True,blank=True)
    description = HTMLField()
    tumbnail = models.ImageField(null=True,blank=True)
    title = models.CharField(null=True,blank=True,max_length=100)
    views = models.IntegerField(null=True,blank=True)

    def __str__(self):
        return str(self.views)


