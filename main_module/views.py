from django.shortcuts import render

# Create your views here.
def index(request):
    return render(request , 'main_module/index.html')

def site_header_component(request):
    return render(request, 'shared/header_component.html' , {})

def site_footer_component(request):
    return render(request, 'shared/footer_component.html' , {})


def reservation_page(request):
    return render(request , 'main_module/reservation-page.html',{})