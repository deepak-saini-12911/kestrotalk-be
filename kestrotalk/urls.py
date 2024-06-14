from django.contrib import admin
from django.urls import path,include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from django.conf import settings
from django.conf.urls.static import static
# schema_view = get_schema_view(
#     openapi.Info(
#         title="Your API",
#         default_version='v1',
#         description="Your API description",
#       #   terms_of_service="https://www.example.com/policies/terms/",
#       #   contact=openapi.Contact(email="contact@example.com"),
#       #   license=openapi.License(name="BSD License"),
#     ),
#     public=True,
#     permission_classes=(permissions.AllowAny,),
# )

admin.site.site_header = 'Kestro Talk'
admin.site.site_title = 'Kestro Talk'
admin.site.index_title = 'Kestro Talk'

urlpatterns = [
  
   path('admin/', admin.site.urls),
   path('account/', include('account.urls')),
   path('user/', include('userprofile.urls')),
   path('astrologer/', include('astrologerprofile.urls')),
   path('blog/', include('blog.urls')),
   path('pooja/', include('bookPooja.urls')),
   path('kundali/', include('kundali.urls')),
   path('offers/', include('offers.urls')),
   path('bank/', include('bank_deatils.urls')),
   path('reel/', include('reels.urls')),
   path('predfined/', include('predefinedMessage.urls')),
   path('chat/', include('chat.urls')),
   path('gifts/', include('gifts.urls')),
   path('notice/', include('notice.urls')),
   
   path('admin-pannel/', include('adminPannel.urls')),
  #  path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
  #  path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
   
]+static(settings.MEDIA_URL, document_root = settings.MEDIA_ROOT)







   
