from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from .forms import LoginForm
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