import logging

from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiExample, extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Ticket
from .serializers import TicketSerializer
from .services import generate_qr_png, generate_ticket_pdf

logger = logging.getLogger(__name__)


class TicketVerifyRequestSerializer(serializers.Serializer):
    token = serializers.CharField(max_length=256)


def _serialize_seat(ticket: Ticket):
    seat = getattr(ticket, "seat", None)
    if not seat:
        return None
    event_seat = getattr(seat, "seat", seat)
    hall = getattr(event_seat, "hall", None)
    return {
        "hall": getattr(hall, "name", None),
        "sector": getattr(event_seat, "sector", None) or None,
        "row": getattr(event_seat, "row", None),
        "number": getattr(event_seat, "number", None),
        "category": getattr(event_seat, "category", None),
    }


class TicketListView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Переглянути куплені квитки авторизованого користувача",
        responses={200: TicketSerializer(many=True)},
    )
    def get(self, request):
        logger.debug(f"Користувач id={request.user.id} запитує список своїх квитків")
        tickets = (
            Ticket.objects.filter(user=request.user)
            .select_related("event", "order", "seat", "seat__seat")
            .order_by("-created_at")
        )
        serializer = TicketSerializer(tickets, many=True)
        return Response(serializer.data)


class TicketQRView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Отримати PNG-зображення QR-коду для квитка",
        responses={(200, "image/png"): bytes, 404: dict},
    )
    def get(self, request, id):
        ticket = get_object_or_404(Ticket, id=id, user=request.user)
        logger.debug(
            f"Користувач id={request.user.id} генерує QR-код для квитка id={ticket.id}"
        )
        png_bytes = generate_qr_png(ticket.qr_token)
        return HttpResponse(png_bytes, content_type="image/png")


class TicketVerifyView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    @extend_schema(
        summary="Перевірити та погасити QR-токен квитка",
        request=TicketVerifyRequestSerializer,
        responses={
            200: inline_serializer(
                name="TicketVerifyResponse",
                fields={
                    "status": serializers.ChoiceField(
                        choices=["VALID", "ALREADY_USED", "INVALID"]
                    ),
                    "message": serializers.CharField(required=False),
                    "event_title": serializers.CharField(required=False),
                    "ticket_code": serializers.CharField(required=False),
                    "seat": OpenApiTypes.OBJECT,
                    "used_at": serializers.DateTimeField(
                        allow_null=True, required=False
                    ),
                },
            )
        },
        examples=[
            OpenApiExample(
                "Valid ticket",
                value={
                    "status": "VALID",
                    "message": "Квиток дійсний, прохід дозволено.",
                    "event_title": "Концерт",
                    "ticket_code": "a1b2c3d4e5f6",
                    "seat": None,
                    "used_at": "2026-12-01T18:00:00Z",
                },
            )
        ],
    )
    def post(self, request):
        serializer = TicketVerifyRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "status": "INVALID",
                    "message": "Некоректний формат токена.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        raw_token = serializer.validated_data["token"].strip()
        if not raw_token:
            return Response(
                {
                    "status": "INVALID",
                    "message": "Токен не може бути порожнім.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            ticket = (
                Ticket.objects.select_for_update()
                .select_related(
                    "event",
                    "event__hall",
                    "order",
                    "seat",
                    "seat__seat",
                    "seat__seat__hall",
                )
                .filter(qr_token=raw_token)
                .first()
            )

            if not ticket:
                logger.warning(
                    f"Користувач id={request.user.id} спробував перевірити невалідний токен"
                )
                return Response(
                    {
                        "status": "INVALID",
                        "message": "Квиток з таким QR-кодом не знайдено.",
                    },
                    status=status.HTTP_404_NOT_FOUND,
                )

            event_title = getattr(ticket.event, "title", None) or str(ticket.event)
            seat_data = _serialize_seat(ticket)

            if ticket.is_used:
                logger.info(
                    f"Повторне сканування вже використаного квитка id={ticket.id}"
                )
                return Response(
                    {
                        "status": "ALREADY_USED",
                        "message": "Цей квиток уже був використаний раніше.",
                        "event_title": event_title,
                        "ticket_code": ticket.qr_token[:12],
                        "seat": seat_data,
                        "used_at": ticket.used_at.isoformat()
                        if ticket.used_at
                        else None,
                    },
                    status=status.HTTP_200_OK,
                )

            now = timezone.now()
            ticket.is_used = True
            ticket.used_at = now
            ticket.save(update_fields=["is_used", "used_at"])

            logger.info(
                f"Квиток id={ticket.id} успішно погашено користувачем id={request.user.id}"
            )
            return Response(
                {
                    "status": "VALID",
                    "message": "Квиток дійсний, прохід дозволено.",
                    "event_title": event_title,
                    "ticket_code": ticket.qr_token[:12],
                    "seat": seat_data,
                    "used_at": now.isoformat(),
                },
                status=status.HTTP_200_OK,
            )


class TicketPDFView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Завантажити PDF-квиток з QR-кодом",
        responses={(200, "application/pdf"): bytes, 404: dict},
    )
    def get(self, request, id):
        ticket = get_object_or_404(
            Ticket.objects.select_related(
                "event__venue", "event__artist", "event__hall", "seat__seat", "user"
            ),
            id=id,
            user=request.user,
        )
        logger.debug(
            f"Користувач id={request.user.id} генерує PDF для квитка id={ticket.id}"
        )
        pdf_bytes = generate_ticket_pdf(ticket)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = (
            f'attachment; filename="eventify_ticket_{ticket.id}.pdf"'
        )
        return response
