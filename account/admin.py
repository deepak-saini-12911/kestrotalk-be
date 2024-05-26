from django.contrib import admin
from django.utils.translation import gettext_lazy  as _
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from .models import User,OneTimePassword,FCMTokens
from django.contrib.auth.models import Group


class customUserAdmin(UserAdmin):
  #form = UserChangeForm
  fieldsets = (
      (None, {'fields': ( 'phone_no','password', )}),
      (_('Personal info'), {'fields': ('first_name','last_name')}),
      (_('Permissions'), {'fields': ('is_active', 'is_staff', 'is_superuser','user','admin','astrologer','gender'
                                                ),}),
      (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
        (_('user_info'), {'fields': ( 'subscription_based_user',
                                     )}),
  )
  add_fieldsets = (
      (None, {
          'classes': ('wide', ),
          'fields': ('phone_no', 'password1', 'password2'),
      }),
  )
  list_display = [ "phone_no",'subscription_based_user','user','admin','astrologer']
  search_fields = ('phone_no',)
  ordering = ('phone_no', )
admin.site.register(User, customUserAdmin)
admin.site.unregister(Group)

admin.site.register(OneTimePassword)
admin.site.register(FCMTokens)