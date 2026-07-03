from django.urls import path
from . import views

urlpatterns =[
    path('',views.index,name='index'),
    
    # Login
    path('login/', views.user_login, name='login'),
]
