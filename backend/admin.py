from django.contrib import admin

from .models import Artist, Category, Event, EventSeat, Hall, Seat, Venue

# Register your models here.

admin.site.register(Category)
admin.site.register(Artist)
admin.site.register(Venue)
admin.site.register(Hall)
admin.site.register(Seat)
admin.site.register(Event)
admin.site.register(EventSeat)
