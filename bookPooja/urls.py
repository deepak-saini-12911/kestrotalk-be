from django.urls import path,include
from .views import *

urlpatterns = [
     path('book-pooja/', BookPoojaAPIview.as_view(),name="BookPoojaAPIview"),
     path('book-pooja/<int:pk>/', BookPoojaAPIview.as_view(),name="BookPoojaAPIview"),

     path('astro-pooja/', BookPoojaAstrologerAPIview.as_view(),name="BookPoojaAstrologerAPIview"),
     path('astro-pooja/<int:pk>/', BookPoojaAstrologerAPIview.as_view(),name="BookPoojaAstrologerAPIview"),

     path('join-pooja/', JoinPoojaAPIview.as_view(),name="JoinPoojaAPIview"),
     path('join-pooja/<int:pk>/', JoinPoojaAPIview.as_view(),name="JoinPoojaAPIview"),

    path('remedy/',RemedyAPIview.as_view(), name="RemedyAPIview"),

     

    
]
