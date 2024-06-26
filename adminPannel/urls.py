from django.urls import path,include
from .astrologer import *
from .blogs import *
from .pooja import *
from .overview import *
from .astrologerReviews import *
from .userchats import *
from .topastrloger import *
from .demographic import *


urlpatterns = [
     path('astrologer-profile/', AstrologerProfileAdminApiview.as_view(),name="AstrologerProfileAdminApiview"),
     path('astrologer-profile/<int:id>/', AstrologerProfileUpdateAPIView.as_view(),name="AstrologerProfileUpdateAPIView"),

     path('blog/', BlogAPIview.as_view(),name="BlogAPIview"),
     path('blog/<int:pk>/', BlogAPIview.as_view(),name="BlogAPIview"),

     path('pooja/<int:pk>/', BookPoojaAPIview.as_view(),name="BookPoojaAPIview"),
     path('pooja/', BookPoojaAPIview.as_view(),name="BookPoojaAPIview"),

     path('total-user/', TotalNumberOfuser.as_view(),name="TotalNumberOfuser"),
     path('total-astrologer/', TotalNumberOfAstrloger.as_view(),name="TotalNumberOfAstrloger"),
     path('total-calls/', TotalNumberOfCalls.as_view(),name="TotalNumberOfCalls"),
     path('total-chats/', TotalNumberOfChats.as_view(),name="TotalNumberOfChats"),
     path('total-earning/', TotalEarningOfAstrloger.as_view(),name="TotalEarningOfAstrloger"),
     path('total-spending/', TotalSpendingMoneyByUser.as_view(),name="TotalSpendingMoneyByUser"),
     path('total-pooja/', TotalPoojaBooking.as_view(),name="TotalPoojaBooking"),
     # path('pooja/', BookPoojaAPIview.as_view(),name="BookPoojaAPIview"),


     path('review-rating/', ReviewsAstrlogerWiseApiview.as_view(),name="ReviewsAstrlogerWiseApiview"),
     path('message-astrloger/', MessagesByAstrologerApiView.as_view(),name="MessagesByAstrologerApiView"),
     path('unique-sender/', UniqueSendersByAstrologerApiView.as_view(),name="UniqueSendersByAstrologerApiView"),

     path('all-users/', AllUsersAdminApiview.as_view(),name="AllUsersAdminApiview"),
     path('all-users/<int:id>/', AllUsersAdminUpdateAPIView.as_view(),name="AllUsersAdminUpdateAPIView"),


     path('unique-sender-user/', UniqueSendersByUserApiView.as_view(),name="UniqueSendersByUserApiView"),
     path('message-user/', MessagesByUserApiView.as_view(),name="MessagesByUserApiView"),

     path('top-astrloger-price/', TopAstrologerPriceAdminApiview.as_view(),name="TopAstrologerPriceAdminApiview"),
     path('top-astrloger-price/<int:pk>/', TopAstrologerPriceAdminApiview.as_view(),name="TopAstrologerPriceAdminApiview"),

     path('top-astrloger/<int:pk>/', TopAstrologerAdminApiview.as_view(),name="TopAstrologerAdminApiview"),
     path('top-astrloger-post/', TopAstrologerAdminApiview.as_view(),name="TopAstrologerAdminApiview"),

     path('top-astrloger/', TopAstrologerAdminGetFilterApiview.as_view(),name="TopAstrologerAdminGetFilterApiview"),
     path('astrologer-details/',AstrologerDetailsAPIView.as_view(), name="AstrologerDetailsAPIView"),

     path('astrologer-gender/',TotalAgeGenderAstrloger.as_view(), name="TotalAgeGenderAstrloger"),
     path('user-gender/',TotalAgeGenderUser.as_view(), name="TotalAgeGenderUser"),

     path('total-revenue/', TotalRevenue.as_view(), name="TotalRevenue"),
     path('active-user/', ActiveUser.as_view(), name="ActiveUser"),
     path('top-astrologer-month/', TopAstroMonth.as_view(), name="TopAstroMonth"),
     path('growth-rate/', RevenueGrowthRate.as_view(), name="RevenueGrowthRate"),
     path('revenue/', RevenueMonthly.as_view(), name="RevenueMonthly"),
     path('revenue-service/', RevenueService.as_view(), name="RevenueService"),
     path('user-activate/', UserAct.as_view(), name="UserAct"),
     path('usage-duration/', UsageDuration.as_view(), name="UsageDuration"),
     path('astro-preformance/', TopAstrlogerPerformance.as_view(), name="TopAstrlogerPerformance"),
     path('service-popularity/', ServicePopulatrity.as_view(), name="ServicePopulatrity"),
     path('time-based-hourly/', TimeBasedAna.as_view(), name="TimeBasedAna"),
     path('time-based/', TimeBasedAnaDaily.as_view(), name="TimeBasedAna"),
]
