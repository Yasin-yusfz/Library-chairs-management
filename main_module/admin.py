from django.contrib import admin

from main_module.models import User,Seat, Reservation , Row

# Register your models here.
class UserAdmin(admin.ModelAdmin):
    list_filter = ['is_superuser' , 'is_staff' , 'is_active']

admin.site.register(User , UserAdmin)
admin.site.register(Row)
admin.site.register(Seat)
admin.site.register(Reservation)