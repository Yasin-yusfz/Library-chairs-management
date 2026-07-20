from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),

    path('myreservations/', views.myreservations, name='myreservations'),
    path('reservation-page/', views.reservation_page, name='reservation_page'),

    # Login
    path('login/', views.user_login, name='login'),
    # logout
    path('logout/', views.user_logout, name='logout'),

    # صفحه انتخاب نقش ثبت نام
    path('signup/', views.choose_role, name='signup'),

    # ثبت نام ادمین
    path('signup/admin/', views.signup_admin, name='signup_admin'),

    # ثبت نام دانشجو
    path('signup/student/', views.signup_student, name='signup_student'),

    # فراموشی رمز عبور
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('staff/forgot-password/', views.admin_forgot_password, name='admin_forgot_password'),
    path('reset-password/', views.reset_password, name='reset_password'),
    path('password-reset-success/', views.password_reset_success, name='password_reset_success'),
]
