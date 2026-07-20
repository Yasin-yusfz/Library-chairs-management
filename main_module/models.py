from django.contrib.auth.models import  AbstractUser
from django.db import models
from django.http import HttpResponse


# Create your models here.

class User(AbstractUser):
    fullname = models.CharField(max_length=100 , verbose_name='نام و نام خانوادگی')
    student_id = models.IntegerField(verbose_name='کد دانشجویی' , unique=True , null=True , blank=True )
    email = models.EmailField(verbose_name='ایمیل' , unique=True)
    def __str__(self):
        return f'{self.fullname} , {self.student_id}'

    class Meta:
        verbose_name = 'کاربر'
        verbose_name_plural = 'کاربران'



class Row(models.Model):
    name = models.CharField(max_length=2 , verbose_name='نام ردیف')
    def __str__(self):
        return f'{self.name}'

    class Meta:
        verbose_name = 'ردیف'
        verbose_name_plural = 'ردیف ها'



class Seat(models.Model):
    number = models.IntegerField(verbose_name='شماره صندلی')
    row = models.ForeignKey(Row , on_delete=models.CASCADE , related_name='seats' , verbose_name='ردیف')
    is_active = models.BooleanField(default=True ,verbose_name='در دسترس میباشد/نمیباشد')

    def __str__(self):
        return f'{self.row}{self.number}'

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['row' , "number"], name='unique_seat_per_row'),
        ]

        verbose_name = 'صندلی'
        verbose_name_plural = 'صندلی ها'




class Reservation(models.Model):
    TimeSlots = {
        "8-10" : (8 , 10),
        "10-12": (10 , 12),
        "12-14": (12 , 14),
        "14-16": (14 , 16),
        "16-18": (16 , 18),
        "18-20": (18 , 20),
        "20-22": (20 , 22),
    }
    # با این خط کد، کلیدهای دیکشنری را به فرمت استاندارد جنگو تبدیل می‌کنیم:
    DJANGO_CHOICES = [(key, key) for key in TimeSlots.keys()]

    Status = [
        ("A" , "Active"),
        ("U" , "In Use"),
        ("C" , "Cancelled"),
        ("F" , "Finished"),
    ]


    user = models.ForeignKey(User , on_delete=models.CASCADE , verbose_name= 'دانشجو رزرو کننده' , related_name='reservations')
    seat = models.ForeignKey(Seat , on_delete=models.CASCADE , verbose_name= 'صندلی رزرو شده' , related_name='reservations')
    date = models.DateField(verbose_name='تاریخ')
    timeSlot = models.CharField(choices=DJANGO_CHOICES , max_length=5 , verbose_name='زمان رزرو')
    created_at = models.DateTimeField(auto_now_add=True,verbose_name='ایجاد شده در')
    status = models.CharField(max_length=1 , choices=Status ,default="A", verbose_name='وضعیت رزرو')

    def __str__(self):
        return f'{self.user} - {self.seat}'

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['seat' , "date" , "timeSlot"], name='unique_seat_reservation'),
            models.UniqueConstraint(fields=['user' ,'date', "timeSlot"], name='unique_user_reservation'),
        ]

        verbose_name = 'رزرو'
        verbose_name_plural = 'رزرو ها'