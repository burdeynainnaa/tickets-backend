import logging
import uuid
from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from backend.models import EventSeat
from cart.models import Cart
from tickets.models import Ticket
from tickets.services import send_order_tickets_email

from .models import Order, OrderItem
from .serializers import OrderSerializer

logger = logging.getLogger(__name__)


class OrderList(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Переглянути історію замовлень авторизованого користувача",
        responses={200: OrderSerializer(many=True)},
    )
    def get(self, request):
        logger.debug(f"Користувач id={request.user.id} запитує історію замовлень")
        orders = Order.objects.filter(user=request.user).prefetch_related(
            "items__event", "items__seat", "items__seat__seat"
        )
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        summary="Створити замовлення на основі кошика",
        request=None,
        responses={201: OrderSerializer, 400: dict},
    )
    def post(self, request):
        cart_items = list(
            Cart.objects.filter(user=request.user).select_related(
                "event", "seat", "seat__seat"
            )
        )
        if not cart_items:
            logger.warning(
                f"Користувач id={request.user.id} намагався оформити замовлення з порожнім кошиком"
            )
            return Response(
                {
                    "error": "Кошик порожній. Додайте квитки перед оформленням замовлення."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        now = timezone.now()
        for item in cart_items:
            if item.event.date < now:
                logger.warning(
                    f"Користувач id={request.user.id} має минулу подію id={item.event.id} у кошику"
                )
                return Response(
                    {
                        "error": f"Подія «{item.event.title}» вже минула. Видаліть її з кошика."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        with transaction.atomic():
            seat_ids = [item.seat_id for item in cart_items if item.seat_id]
            locked_seats = {}
            if seat_ids:
                for event_seat in EventSeat.objects.select_for_update().filter(
                    id__in=seat_ids
                ):
                    locked_seats[event_seat.id] = event_seat

            for item in cart_items:
                if not item.seat_id:
                    continue

                locked_seat = locked_seats[item.seat_id]
                is_sold = locked_seat.status == EventSeat.Status.SOLD
                is_reserved_by_other = (
                    locked_seat.status == EventSeat.Status.RESERVED
                    and locked_seat.reserved_by_id != request.user.id
                    and (
                        locked_seat.reserved_until is None
                        or locked_seat.reserved_until > now
                    )
                )
                if is_sold or is_reserved_by_other:
                    return Response(
                        {
                            "error": f"Місце ({locked_seat.seat}) вже недоступне для покупки."
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            total_price = Decimal("0.00")
            for item in cart_items:
                if item.seat_id:
                    unit_price = locked_seats[item.seat_id].price
                else:
                    unit_price = item.event.price
                total_price += unit_price * item.amount

            order = Order.objects.create(
                user=request.user,
                total_price=total_price,
            )

            order_items = []
            for item in cart_items:
                if item.seat_id:
                    locked_seat = locked_seats[item.seat_id]
                    locked_seat.status = EventSeat.Status.SOLD
                    locked_seat.reserved_by = request.user
                    locked_seat.reserved_until = None
                    locked_seat.save(
                        update_fields=["status", "reserved_by", "reserved_until"]
                    )
                    unit_price = locked_seat.price
                else:
                    unit_price = item.event.price

                order_items.append(
                    OrderItem(
                        order=order,
                        event=item.event,
                        seat=item.seat,
                        amount=item.amount,
                        price=unit_price,
                    )
                )

            OrderItem.objects.bulk_create(order_items)

            tickets = [
                Ticket(
                    order=order,
                    event=item.event,
                    seat=item.seat,
                    user=request.user,
                    qr_token=uuid.uuid4().hex,
                )
                for item in cart_items
                for i in range(item.amount)
            ]
            Ticket.objects.bulk_create(tickets)

            Cart.objects.filter(user=request.user).delete()

        order = Order.objects.prefetch_related(
            "items__event", "items__seat", "items__seat__seat"
        ).get(id=order.id)
        logger.info(
            f"Користувач id={request.user.id} оформив замовлення id={order.id} "
            f"(сума={order.total_price}, позицій={len(order_items)}, квитків={len(tickets)})"
        )
        send_order_tickets_email(order)
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
