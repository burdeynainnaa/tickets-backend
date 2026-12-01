from datetime import timedelta
from decimal import Decimal

import pytest
from django.contrib.auth.models import User
from django.utils import timezone

from backend.models import EventSeat, Hall, Seat


@pytest.mark.django_db
def test_get_event_seats_without_hall(api_client, event):
    response = api_client.get(f"/api/events/{event.id}/seats/", format="json")
    assert response.status_code == 404


@pytest.mark.django_db
def test_get_event_seats_with_hall(api_client, event):
    hall = Hall.objects.create(venue=event.venue, name="Велика зала")
    Seat.objects.create(
        hall=hall, row=1, number=1, x=100, y=120, category=Seat.Category.STANDARD
    )
    Seat.objects.create(
        hall=hall, row=1, number=2, x=150, y=120, category=Seat.Category.VIP
    )
    Seat.objects.create(
        hall=hall, row=1, number=3, x=200, y=120, category=Seat.Category.WHEELCHAIR
    )

    event.hall = hall
    event.save()

    base_price = Decimal(str(event.price))
    vip_price = round(base_price * Decimal("1.30"), 2)
    wheelchair_price = round(base_price * Decimal("0.80"), 2)

    response = api_client.get(f"/api/events/{event.id}/seats/", format="json")
    seats = response.data["seats"]

    assert response.status_code == 200
    assert response.data["name"] == "Велика зала"
    assert len(seats) == 3

    assert seats[0]["price"] == f"{base_price:.2f}"

    assert seats[1]["price"] == f"{vip_price:.2f}"
    assert seats[1]["category"] == "vip"

    assert seats[2]["price"] == f"{wheelchair_price:.2f}"
    assert seats[2]["category"] == "wheelchair"
    assert seats[2]["is_available"] is True


@pytest.mark.django_db
def test_reserve_seat_in_cart(api_client, user, event):
    hall = Hall.objects.create(venue=event.venue, name="Велика зала")
    Seat.objects.create(hall=hall, row=1, number=1, x=100, y=120)
    event.hall = hall
    event.save()
    event_seat = event.event_seats.first()

    login_url = "/api/auth/login/"
    tokens = api_client.post(
        login_url,
        {
            "username": "user",
            "password": "1234",
        },
        format="json",
    )

    access_token = tokens.data["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    response = api_client.post(
        "/api/cart/",
        {
            "event_id": event.id,
            "seat_id": event_seat.id,
        },
        format="json",
    )

    assert response.status_code == 201


@pytest.mark.django_db
def test_reserve_already_reserved_seat(api_client, user, event):
    hall = Hall.objects.create(venue=event.venue, name="Велика зала")
    Seat.objects.create(hall=hall, row=1, number=1, x=100, y=120)
    event.hall = hall
    event.save()
    event_seat = event.event_seats.first()

    login_url = "/api/auth/login/"
    tokens = api_client.post(
        login_url,
        {
            "username": "user",
            "password": "1234",
        },
        format="json",
    )

    access_token = tokens.data["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    api_client.post(
        "/api/cart/",
        {
            "event_id": event.id,
            "seat_id": event_seat.id,
        },
        format="json",
    )

    response = api_client.post(
        "/api/cart/",
        {
            "event_id": event.id,
            "seat_id": event_seat.id,
        },
        format="json",
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_sold_seat_is_not_available(user, event):
    hall = Hall.objects.create(venue=event.venue, name="Велика зала")
    Seat.objects.create(hall=hall, row=1, number=1, x=100, y=120)
    event.hall = hall
    event.save()
    event_seat = event.event_seats.first()

    event_seat.status = EventSeat.Status.SOLD
    event_seat.reserved_by = user
    event_seat.reserved_until = timezone.now() - timedelta(minutes=1)
    event_seat.save()

    assert event_seat.is_available() is False


@pytest.mark.django_db
def test_reserve_seat_with_expired_reservation(api_client, user, event):
    hall = Hall.objects.create(venue=event.venue, name="Велика зала")
    Seat.objects.create(hall=hall, row=1, number=1, x=100, y=120)
    event.hall = hall
    event.save()
    event_seat = event.event_seats.first()

    event_seat.status = EventSeat.Status.RESERVED
    event_seat.reserved_by = user
    event_seat.reserved_until = timezone.now() - timedelta(minutes=1)
    event_seat.save()

    User.objects.create_user(username="other_user", password="1234")
    login_url = "/api/auth/login/"
    tokens = api_client.post(
        login_url,
        {
            "username": "other_user",
            "password": "1234",
        },
        format="json",
    )

    access_token = tokens.data["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    response = api_client.post(
        "/api/cart/",
        {
            "event_id": event.id,
            "seat_id": event_seat.id,
        },
        format="json",
    )

    assert response.status_code == 201
