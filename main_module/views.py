from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from .forms import LoginForm, SignupForm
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

def signup_common(request, is_admin, template):


    form = SignupForm(
        request.POST or None
    )


    if request.method == "POST":

        if form.is_valid():

            fullname = form.cleaned_data["fullname"]

            personnel_id = form.cleaned_data["personnel_id"]

            email = form.cleaned_data["email"]

            password = form.cleaned_data["password"]

            user = User.objects.create_user(

                username=personnel_id,

                email=email,

                password=password

            )

            user.first_name = fullname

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

        is_admin=True,

        template="main_module/signup-page-admin.html"

    )
    
    

def signup_student(request):
      return render(
        request,
       "main_module/signup-page-student.html"
    )