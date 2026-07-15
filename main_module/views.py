from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from .forms import LoginForm, AdminSignupForm,StudentSignupForm, ForgotPasswordForm,ResetPasswordForm
from .models import User
import random
from django.utils import timezone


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
                
            # اگر ادمین پیدا نشد
            elif admin_username and not student_id:
                admin = User.objects.filter(username=admin_username).first()

                if admin is None:
                    form.add_error(
                       "adminId",
                       "نام کاربری وارد شده وجود ندارد"
                    )
                else:
                    form.add_error(
                       "password",
                       "رمز عبور اشتباه است"
                    )
                    
            # اگر دانشجو وجود داشت ولی رمز اشتباه بود
            elif student_id and not admin_username:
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
            user.is_staff = is_admin

            user.save()

            login(request, user)

            return redirect("index")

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
# درخواست بازیابی رمز عبور
# ==========================

def forgot_password(request):

    form = ForgotPasswordForm(request.POST or None)

    if request.method == "POST":

        if form.is_valid():

            student_id = form.cleaned_data["student_id"]
            phone_number = form.cleaned_data["phone_number"]
            

            # تولید کد ۶ رقمی
            code = str(random.randint(100000, 999999))

            # ذخیره موقت در Session
            request.session["reset_code"] = code
            request.session["reset_student_id"] = student_id
            request.session["reset_phone"] = phone_number
            request.session["otp_created"] = timezone.now().timestamp()
            
            print(f"Verification Code: {code}")
        

            return redirect("reset_password")

    return render(
        request,
        "main_module/ForgotPass.html",
        {
            "form": form
        }
    )
    
       
# ==========================
# تایید کد و تغییر رمز
# ==========================

def reset_password(request):
    
    if (
        "reset_student_id" not in request.session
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
            student_id = request.session.get("reset_student_id")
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

                user = User.objects.filter(
                    student_id=student_id
                ).first()


                if user:

                    user.set_password(password)
                    user.save()
                    
                    request.session["password_reset_success"] = True
                
                    request.session.pop("reset_code",None)
                    request.session.pop("reset_student_id",None)
                    request.session.pop("reset_phone",None)
                    request.session.pop("otp_created",None)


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