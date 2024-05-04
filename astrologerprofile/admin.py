from django.contrib import admin
from  .models import AstrologerProfile,FollowAstrologer,Reviews,Category,TopAstrologer
# Register your models here.

admin.site.register(AstrologerProfile)
admin.site.register(FollowAstrologer)
admin.site.register(Reviews)
admin.site.register(Category)
admin.site.register(TopAstrologer)
