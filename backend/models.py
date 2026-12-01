from decimal import Decimal

from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Artist(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Venue(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    city = models.CharField(max_length=100)
    address = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.name} ({self.city})"


class Hall(models.Model):
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name="halls")
    name = models.CharField(max_length=100)
    width = models.PositiveIntegerField(default=800)
    height = models.PositiveIntegerField(default=520)
    stage_label = models.CharField(max_length=50, default="СЦЕНА")

    def __str__(self):
        return f"{self.venue.name} - {self.name}"


class Seat(models.Model):
    class Category(models.TextChoices):
        STANDARD = "standard", "Standard"
        VIP = "vip", "VIP"
        WHEELCHAIR = "wheelchair", "Інклюзивне"

    hall = models.ForeignKey(Hall, on_delete=models.CASCADE, related_name="seats")
    sector = models.CharField(max_length=50, blank=True, default="")
    row = models.PositiveIntegerField()
    number = models.PositiveIntegerField()
    x = models.PositiveIntegerField(help_text="Координата X")
    y = models.PositiveIntegerField(help_text="Координата Y")
    category = models.CharField(
        max_length=20, choices=Category.choices, default=Category.STANDARD
    )

    class Meta:
        ordering = ["row", "number"]
        constraints = [
            models.UniqueConstraint(
                fields=["hall", "sector", "row", "number"],
                name="unique_seat_in_hall",
            )
        ]

    def __str__(self):
        prefix = f"{self.sector}: " if self.sector else ""
        return f"{prefix}Ряд {self.row}, Місце {self.number} ({self.get_category_display()})"

    def calculate_price(self, base_price):
        price = Decimal(str(base_price))
        if self.category == self.Category.VIP:
            return round(price * Decimal("1.30"), 2)
        if self.category == self.Category.WHEELCHAIR:
            return round(price * Decimal("0.80"), 2)
        return round(price, 2)


class Event(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(1), MaxValueValidator(99999)],
    )
    date = models.DateTimeField()
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="events"
    )
    artist = models.ForeignKey(Artist, on_delete=models.PROTECT, related_name="events")
    venue = models.ForeignKey(Venue, on_delete=models.PROTECT, related_name="events")
    hall = models.ForeignKey(
        Hall,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="events",
    )

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.hall and not self.event_seats.exists():
            event_seats = []
            for seat in self.hall.seats.all():
                event_seats.append(
                    EventSeat(
                        event=self,
                        seat=seat,
                        price=seat.calculate_price(self.price),
                        status=EventSeat.Status.AVAILABLE,
                    )
                )
            if event_seats:
                EventSeat.objects.bulk_create(event_seats)


class EventSeat(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Вільно"
        RESERVED = "RESERVED", "Заброньовано"
        SOLD = "SOLD", "Продано"

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="event_seats"
    )
    seat = models.ForeignKey(
        Seat, on_delete=models.PROTECT, related_name="event_instances"
    )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.AVAILABLE
    )
    reserved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reserved_seats",
    )
    reserved_until = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["seat__row", "seat__number"]
        constraints = [
            models.UniqueConstraint(
                fields=["event", "seat"],
                name="unique_event_seat",
            )
        ]

    def __str__(self):
        return f"{self.event.title} | {self.seat} [{self.status}]"

    def is_available(self):
        if self.status == self.Status.SOLD:
            return False
        if self.status == self.Status.AVAILABLE:
            return True
        if self.status == self.Status.RESERVED:
            if self.reserved_until and self.reserved_until < timezone.now():
                return True
            return False
        return False
