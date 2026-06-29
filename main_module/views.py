from django.shortcuts import render
from . import models
from .models import Reservation, Seat, Row


# Create your views here.
def index(request):
    return render(request , 'main_module/index.html' , {})

def site_header_component(request):
    return render(request, 'shared/header_component.html' , {})

def site_footer_component(request):
    return render(request, 'shared/footer_component.html' , {})


def reservation_page(request):
    

    seats = Seat.objects.all()
    rows = Row.objects.all()

    context = {
        'seats':seats ,
        'rows':rows
    }

    return render(request , 'main_module/reservation-page.html', context)