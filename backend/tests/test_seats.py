from decimal import Decimal

import pytest

from backend.models import Hall, Seat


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

    event.hall = hall
    event.save()

    base_price = Decimal(str(event.price))
    response = api_client.get(f"/api/events/{event.id}/seats/", format="json")
    assert response.status_code == 200
    assert response.data["name"] == "Велика зала"
    assert len(response.data["seats"]) == 2
    assert response.data["seats"][0]["price"] == f"{base_price:.2f}"
    assert response.data["seats"][1]["price"] == f"{base_price * Decimal('1.30'):.2f}"
    assert response.data["seats"][1]["category"] == "vip"
    assert response.data["seats"][1]["is_available"] is True


@pytest.mark.django_db
def test_reserve_seat_in_cart_and_prevent_double_booking(api_client, user, event):
    hall = Hall.objects.create(venue=event.venue, name="Велика зала")
    Seat.objects.create(hall=hall, row=1, number=1, x=100, y=120)
    event.hall = hall
    event.save()
    event_seat = event.event_seats.first()
    tokens = api_client.post(
        "/api/auth/login/",
        {"username": "user", "password": "1234"},
        format="json",
    )
    access_token = tokens.data["access"]
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    res1 = api_client.post(
        "/api/cart/",
        {"event_id": event.id, "seat_id": event_seat.id},
        format="json",
    )
    assert res1.status_code == 201, res1.data
    res2 = api_client.post(
        "/api/cart/",
        {"event_id": event.id, "seat_id": event_seat.id},
        format="json",
    )
    assert res2.status_code == 400
