from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from .forms import LoginForm,AdminSignupForm,StudentSignupForm,ForgotPasswordForm,ResetPasswordForm,AdminForgotPasswordForm
from .models import User
import random
from django.utils import timezone
from django.contrib import messages


# Create your views here.
def index(request):
    return render(request , 'main_module/index.html')

def site_header_component(request):
    return render(request, 'shared/header_component.html' , {})

def site_footer_component(request):
    return render(request, 'shared/footer_component.html' , {})


def user_login(request):

    form = LoginForm(request.POST or None)
    active_role = request.POST.get("active_role", "student")
    if request.method == "POST":

        if form.is_valid():

            student_id = form.cleaned_data.get("studentId")
            admin_username = form.cleaned_data.get("adminId")
            password = form.cleaned_data.get("password")

            user = None
            student = None

            # =========================
            # ورود دانشجو
            # =========================
            if student_id and not admin_username:

                    student = User.objects.filter(student_id=student_id).first()
                    
                    if student:
                      user = authenticate(
                        request,
                        username=student.username,
                        password=password
                    )
            
            
            # =========================
            # ورود ادمین
            # =========================
            elif admin_username and not student_id:
                
                active_role = "admin"
            
                admin = User.objects.filter(
                    username=admin_username
                ).first()
                
                if admin is None:
                    
                    form.add_error(
                         "adminId",
                         "نام کاربری وارد شده وجود ندارد"
                    )
                         
                elif not admin.is_active or not admin.is_staff:

                        form.add_error(
                            None,
                            "حساب کاربری شما هنوز توسط مدیر سیستم تایید نشده است. پس از تایید، امکان ورود به سامانه برای شما فعال خواهد شد."    
                        )
                        
                else:
                    user = authenticate(
                        request,
                         username=admin_username,
                         password=password
                    )
    
            # =========================
            # ورود موفق
            # =========================
            if user is not None:
                login(request, user)
                return redirect("index")
            
            # اگر دانشجو پیدا نشد
            if student_id and not admin_username and student is None:
                form.add_error(
                   "studentId",
                   "دانشجویی با این شماره دانشجویی یافت نشد"
                )
                    
            # اگر دانشجو وجود داشت ولی رمز اشتباه بود
            elif (
                student_id
                and not admin_username
                and student is not None
                and user is None
            ):
                form.add_error(
                    "password",
                    "رمز عبور اشتباه است"
                )
                
                
            # اگر ادمین تایید شده بود ولی رمز عبور اشتباه بود
            elif (
                admin_username
                and not student_id
                and admin is not None
                and admin.is_active
                and user is None     
            ):
                 form.add_error(
                     "password",
                     "رمز عبور اشتباه است"
                 )
                


    return render(
        request,
        "main_module/login.html",
        {
            "form": form,
            "active_role": active_role
        }
    )

# ==========================
# انتخاب نقش ثبت نام
# ==========================

def choose_role(request):

    return render(
        request,
        "main_module/signup-page.html"
    )
    
# ==========================
# ثبت نام مشترک
# ==========================

def signup_common(request, form_class, is_admin, template):

    form = form_class(request.POST or None)

    if request.method == "POST":

        if form.is_valid():

            fullname = form.cleaned_data["fullname"]
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]

            # ======================
            # ثبت نام ادمین
            # ======================

            if is_admin:

                personnel_id = form.cleaned_data["personnel_id"]

                user = User.objects.create_user(
                    username=personnel_id,
                    email=email,
                    password=password
                )

            # ======================
            # ثبت نام دانشجو
            # ======================

            else:

                student_id = form.cleaned_data["student_id"]

                user = User.objects.create_user(
                    username=str(student_id),
                    email=email,
                    password=password
                )

                user.student_id = student_id

            user.first_name = fullname
            user.fullname = fullname
            
            
            # تنظیم دسترسی‌ها
            
            if is_admin:
                # ادمین ثبت نامی هنوز تایید نشده
                user.is_active = False
                user.is_staff = False
            else:
                # دانشجو فعال است ولی دسترسی مدیریتی ندارد
                user.is_active = True
                user.is_staff = False
                
            user.save()

            # فقط دانشجو بعد از ثبت نام وارد شود
            if not is_admin:
                login(request, user)
                return redirect("index")
            
            # ادمین بعد از ثبت نام باید توسط مدیریت سیستم تایید شود
            messages.success(
                request,
                "ثبت‌نام شما با موفقیت انجام شد. حساب کاربری شما پس از تایید مدیر سیستم فعال خواهد شد و سپس می‌توانید وارد سامانه شوید"
            )

            return redirect("login")

    return render(
        request,
        template,
        {
            "form": form
        }
    )

# ==========================
# ثبت نام ادمین
# ==========================

def signup_admin(request):

    return signup_common(
        request,
        AdminSignupForm,
        True,
        "main_module/signup-page-admin.html"
    )
       
# ثبت نام دانشجو
def signup_student(request):

    return signup_common(
        request,
        StudentSignupForm,
        False,
        "main_module/signup-page-student.html"
    )
     
# ==========================
# فراموشی رمز عبور (مشترک)
# ==========================

def forgot_password_common(request, form_class, is_admin):

    form = form_class(request.POST or None)

    if request.method == "POST":

        if form.is_valid():

            identifier = (
                form.cleaned_data["username"]
                if is_admin
                else form.cleaned_data["student_id"]
            )
            phone_number = form.cleaned_data["phone_number"]

            # تولید کد ۶ رقمی
            code = str(random.randint(100000, 999999))

            # ذخیره موقت در Session
            request.session["reset_code"] = code
            request.session["reset_identifier"] = identifier
            request.session["reset_phone"] = phone_number
            request.session["otp_created"] = timezone.now().timestamp()
            request.session["reset_is_admin"] = is_admin

            print(f"Verification Code: {code}")

            return redirect("reset_password")

    return render(
        request,
        "main_module/ForgotPass.html",
        {
            "form": form,
            "is_admin":is_admin    
        } 
    )


def forgot_password(request):
    return forgot_password_common(
        request,
        ForgotPasswordForm,
        False
    )


def admin_forgot_password(request):
    return forgot_password_common(
        request,
        AdminForgotPasswordForm,
        True
    )


# ==========================
# تایید کد و تغییر رمز
# ==========================

def reset_password(request):

    if (
        "reset_identifier" not in request.session
         or "reset_code" not in request.session
         or "otp_created" not in request.session
    ):
        return redirect("forgot_password")

    form = ResetPasswordForm(request.POST or None)

    if request.method == "POST":

        if form.is_valid():

            code = form.cleaned_data["verification_code"]
            password = form.cleaned_data["password"]

            saved_code = request.session.get("reset_code")
            identifier = request.session.get("reset_identifier")
            is_admin_reset = request.session.get("reset_is_admin", False)
            created = request.session.get("otp_created")

            if created and timezone.now().timestamp() - created > 180:
                form.add_error(
                    "verification_code",
                    "کد تایید منقضی شده است"
                )

            elif code != saved_code:

                form.add_error(
                    "verification_code",
                    "کد تایید اشتباه است"
                )

            else:

                if is_admin_reset:
                    user = User.objects.filter(username=identifier).first()
                else:
                    user = User.objects.filter(student_id=identifier).first()

                if user:

                    user.set_password(password)
                    user.save()

                    request.session["password_reset_success"] = True

                    request.session.pop("reset_code", None)
                    request.session.pop("reset_identifier", None)
                    request.session.pop("reset_phone", None)
                    request.session.pop("otp_created", None)
                    request.session.pop("reset_is_admin", None)

                    return redirect("password_reset_success")

                else:
                    form.add_error(None, "کاربر یافت نشد")

    phone = request.session.get("reset_phone", "")

    masked_phone = ""

    if len(phone) == 11:
        masked_phone = phone[:4] + "****" + phone[-2:]

    return render(
        request,
        "main_module/verify-identity.html",
        {
            "form": form,
            "masked_phone": masked_phone,
        }
    )


def password_reset_success(request):

    success = request.session.get(
        "password_reset_success"
    )

    if not success:
        return redirect("login")

    request.session.pop(
        "password_reset_success",
        None
    )

    return render(
        request,
        "main_module/password-reset-success.html"
    )
    
    
# ==========================
# خروج از حساب کاربری
# ==========================

def user_logout(request):
    logout(request)
    return redirect("login")