import logging
from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from backend.models import Event, EventSeat
from backend.serializers import EventForSerializer, EventSeatSerializer

from .models import Cart

logger = logging.getLogger(__name__)


class CartSerializer(serializers.ModelSerializer):
    event = EventForSerializer(read_only=True)
    event_id = serializers.PrimaryKeyRelatedField(
        queryset=Event.objects.all(), source="event", write_only=True
    )
    seat = EventSeatSerializer(read_only=True)
    seat_id = serializers.PrimaryKeyRelatedField(
        queryset=EventSeat.objects.all(),
        source="seat",
        write_only=True,
        required=False,
        allow_null=True,
    )
    amount = serializers.IntegerField(min_value=1, max_value=999, default=1)

    class Meta:
        model = Cart
        fields = ["id", "user_id", "event", "event_id", "seat", "seat_id", "amount"]
        read_only_fields = ["id", "user_id"]

    def validate_event_id(self, value):
        if value.date < timezone.now():
            logger.warning("Кошик: спроба додати минувшу подію")
            raise serializers.ValidationError("Не можна додавати минувші події в кошик")
        return value

    def validate(self, attrs):
        event = attrs["event"]
        seat = attrs.get("seat")
        amount = attrs.get("amount", 1)

        if event.hall and not seat:
            raise serializers.ValidationError(
                {"seat_id": "Для цієї події потрібно обрати місце у залі"}
            )

        if not event.hall and seat:
            raise serializers.ValidationError(
                {"seat_id": "Для цієї події вибір місць недоступний"}
            )

        if seat:
            if seat.event_id != event.id:
                raise serializers.ValidationError(
                    {"seat_id": "Обране місце не належить до цієї події"}
                )
            if amount != 1:
                raise serializers.ValidationError(
                    {
                        "amount": "Для конкретного місця кількість квитків має дорівнювати 1"
                    }
                )

        return attrs

    def create(self, data):
        user = data["user"]
        event = data["event"]
        seat = data.get("seat")
        amount = data.get("amount", 1)

        if seat:
            with transaction.atomic():
                locked_seat = EventSeat.objects.select_for_update().get(pk=seat.pk)
                if not locked_seat.is_available():
                    logger.warning(f"Кошик: місце id={locked_seat.id} вже недоступне")
                    raise serializers.ValidationError(
                        {"seat_id": "Це місце вже зайняте або заброньоване"}
                    )

                Cart.objects.filter(seat=locked_seat).delete()

                locked_seat.status = EventSeat.Status.RESERVED
                locked_seat.reserved_by = user
                locked_seat.reserved_until = timezone.now() + timedelta(minutes=15)
                locked_seat.save(
                    update_fields=["status", "reserved_by", "reserved_until"]
                )

                return Cart.objects.create(
                    user=user,
                    event=event,
                    seat=locked_seat,
                    amount=1,
                )

        cart_item, created = Cart.objects.get_or_create(
            user=user,
            event=event,
            seat=None,
            defaults={"amount": amount},
        )

        if not created:
            new_amount = cart_item.amount + amount
            if new_amount > 999:
                logger.warning("Кошик: перевищено ліміт квитків")
                raise serializers.ValidationError(
                    {"amount": "Максимальні кількість квитків на одну подію - 999"}
                )
            cart_item.amount = new_amount
            cart_item.save()
        return cart_item
