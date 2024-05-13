from django.urls import path,include
from .views import *

urlpatterns = [
     path('blog/', BlogAPIview.as_view(),name="BlogAPIview"),
     path('blog/<int:pk>/', BlogAPIview.as_view(),name="BlogAPIview"),

     path('latest-blog/', LatestBlogAPIview.as_view(),name="LatestBlogAPIview"),
     path('latest-blog/<int:pk>/', LatestBlogAPIview.as_view(),name="LatestBlogAPIview"),


     path('astro-blog/', BlogAstrologerAPIview.as_view(),name="BlogAstrologerAPIview"),
     path('astro-blog/<int:pk>/', BlogAstrologerAPIview.as_view(),name="BlogAstrologerAPIview"),
     

    
]
