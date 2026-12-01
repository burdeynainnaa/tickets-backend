import logging

from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from backend.models import EventSeat

from .models import Cart
from .serializers import CartSerializer

logger = logging.getLogger(__name__)

# Create your views here.


class CartList(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        logger.debug(f"Користувач id={request.user.id} запитує свій кошик")
        items = Cart.objects.filter(user=request.user).select_related(
            "event", "seat", "seat__seat"
        )
        serializer = CartSerializer(items, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = serializer.save(user=request.user)
        logger.info(
            f"Користувач id={request.user.id} додав у кошик подію id={item.event.id} (amount={item.amount})"
        )
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CartDetail(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, id):
        item = get_object_or_404(Cart, id=id)
        if item.user != request.user:
            logger.warning(
                f"Користувач id={request.user.id} намагався видалити позицію кошика id={id}"
            )
            return Response(
                {"error": "Ви не маєте прав видаляти цю позицію з кошика"},
                status=status.HTTP_403_FORBIDDEN,
            )

        with transaction.atomic():
            if item.seat_id:
                event_seat = (
                    EventSeat.objects.select_for_update()
                    .filter(pk=item.seat_id)
                    .first()
                )
                if (
                    event_seat
                    and event_seat.status == EventSeat.Status.RESERVED
                    and event_seat.reserved_by_id == request.user.id
                ):
                    event_seat.status = EventSeat.Status.AVAILABLE
                    event_seat.reserved_by = None
                    event_seat.reserved_until = None
                    event_seat.save(
                        update_fields=["status", "reserved_by", "reserved_until"]
                    )
            item.delete()

        logger.info(f"Користувач id={request.user.id} видалив позицію кошика id={id}")
        return Response(status=status.HTTP_204_NO_CONTENT)
