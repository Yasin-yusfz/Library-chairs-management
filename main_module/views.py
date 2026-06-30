from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login

# Create your views here.
def index(request):
    return render(request , 'main_module/index.html')

def site_header_component(request):
    return render(request, 'shared/header_component.html' , {})

def site_footer_component(request):
    return render(request, 'shared/footer_component.html' , {})


def user_login(request):
    if request.method == "POST":

        student_id = request.POST.get('studentId')
        admin_username = request.POST.get('adminId')
        password = request.POST.get('password')

        # تشخیص نوع لاگین
        if student_id:
            username = str(student_id)
        else:
            username = admin_username

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('index')

        return render(request, 'main_module/login.html', {
            'error': 'اطلاعات ورود اشتباه است'
        })

    return render(request, 'main_module/login.html')