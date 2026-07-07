from django.contrib.auth.decorators import login_required
from django.shortcuts import render ,redirect
from datetime import date ,timedelta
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

@login_required
def reserve_seat(request):
    if request.method == 'POST':
        row_name = request.POST.get('seat_row')
        seat_num = request.POST.get('seat_number')
        time_slot = request.POST.get('time_slot')
        day_type = request.POST.get('day_type')  # دریافت 'today' یا 'tomorrow'

        if not all([row_name, seat_num, time_slot, day_type]):
            return render(request, 'main_module/reservation-page.html', {
                'seats': Seat.objects.all(),
                'rows': Row.objects.all(),
                'error': 'اطلاعات ارسال شده ناقص است.'
            })

        # محاسبه تاریخ دقیق بر اساس انتخاب کاربر
        if day_type == 'tomorrow':
            reservation_date = date.today() + timedelta(days=1)
        else:
            reservation_date = date.today()  # پیش‌فرض امروز

        try:
            seat = Seat.objects.get(number=seat_num, row__name=row_name)

            # بررسی تداخل صندلی در آن تاریخ و ساعت
            is_already_reserved = Reservation.objects.filter(
                seat=seat,
                date=reservation_date,
                timeSlot=time_slot,
                status='A'
            ).exists()

            if is_already_reserved:
                return render(request, 'main_module/reservation-page.html', {
                    'seats': Seat.objects.all(),
                    'rows': Row.objects.all(),
                    'error': f'صندلی {row_name}{seat_num} در این زمان قبلاً رزرو شده است.'
                })

            # بررسی تداخل برای خود کاربر
            user_has_reservation = Reservation.objects.filter(
                user=request.user,
                date=reservation_date,
                timeSlot=time_slot,
                status='A'
            ).exists()

            if user_has_reservation:
                return render(request, 'main_module/reservation-page.html', {
                    'seats': Seat.objects.all(),
                    'rows': Row.objects.all(),
                    'error': 'شما در این بازه زمانی صندلی دیگری را رزرو کرده‌اید.'
                })

            # ثبت رزرو نهایی با تاریخ کاملاً محاسبه شده و داینامیک
            Reservation.objects.create(
                user=request.user,
                seat=seat,
                date=reservation_date,
                timeSlot=time_slot,
                status='A'
            )

            return redirect('reservation_page')

        except Seat.DoesNotExist:
            return render(request, 'main_module/reservation-page.html', {
                'seats': Seat.objects.all(),
                'rows': Row.objects.all(),
                'error': 'صندلی مورد نظر یافت نشد.'
            })

    return redirect('reservation_page')