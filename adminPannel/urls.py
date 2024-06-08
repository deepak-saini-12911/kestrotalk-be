from django.urls import path,include
from .astrologer import *
from .blogs import *
from .pooja import *
from .overview import *


urlpatterns = [
     path('astrologer-profile/', AstrologerProfileAdminApiview.as_view(),name="AstrologerProfileAdminApiview"),
     path('astrologer-profile/<int:pk>/', AstrologerProfileAdminApiview.as_view(),name="AstrologerProfileAdminApiview"),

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



  
]
