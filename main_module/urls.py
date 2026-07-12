# from django.urls import path
# from . import views
#
# urlpatterns =[
#     path('',views.index,name='index'),
#     path('reservation-page/',views.reservation_page,name='reservation_page'),
# ]

from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('reservation-page/', views.reservation_page, name='reservation_page'),]
