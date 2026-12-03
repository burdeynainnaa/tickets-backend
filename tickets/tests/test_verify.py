from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from backend.models import Artist, Category, Event, Venue
from orders.models import Order
from tickets.models import Ticket

User = get_user_model()


def _create_event(title: str, price: Decimal = Decimal("500.00")) -> Event:
    artist = Artist.objects.create(name=f"Артист — {title}")
    category = Category.objects.create(name=f"Категорія — {title}")
    venue = Venue.objects.create(name=f"Майданчик — {title}")
    return Event.objects.create(
        title=title,
        price=price,
        date=timezone.now(),
        artist=artist,
        category=category,
        venue=venue,
    )


def _create_staff_user(username: str) -> User:
    return User.objects.create_user(
        username=username,
        password="password123",
        is_staff=True,
    )


@pytest.mark.django_db
def test_verify_valid_ticket_marks_used():
    staff_user = _create_staff_user("controller")
    price = Decimal("500.00")
    event = _create_event("Тестова подія", price)
    order = Order.objects.create(user=staff_user, total_price=price)
    ticket = Ticket.objects.create(user=staff_user, event=event, order=order)

    client = APIClient()
    client.force_authenticate(user=staff_user)

    response = client.post(
        "/api/tickets/verify/",
        {"token": f"  {ticket.qr_token}  "},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["status"] == "VALID"
    assert response.data["event_title"] == "Тестова подія"
    assert response.data["used_at"] is not None

    ticket.refresh_from_db()
    assert ticket.is_used is True
    assert ticket.used_at is not None


@pytest.mark.django_db
def test_verify_already_used_ticket():
    staff_user = _create_staff_user("controller2")
    price = Decimal("450.00")
    event = _create_event("Концерт", price)
    order = Order.objects.create(user=staff_user, total_price=price)
    used_time = timezone.now()
    ticket = Ticket.objects.create(
        user=staff_user,
        event=event,
        order=order,
        is_used=True,
        used_at=used_time,
    )

    client = APIClient()
    client.force_authenticate(user=staff_user)

    response = client.post(
        "/api/tickets/verify/",
        {"token": ticket.qr_token},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["status"] == "ALREADY_USED"
    assert response.data["used_at"] is not None


@pytest.mark.django_db
def test_verify_unknown_token_returns_404():
    staff_user = _create_staff_user("controller3")
    client = APIClient()
    client.force_authenticate(user=staff_user)

    response = client.post(
        "/api/tickets/verify/",
        {"token": "nonexistent_token_123"},
        format="json",
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.data["status"] == "INVALID"


@pytest.mark.django_db
def test_verify_blank_token_returns_400():
    staff_user = _create_staff_user("controller4")
    client = APIClient()
    client.force_authenticate(user=staff_user)

    response = client.post(
        "/api/tickets/verify/",
        {"token": "   "},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["status"] == "INVALID"


@pytest.mark.django_db
def test_verify_non_staff_user_returns_403():
    regular_user = User.objects.create_user(
        username="buyer",
        password="password123",
        is_staff=False,
    )
    client = APIClient()
    client.force_authenticate(user=regular_user)

    response = client.post(
        "/api/tickets/verify/",
        {"token": "some_token"},
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_verify_requires_authentication():
    client = APIClient()
    response = client.post(
        "/api/tickets/verify/",
        {"token": "some_token"},
        format="json",
    )

    assert response.status_code in (
        status.HTTP_401_UNAUTHORIZED,
        status.HTTP_403_FORBIDDEN,
    )
