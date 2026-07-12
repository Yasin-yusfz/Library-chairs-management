from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import render, redirect
from django.utils.dateparse import parse_date
from django.utils import timezone
from datetime import date, timedelta, datetime, time
from .models import Reservation, Seat, Row


# Create your views here.
def index(request):
    return render(request, 'main_module/index.html', {})


def site_header_component(request):
    return render(request, 'shared/header_component.html', {})


def site_footer_component(request):
    return render(request, 'shared/footer_component.html', {})


def update_reservation_statuses():

    now = timezone.localtime()
    today_date = now.date()

    # تغییر وضعیت رزرو هایی که تاریخ ان ها گذشته به finished
    Reservation.objects.filter(
        date__lt=today_date,
        status__in=['A', 'U'],
    ).update(status='F')

    # بررسی رزرو های امروز بر اساس ساعت
    todays_reservations = Reservation.objects.filter(
        date=today_date,
        status__in=['A', 'U'],
    )

    to_in_use = []
    to_finished = []

    for res in todays_reservations:
        start_hour, end_hour = Reservation.TimeSlots[res.timeSlot]
        start_dt = timezone.make_aware(datetime.combine(res.date, time(hour=start_hour)))
        end_dt = timezone.make_aware(datetime.combine(res.date, time(hour=end_hour)))

        if now >= end_dt:
            to_finished.append(res.id)
        elif now >= start_dt and res.status != 'U':
            to_in_use.append(res.id)

    if to_in_use:
        Reservation.objects.filter(id__in=to_in_use).update(status='U')
    if to_finished:
        Reservation.objects.filter(id__in=to_finished).update(status='F')


@login_required
def reservation_page(request):

    if request.method == "POST":
        return _create_reservation(request)

    # وضعیت رزرو هارو چک میکنه
    update_reservation_statuses()

    # بازه زمانی فرستاده شده در قالب متد get رو دخیره میکنه (حالت پبش فرض : 10 - 8)
    time_slot_choices = list(reversed(list(Reservation.TimeSlots.keys())))
    active_time_slot = request.GET.get('time_slot')
    if active_time_slot not in Reservation.TimeSlots:
        active_time_slot = "8-10"

    # روز فرستاده شده در قالب متد get رو دخیره میکنه (حالت پبش فرض : today)
    active_day = request.GET.get('day')
    if active_day not in ('today', 'tomorrow'):
        active_day = 'today'

    today = date.today()
    tomorrow = today + timedelta(days=1)

    #این همون کار Row.object.all رو میکنه اما فقط با 'یک' کوئری زدن به دیتا بیس
    rows = Row.objects.prefetch_related('seats').all()

    # رزرو هایی که روی نحوه نمایش صندلی تاثیر دارند رو میگیریم
    relevant_reservations = Reservation.objects.filter(
        date__in=[today, tomorrow],
        timeSlot=active_time_slot,
        status__in=['A', 'U'],
    ).values('seat_id', 'date', 'status')

    #یه دیکشنری میسازیم که صرفا با ایدی صندلی و تاریخ رزروش به وضعیتش درسترسی داشته باشیم
    status_map = {(r['seat_id'], r['date']): r['status'] for r in relevant_reservations}

    #چک میکنیم که ساعت پایان بازی انتخاب شده از الان گذشته است یا نه
    _slot_start_hour, slot_end_hour = Reservation.TimeSlots[active_time_slot]
    slot_end_today = timezone.make_aware(datetime.combine(today, time(hour=slot_end_hour)))
    today_slot_has_passed = timezone.localtime() >= slot_end_today

    #یه تابع کمکی برای وضعیت نمایش صندلی
    def seat_status(seat, target_date, slot_has_passed=False):
        if not seat.is_active:
            return 'unavailable'
        if slot_has_passed:
            return 'unavailable'
        state = status_map.get((seat.id, target_date))
        if state == 'A':
            return 'reserved'
        if state == 'U':
            return 'using'
        return 'free'

    #روی هر صندلی حلقه میزنیم و برای هر صندلی تو فیلد داینامیک today_status , tomorrow_status اضافه میکنیم تا تعداد هر صندلی در هر وضعیتی رو داشته باشیم
    total_seats = Seat.objects.count()
    stats_today = {'using': 0, 'reserved': 0, 'free': 0}
    stats_tomorrow = {'using': 0, 'reserved': 0, 'free': 0}

    for row in rows:
        for seat in row.seats.all():
            seat.today_status = seat_status(seat, today, today_slot_has_passed)
            seat.tomorrow_status = seat_status(seat, tomorrow)

            if seat.today_status in stats_today:
                stats_today[seat.today_status] += 1
            if seat.tomorrow_status in stats_tomorrow:
                stats_tomorrow[seat.tomorrow_status] += 1

    context = {
        'rows': rows,
        'time_slot_choices': time_slot_choices,
        'active_time_slot': active_time_slot,
        'active_day': active_day,
        'total_seats': total_seats,
        'using_today': stats_today['using'],
        'reserved_today': stats_today['reserved'],
        'free_today': stats_today['free'],
        'using_tomorrow': stats_tomorrow['using'],
        'reserved_tomorrow': stats_tomorrow['reserved'],
        'free_tomorrow': stats_tomorrow['free'],
    }

    return render(request, 'main_module/reservation-page.html', context)


def _create_reservation(request):

    row_name = request.POST.get('seat_row', '').strip()
    seat_number = request.POST.get('seat_number', '').strip()
    reservation_date_str = request.POST.get('reservation_date', '').strip()
    time_slot = request.POST.get('time_slot', '').strip()

    # ۱. اعتبارسنجی اولیه‌ی وجود مقادیر
    if not all([row_name, seat_number, reservation_date_str, time_slot]):
        messages.error(request, 'اطلاعات رزرو ناقص است. لطفاً دوباره یک صندلی انتخاب کنید.')
        return redirect('reservation_page')

    if time_slot not in Reservation.TimeSlots:
        messages.error(request, 'بازه زمانی انتخاب‌شده معتبر نیست.')
        return redirect('reservation_page')

    if not seat_number.isdigit():
        messages.error(request, 'شماره صندلی نامعتبر است.')
        return redirect('reservation_page')

    # ۲. اعتبارسنجی تاریخ
    reservation_date = parse_date(reservation_date_str)
    if reservation_date is None:
        messages.error(request, 'تاریخ رزرو معتبر نیست.')
        return redirect('reservation_page')

    if reservation_date < date.today():
        messages.error(request, 'امکان رزرو برای تاریخ گذشته وجود ندارد.')
        return redirect('reservation_page')

    if reservation_date > date.today() + timedelta(days=1):
        messages.error(request, 'در حال حاضر فقط رزرو برای امروز و فردا امکان‌پذیر است.')
        return redirect('reservation_page')

    #چک میکنه اگه رزرو برای امروزه تایم اسلات مورد نظر کاملا تمام نشده باشد
    if reservation_date == date.today():
        _start_hour, end_hour = Reservation.TimeSlots[time_slot]
        slot_end = timezone.make_aware(datetime.combine(reservation_date, time(hour=end_hour)))
        if timezone.localtime() >= slot_end:
            messages.error(request, 'این بازه زمانی برای امروز گذشته است. لطفاً بازه دیگری انتخاب کنید.')
            return redirect('reservation_page')

    # ۳. پیدا کردن صندلی
    try:
        seat = Seat.objects.get(row__name=row_name, number=seat_number, is_active=True)
    except Seat.DoesNotExist:
        messages.error(request, 'صندلی انتخاب‌شده یافت نشد یا غیرفعال است.')
        return redirect('reservation_page')

    # ۴. جلوگیری از رزرو دوباره همان کاربر در همان بازه زمانی
    already_booked_by_user = Reservation.objects.filter(
        user=request.user,
        date=reservation_date,
        timeSlot=time_slot,
    ).exclude(status='C').exists()
    if already_booked_by_user:
        messages.error(request, 'شما قبلاً یک صندلی برای همین تاریخ و بازه زمانی رزرو کرده‌اید.')
        return redirect('reservation_page')

    # ۵. جلوگیری از رزرو صندلی‌ای که قبلاً گرفته شده
    seat_already_taken = Reservation.objects.filter(
        seat=seat,
        date=reservation_date,
        timeSlot=time_slot,
    ).exclude(status='C').exists()
    if seat_already_taken:
        messages.error(request, 'این صندلی برای بازه زمانی انتخاب‌شده قبلاً رزرو شده است.')
        return redirect('reservation_page')

    # ۶. تعیین وضعیت اولیه رزرو
    initial_status = 'A'
    if reservation_date == date.today():
        start_hour, end_hour = Reservation.TimeSlots[time_slot]
        slot_start = timezone.make_aware(datetime.combine(reservation_date, time(hour=start_hour)))
        slot_end = timezone.make_aware(datetime.combine(reservation_date, time(hour=end_hour)))
        now = timezone.localtime()
        if slot_start <= now < slot_end:
            initial_status = 'U'

    # ۷. ثبت رزرو
    try:
        #این تابع به این صورت عمل میکنه که یا کل عملیات رو انجام بده یا هیچی
        with transaction.atomic():
            Reservation.objects.create(
                user=request.user,
                seat=seat,
                date=reservation_date,
                timeSlot=time_slot,
                status=initial_status,
            )
    except IntegrityError:
        messages.error(request, 'این صندلی همزمان توسط شخص دیگری رزرو شد. لطفاً صندلی دیگری انتخاب کنید.')
        return redirect('reservation_page')

    day_label = 'امروز' if reservation_date == date.today() else 'فردا'
    messages.success(
        request,
        f'صندلی {seat} با موفقیت برای {day_label} در بازه {time_slot} رزرو شد.'
    )
    return redirect('reservation_page')