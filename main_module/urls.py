from django.urls import path
from . import views

urlpatterns =[
    path('',views.index,name='index'),
    
    # Login
    path('login/', views.user_login, name='login'),
    
    # صفحه انتخاب نقش ثبت نام
    path( 'signup/',views.choose_role, name='signup' ),

    # ثبت نام ادمین
    path( 'signup/admin/', views.signup_admin, name='signup_admin'),
    
    path("signup/student/", views.signup_student, name="signup_student"),
    


]

    
