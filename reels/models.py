from django.db import models
from account.models import User,BaseModel
# Create your models here.


class Reels(BaseModel):
    user = models.ForeignKey(User,models.CASCADE,null=True,blank=True)
    title = models.CharField(max_length=100,null=True,blank=True)
    video = models.URLField(null=True,blank=True)

    def __str__(self) -> str:
        return self.title
