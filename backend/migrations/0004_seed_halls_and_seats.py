from decimal import Decimal

from django.db import migrations

from backend.hall_layout import create_hall_with_seats

VENUES_CONFIG = [
    {
        "venue_name": "Palace of Sports",
        "halls": [
            {
                "hall_name": "Головна арена",
                "is_default": True,
                "sectors": [
                    {"name": "Партер", "rows": 8, "cols": 20, "vip_rows": {1, 2, 3}},
                    {"name": "Балкон", "rows": 4, "cols": 18, "vip_rows": {1}},
                ],
            },
            {
                "hall_name": "Малий зал (Конференц-арена)",
                "max_price": 900,
                "sectors": [
                    {"name": "Партер", "rows": 6, "cols": 14, "vip_rows": {1}},
                ],
            },
        ],
    },
    {
        "venue_name": "Жовтневий палац",
        "halls": [
            {
                "hall_name": "Велика концертна зала",
                "is_default": True,
                "sectors": [
                    {"name": "Партер", "rows": 8, "cols": 18, "vip_rows": {1, 2}},
                    {"name": "Бельетаж", "rows": 3, "cols": 16, "vip_rows": {1}},
                    {"name": "Балкон", "rows": 3, "cols": 16},
                ],
            },
            {
                "hall_name": "Мала театральна зала",
                "max_price": 600,
                "sectors": [
                    {"name": "Партер", "rows": 6, "cols": 12},
                    {"name": "Балкон", "rows": 2, "cols": 10},
                ],
            },
        ],
    },
    {
        "venue_name": "Stereo Plaza",
        "halls": [
            {
                "hall_name": "Велика концертна зала",
                "is_default": True,
                "sectors": [
                    {"name": "Партер", "rows": 7, "cols": 18},
                    {"name": "VIP-балкон", "rows": 3, "cols": 14, "vip_all": True},
                ],
            },
            {
                "hall_name": "Мала клубна сцена",
                "categories": {"Стендап"},
                "sectors": [
                    {"name": "Зала", "rows": 6, "cols": 14, "vip_center_rows": {1}},
                ],
            },
        ],
    },
    {
        "venue_name": "FESTrepublic",
        "halls": [
            {
                "hall_name": "Головний фестивальний простір",
                "is_default": True,
                "sectors": [
                    {"name": "VIP-сектор", "rows": 3, "cols": 14, "vip_all": True},
                    {"name": "Сектор A", "rows": 5, "cols": 18},
                    {"name": "Сектор B", "rows": 4, "cols": 18},
                ],
            },
            {
                "hall_name": "Акустичний павільйон",
                "max_price": 550,
                "sectors": [
                    {"name": "Партер", "rows": 6, "cols": 12},
                ],
            },
        ],
    },
    {
        "venue_name": "Event Hall Khreschatyk",
        "halls": [
            {
                "hall_name": "Велика зала подій",
                "is_default": True,
                "sectors": [
                    {"name": "Партер", "rows": 8, "cols": 16, "vip_rows": {1, 2}},
                    {"name": "Балкон", "rows": 2, "cols": 14},
                ],
            },
            {
                "hall_name": "Камерна зала",
                "categories": {"Стендап", "Театр"},
                "sectors": [
                    {"name": "Партер", "rows": 6, "cols": 12},
                ],
            },
        ],
    },
    {
        "venue_name": "Львівська Опера",
        "halls": [
            {
                "hall_name": "Глядацька зала",
                "is_default": True,
                "sectors": [
                    {"name": "Партер", "rows": 7, "cols": 16, "vip_rows": {1, 2}},
                    {"name": "Бельетаж", "rows": 3, "cols": 14, "vip_rows": {1}},
                    {"name": "Балкон", "rows": 3, "cols": 14},
                ],
            },
        ],
    },
    {
        "venue_name": "Bel Etage",
        "halls": [
            {
                "hall_name": "Основна зала",
                "is_default": True,
                "sectors": [
                    {"name": "Партер", "rows": 7, "cols": 14},
                    {"name": "VIP-ложа", "rows": 2, "cols": 12, "vip_all": True},
                ],
            },
        ],
    },
    {
        "venue_name": "Osocor Residence",
        "halls": [
            {
                "hall_name": "Тераса біля озера",
                "is_default": True,
                "sectors": [
                    {"name": "Партер", "rows": 6, "cols": 14, "vip_center_rows": {1, 2}},
                    {"name": "Тераса", "rows": 2, "cols": 12},
                ],
            },
        ],
    },
    {
        "venue_name": "Atlas",
        "halls": [
            {
                "hall_name": "Клубна зала",
                "is_default": True,
                "sectors": [
                    {"name": "Партер", "rows": 6, "cols": 14, "vip_center_rows": {1, 2}},
                    {"name": "Балкон", "rows": 2, "cols": 12},
                ],
            },
        ],
    },
    {
        "venue_name": "NCA Arena",
        "halls": [
            {
                "hall_name": "Літня арена",
                "is_default": True,
                "sectors": [
                    {"name": "Партер", "rows": 8, "cols": 18},
                    {"name": "Трибуна", "rows": 4, "cols": 20},
                ],
            },
        ],
    },
    {
        "venue_name": "Arsenal XXII",
        "halls": [
            {
                "hall_name": "Головна сцена",
                "is_default": True,
                "sectors": [
                    {"name": "Партер", "rows": 7, "cols": 14},
                ],
            },
        ],
    },
    {
        "venue_name": "Пляжник",
        "halls": [
            {
                "hall_name": "Літній майданчик",
                "is_default": True,
                "sectors": [
                    {"name": "Партер", "rows": 6, "cols": 12},
                ],
            },
        ],
    },
    {
        "venue_name": "Botanical Garden",
        "halls": [
            {
                "hall_name": "Садовий амфітеатр",
                "is_default": True,
                "sectors": [
                    {"name": "Амфітеатр", "rows": 7, "cols": 14},
                ],
            },
        ],
    },
    {
        "venue_name": "Майданчик КЦ «Брати»",
        "halls": [
            {
                "hall_name": "Стендап-зала",
                "is_default": True,
                "sectors": [
                    {"name": "Партер", "rows": 6, "cols": 12},
                ],
            },
        ],
    },
    {
        "venue_name": "Docker Pub",
        "halls": [
            {
                "hall_name": "Головна зала пабу",
                "is_default": True,
                "sectors": [
                    {"name": "Зала", "rows": 5, "cols": 10},
                ],
            },
        ],
    },
]


def halls_and_seats(apps, schema_editor):
    Venue = apps.get_model("backend", "Venue")
    Hall = apps.get_model("backend", "Hall")
    Seat = apps.get_model("backend", "Seat")
    Event = apps.get_model("backend", "Event")
    EventSeat = apps.get_model("backend", "EventSeat")

    coeffs = {"vip": Decimal("1.30"), "wheelchair": Decimal("0.80")}

    for venue_cfg in VENUES_CONFIG:
        venue = Venue.objects.filter(name=venue_cfg["venue_name"]).first()
        if not venue:
            continue

        default_hall = None
        extra_halls = []

        for hall_cfg in venue_cfg["halls"]:
            hall = create_hall_with_seats(Hall, Seat, venue, hall_cfg)
            if hall_cfg.get("is_default") or default_hall is None:
                default_hall = hall
            else:
                extra_halls.append({"config": hall_cfg, "hall": hall})

        events = Event.objects.filter(venue=venue).select_related("category")
        for event in events:
            target_hall = default_hall

            for item in extra_halls:
                cfg = item["config"]
                allowed_categories = cfg.get("categories", set())
                max_price = cfg.get("max_price")

                matches_category = (
                    allowed_categories and event.category.name in allowed_categories
                )
                matches_price = max_price is not None and event.price <= max_price

                if matches_category or matches_price:
                    target_hall = item["hall"]
                    break

            event.hall = target_hall
            event.save(update_fields=["hall"])

            EventSeat.objects.bulk_create(
                [
                    EventSeat(
                        event=event,
                        seat=seat,
                        price=round(
                            event.price * coeffs.get(seat.category, Decimal("1.00")), 2
                        ),
                    )
                    for seat in Seat.objects.filter(hall=target_hall)
                ],
                ignore_conflicts=True,
            )


def reverse_halls_and_seats(apps, schema_editor):
    Hall = apps.get_model("backend", "Hall")
    Event = apps.get_model("backend", "Event")
    Event.objects.update(hall=None)
    Hall.objects.all().delete()

class Migration(migrations.Migration):

    dependencies = [
        ("backend", "0003_hall_event_hall_seat_eventseat_and_more"),
    ]

    operations = [
        migrations.RunPython(halls_and_seats, reverse_code=reverse_halls_and_seats),
    ]