from django.urls import path,include
from .views import AstrologerProfileApiview,ReviewsApiview,FollowAstrologerApiview

urlpatterns = [
     path('astrologer-profile/', AstrologerProfileApiview.as_view(),name="AstrologerProfileApiview"),
     path('astrologer-profile/<int:pk>/', AstrologerProfileApiview.as_view(),name="AstrologerProfileApiview"),

     path('reviews/', ReviewsApiview.as_view(),name="ReviewsApiview"),
     path('reviews/<int:pk>/', ReviewsApiview.as_view(),name="ReviewsApiview"),

     path('follow/', FollowAstrologerApiview.as_view(),name="FollowAstrologerApiview"),
     path('follow/<int:pk>/', FollowAstrologerApiview.as_view(),name="FollowAstrologerApiview"),

    
]
