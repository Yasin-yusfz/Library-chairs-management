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
    number = models.CharField(max_length=3,verbose_name='شماره صندلی', unique=True)
    row = models.ForeignKey(Row , on_delete=models.CASCADE , related_name='row' , verbose_name='ردیف')
    is_active = models.BooleanField(verbose_name='در دسترس میباشد/نمیباشد')

    def __str__(self):
        return f'{self.row}{self.number}'

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['row' , "number"], name='unique_seat_per_row'),
        ]

        verbose_name = 'صندلی'
        verbose_name_plural = 'صندلی ها'




class Reservation(models.Model):
    TimeSlots = [
        ("8-10" , "08:00 - 10:00"),
        ("10-12", "10:00 - 12:00"),
        ("12-14", "12:00 - 14:00"),
        ("14-16", "14:00 - 16:00"),
        ("16-18", "16:00 - 18:00"),
        ("18-20", "18:00 - 20:00"),
        ("20-22", "20:00 - 22:00"),
    ]

    Status = [
        ("A" , "Active"),
        ("C" , "Cancelled"),
        ("D" , "Completed"),
    ]


    user = models.ForeignKey(User , on_delete=models.CASCADE , verbose_name= 'دانشجو رزرو کننده' , related_name='user')
    seat = models.ForeignKey(Seat , on_delete=models.CASCADE , verbose_name= 'صندلی رزرو شده' , related_name='seat')
    date = models.DateField(verbose_name='تاریخ')
    timeSlot = models.CharField(choices=TimeSlots , max_length=5 , verbose_name='زمان رزرو')
    created_at = models.DateTimeField(auto_now_add=True,verbose_name='ایجاد شده در')
    status = models.CharField(max_length=1 , choices=Status , verbose_name='وضعیت رزرو')

    def __str__(self):
        return f'{self.user} - {self.seat}'

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['seat' , "date" , "timeSlot"], name='unique_seat_reservation'),
        ]

        verbose_name = 'رزرو'
        verbose_name_plural = 'رزرو ها'