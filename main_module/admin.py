from django.contrib import admin

from main_module.models import User,Seat, Reservation , Row

# Register your models here.
admin.site.register(User)
admin.site.register(Row)
admin.site.register(Seat)
admin.site.register(Reservation)