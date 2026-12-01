from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from backend.models import Event, EventSeat

# Create your models here.


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="cart_items")
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="cart_items"
    )
    seat = models.ForeignKey(
        EventSeat,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="cart_items",
    )
    amount = models.PositiveIntegerField(
        default=1, validators=[MinValueValidator(1), MaxValueValidator(999)]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "event"],
                condition=models.Q(seat__isnull=True),
                name="unique_user_event_cart_no_seat",
            ),
            models.UniqueConstraint(
                fields=["seat"],
                condition=models.Q(seat__isnull=False),
                name="unique_seat_in_any_cart",
            ),
        ]

    def __str__(self):
        if self.seat:
            return f"{self.user} - {self.event} ({self.seat.seat})"
        return f"{self.user} - {self.event} (x{self.amount})"
