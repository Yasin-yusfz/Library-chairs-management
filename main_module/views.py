from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from .forms import LoginForm, AdminSignupForm,StudentSignupForm
from .models import User



# Create your views here.
def index(request):
    return render(request , 'main_module/index.html')

def site_header_component(request):
    return render(request, 'shared/header_component.html' , {})

def site_footer_component(request):
    return render(request, 'shared/footer_component.html' , {})


def user_login(request):

    form = LoginForm(request.POST or None)

    if request.method == "POST":

        if form.is_valid():

            student_id = form.cleaned_data.get("studentId")
            admin_username = form.cleaned_data.get("adminId")
            password = form.cleaned_data.get("password")

            user = None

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

            return render(
                request,
                "main_module/login.html",
                {
                    "form": form,
                    "error": "اطلاعات ورود اشتباه است."
                }
            )

    return render(
        request,
        "main_module/login.html",
        {
            "form": form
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