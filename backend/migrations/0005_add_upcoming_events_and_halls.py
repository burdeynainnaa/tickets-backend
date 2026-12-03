from datetime import datetime, timezone
from decimal import Decimal

from django.db import migrations

from backend.hall_layout import create_hall_with_seats

NEW_HALLS = [
    {
        "venue_name": "Львівська Опера",
        "hall_name": "Дзеркальна зала",
        "sectors": [
            {"name": "Партер", "rows": 5, "cols": 12, "vip_rows": {1}},
            {"name": "Галерея", "rows": 2, "cols": 10},
        ],
    },
    {
        "venue_name": "Bel Etage",
        "hall_name": "Лаунж-тераса",
        "sectors": [
            {"name": "Партер", "rows": 5, "cols": 12, "vip_center_rows": {1, 2}},
            {"name": "VIP-ложа", "rows": 2, "cols": 10, "vip_all": True},
        ],
    },
    {
        "venue_name": "Atlas",
        "hall_name": "Малий клубний зал",
        "sectors": [
            {"name": "Зала", "rows": 6, "cols": 14, "vip_center_rows": {1}},
        ],
    },
]

NEW_EVENTS = [
    ("Святковий вечір", "Акустична програма та улюблені композиції.", Decimal("950.00"), datetime(2026, 12, 18, 19, 0, tzinfo=timezone.utc), "Концерти", "JAMALA", "Львівська Опера", "Дзеркальна зала"),
    ("Поетична вистава", "Синтез сучасної поезії та живого вокалу.", Decimal("720.00"), datetime(2027, 1, 16, 18, 30, tzinfo=timezone.utc), "Театр", "Аліна Паш", "Львівська Опера", "Дзеркальна зала"),
    ("Різдвяний акустичний сет", "Ліричні треки та теплий живий звук.", Decimal("650.00"), datetime(2026, 12, 24, 19, 0, tzinfo=timezone.utc), "Концерти", "Ніков", "Bel Etage", "Лаунж-тераса"),
    ("Камерний стендап", "Перевірка нового матеріалу та імпровізація.", Decimal("480.00"), datetime(2027, 1, 21, 19, 30, tzinfo=timezone.utc), "Стендап", "Сергій Чирков", "Bel Etage", "Лаунж-тераса"),
    ("Інді-ніч", "Спеціальний клубний сет та танцювальні біти.", Decimal("700.00"), datetime(2026, 12, 26, 21, 0, tzinfo=timezone.utc), "Вечірки", "LATEXFAUNA", "Atlas", "Малий клубний зал"),
    ("Нічний лайв", "Рефлексивна музика та атмосферна вечірка.", Decimal("580.00"), datetime(2027, 1, 29, 20, 30, tzinfo=timezone.utc), "Вечірки", "Паліндром", "Atlas", "Малий клубний зал"),

    ("Великий зимовий концерт", "Масштабне шоу з головними хітами.", Decimal("1400.00"), datetime(2026, 12, 20, 19, 0, tzinfo=timezone.utc), "Концерти", "Океан Ельзи", "Palace of Sports", "Головна арена"),
    ("Святкове етно-шоу", "Живий бенд та неймовірна енергетика.", Decimal("1150.00"), datetime(2026, 12, 25, 19, 0, tzinfo=timezone.utc), "Концерти", "Артем Пивоваров", "Stereo Plaza", "Велика концертна зала"),
    ("Зимовий поп-концерт", "Головні хіти та яскрава хореографія.", Decimal("1200.00"), datetime(2027, 1, 24, 19, 0, tzinfo=timezone.utc), "Концерти", "Дорофеєва", "Palace of Sports", "Головна арена"),
    ("Рок-шоу до Дня закоханих", "Потужний вокал та світлове шоу.", Decimal("1350.00"), datetime(2027, 2, 14, 19, 30, tzinfo=timezone.utc), "Концерти", "The Hardkiss", "Palace of Sports", "Головна арена"),
    ("Новорічний стендап", "Підсумковий комедійний концерт року.", Decimal("600.00"), datetime(2026, 12, 28, 19, 0, tzinfo=timezone.utc), "Стендап", "Василь Байдак", "Жовтневий палац", "Велика концертна зала"),
    ("Зимовий гумор", "Нові життєві жарти та стендап наживо.", Decimal("450.00"), datetime(2027, 1, 14, 19, 0, tzinfo=timezone.utc), "Стендап", "Дмитро Тютюн", "Майданчик КЦ «Брати»", "Стендап-зала"),
    ("Вечір авторської комедії", "Добірний авторський гумор та історії.", Decimal("500.00"), datetime(2027, 2, 5, 19, 0, tzinfo=timezone.utc), "Стендап", "Костя Трембовецький", "Event Hall Khreschatyk", "Камерна зала"),
    ("Різдвяна симфонія", "Святкові композиції у супроводі оркестру.", Decimal("850.00"), datetime(2026, 12, 27, 18, 0, tzinfo=timezone.utc), "Театр", "JAMALA", "Львівська Опера", "Глядацька зала"),
    ("Зимова прем’єра", "Музично-драматична постановка на великій сцені.", Decimal("780.00"), datetime(2027, 1, 31, 19, 0, tzinfo=timezone.utc), "Театр", "Аліна Паш", "Жовтневий палац", "Велика концертна зала"),
    ("Зимовий рок-фестиваль", "Живий звук та улюблені хіти наживо.", Decimal("950.00"), datetime(2027, 2, 6, 17, 0, tzinfo=timezone.utc), "Фестивалі", "Бумбокс", "Stereo Plaza", "Велика концертна зала"),

    ("Новорічна танцювальна ніч", "Святкова вечірка без фіксованих місць.", Decimal("1200.00"), datetime(2026, 12, 30, 21, 0, tzinfo=timezone.utc), "Вечірки", "Monatik", "Osocor Residence", None),
    ("Зимовий музичний фестиваль", "Єдиний вхідний квиток на всі сцени.", Decimal("800.00"), datetime(2027, 1, 18, 16, 0, tzinfo=timezone.utc), "Фестивалі", "ТНМК", "FESTrepublic", None),
]


def add_data(apps, schema_editor):
    Category = apps.get_model("backend", "Category")
    Artist = apps.get_model("backend", "Artist")
    Venue = apps.get_model("backend", "Venue")
    Hall = apps.get_model("backend", "Hall")
    Seat = apps.get_model("backend", "Seat")
    Event = apps.get_model("backend", "Event")
    EventSeat = apps.get_model("backend", "EventSeat")

    for cfg in NEW_HALLS:
        venue = Venue.objects.filter(name=cfg["venue_name"]).first()
        if venue and not Hall.objects.filter(venue=venue, name=cfg["hall_name"]).exists():
            create_hall_with_seats(Hall, Seat, venue, cfg)

    coeffs = {"vip": Decimal("1.30"), "wheelchair": Decimal("0.80")}

    for title, desc, price, dt, cat_name, art_name, ven_name, hall_name in NEW_EVENTS:
        cat = Category.objects.filter(name=cat_name).first()
        art = Artist.objects.filter(name=art_name).first()
        ven = Venue.objects.filter(name=ven_name).first()
        if not (cat and art and ven):
            continue

        hall = Hall.objects.filter(venue=ven, name=hall_name).first() if hall_name else None
        event = Event.objects.create(
            title=title, description=desc, price=price, date=dt,
            category=cat, artist=art, venue=ven, hall=hall,
        )

        if hall:
            EventSeat.objects.bulk_create(
                [
                    EventSeat(
                        event=event,
                        seat=seat,
                        price=round(price * coeffs.get(seat.category, Decimal("1.00")), 2),
                        status="AVAILABLE",
                    )
                    for seat in Seat.objects.filter(hall=hall)
                ],
                ignore_conflicts=True,
            )


def remove_data(apps, schema_editor):
    apps.get_model("backend", "Event").objects.filter(
        title__in=[e[0] for e in NEW_EVENTS]
    ).delete()
    for cfg in NEW_HALLS:
        apps.get_model("backend", "Hall").objects.filter(
            venue__name=cfg["venue_name"], name=cfg["hall_name"]
        ).delete()


class Migration(migrations.Migration):
    dependencies = [("backend", "0004_seed_halls_and_seats")]
    operations = [migrations.RunPython(add_data, reverse_code=remove_data)]