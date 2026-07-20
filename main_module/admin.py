from django.contrib import admin

from main_module.models import User,Seat, Reservation , Row

# Register your models here.
class UserAdmin(admin.ModelAdmin):
    list_filter = ['is_superuser' , 'is_staff' , 'is_active']

class SeatAdmin(admin.ModelAdmin):
    list_display = [ '__str__', 'is_active']
    list_editable = ['is_active']
    list_filter = ['is_active']

class ReservationAdmin(admin.ModelAdmin):
    list_display = [ 'user','seat','date','timeSlot','status']
    list_filter = ['user','date','timeSlot','status','seat']

admin.site.register(User , UserAdmin)
admin.site.register(Row)
admin.site.register(Seat , SeatAdmin)
admin.site.register(Reservation , ReservationAdmin)