from django.urls import path,include
from .views import *
from .filters_views import *

urlpatterns = [
     path('astrologer-profile/', AstrologerProfileApiview.as_view(),name="AstrologerProfileApiview"),
     path('astrologer-profile/<int:pk>/', AstrologerProfileApiview.as_view(),name="AstrologerProfileApiview"),

     path('astrologer-particular/', AstrologerParticularProfileApiview.as_view(),name="AstrologerParticularProfileApiview"),  # for the astrologer
     path('astrologer-particular/<int:pk>/', AstrologerParticularProfileApiview.as_view(),name="AstrologerParticularProfileApiview"),  # for the astrologer
     
     path('reviews/', ReviewsApiview.as_view(),name="ReviewsApiview"),
     path('reviews/<int:pk>/', ReviewsApiview.as_view(),name="ReviewsApiview"),
     path('reviews/filter/', ReviewsAstrologerApiview.as_view(),name="ReviewsAstrologerApiview"),

     path('reviews/filter/<int:pk>/', ReviewsAstrologerApiview.as_view(),name="ReviewsAstrologerApiview"),

     path('reviews/personal/', ReviewsPersonalAstrologerApiview.as_view(),name="ReviewsPersonalAstrologerApiview"),

     path('astro-follow/', FollowAstrologerApiview.as_view(),name="FollowAstrologerApiview"),
     path('astro-follow/<int:pk>/', FollowAstrologerApiview.as_view(),name="FollowAstrologerApiview"),
     path('astro-unfollow/', UnFollowUserAPI.as_view(),name="UnFollowUserAPI"),

     path('user-follow/', FollowAstrologerUserApiview.as_view(),name="FollowAstrologerUserApiview"),
     path('user-follow/<int:pk>/', FollowAstrologerUserApiview.as_view(),name="FollowAstrologerUserApiview"),

     path('category/', CategoryProfileApiview.as_view(),name="CategoryProfileApiview"),
     path('category/<int:pk>/', CategoryProfileApiview.as_view(),name="CategoryProfileApiview"),

     path('filter-astrologer/', AstrologerProfileFilterGeneric.as_view(),name="AstrologerProfileFilterGeneric"),
     path('fiter-astrologer/<int:pk>/', AstrologerProfileFilterGeneric.as_view(),name="AstrologerProfileFilterGeneric"),

     path('top-astrologer/', TopAstrologerApiview.as_view(),name="TopAstrologerApiview"),
     path('top-astrologer/<int:pk>/', TopAstrologerApiview.as_view(),name="TopAstrologerApiview"),

     path('astro-perfomance/', AstrologerPerformance.as_view(), name="AstrologerPerformance"),
 
     path('top-astrologer-price/', TopAstrologerPriceApiview.as_view(),name="TopAstrologerPriceApiview"),
     path('top-astrologer-price/<int:pk>/', TopAstrologerPriceApiview.as_view(),name="TopAstrologerPriceApiview"),
    
]
