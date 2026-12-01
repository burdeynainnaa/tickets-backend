import io
from pathlib import Path

import segno
from django.conf import settings
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONTS_DIR = Path(settings.BASE_DIR) / "tickets" / "assets" / "fonts"


def register_fonts():
    if "Arial" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("Arial", str(FONTS_DIR / "arial.ttf")))
    if "Arial-Bold" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("Arial-Bold", str(FONTS_DIR / "arialbd.ttf")))


def generate_qr_png(qr_token):
    qr = segno.make(qr_token, error="M")
    buffer = io.BytesIO()
    qr.save(buffer, kind="png", scale=8, border=2)
    return buffer.getvalue()


def generate_ticket_pdf(ticket):
    register_fonts()
    buffer = io.BytesIO()

    width, height = A4
    pdf = canvas.Canvas(buffer)
    pdf.setTitle("Eventify Ticket")

    pdf.setFillColor(colors.HexColor("#121216"))
    pdf.rect(0, 0, width, height, fill=1, stroke=0)

    margin_x = 18 * mm
    card_w = width - 2 * margin_x
    card_top = height - 20 * mm
    card_h = 225 * mm
    card_bottom = card_top - card_h

    pdf.setFillColor(colors.HexColor("#1e1e2e"))
    pdf.setStrokeColor(colors.HexColor("#2d2d3f"))
    pdf.setLineWidth(1.2)
    pdf.roundRect(margin_x, card_bottom, card_w, card_h, 6 * mm, fill=1, stroke=1)

    pdf.setFillColor(colors.HexColor("#a855f7"))
    pdf.rect(margin_x, card_bottom + 6 * mm, 4 * mm, card_h - 12 * mm, fill=1, stroke=0)

    content_x = margin_x + 14 * mm
    right_x = margin_x + card_w - 14 * mm

    pdf.setFillColor(colors.HexColor("#d8b4fe"))
    pdf.setFont("Arial-Bold", 20)
    pdf.drawString(content_x, card_top - 18 * mm, "EVENTIFY")

    pdf.setFillColor(colors.HexColor("#94a3b8"))
    pdf.setFont("Arial", 10)
    pdf.drawString(content_x, card_top - 25 * mm, "ЕЛЕКТРОННИЙ КВИТОК НА ПОДІЮ")

    pdf.setFillColor(colors.HexColor("#cbd5e1"))
    pdf.setFont("Arial-Bold", 11)
    pdf.drawRightString(
        right_x,
        card_top - 18 * mm,
        f"Квиток №{ticket.id}  •  Замовлення №{ticket.order_id}",
    )

    pdf.setStrokeColor(colors.HexColor("#2d2d3f"))
    pdf.setLineWidth(1)
    pdf.line(content_x, card_top - 32 * mm, right_x, card_top - 32 * mm)

    event = ticket.event
    event_title = getattr(event, "title", str(event))
    pdf.setFillColor(colors.HexColor("#f3e8ff"))
    pdf.setFont("Arial-Bold", 18)
    pdf.drawString(content_x, card_top - 46 * mm, event_title[:46])

    details = []
    event_date = getattr(event, "date", None)
    if event_date:
        if timezone.is_aware(event_date):
            local_dt = timezone.localtime(event_date)
        else:
            local_dt = event_date
        details.append(("Дата та час", local_dt.strftime("%d.%m.%Y о %H:%M")))

    venue = getattr(event, "venue", None)
    if venue:
        venue_name = getattr(venue, "name", str(venue))
        venue_city = getattr(venue, "city", "")
        if venue_city:
            venue_str = f"{venue_name}, {venue_city}"
        else:
            venue_str = venue_name
        details.append(("Локація", venue_str))

    artist = getattr(event, "artist", None)
    if artist:
        artist_name = getattr(artist, "name", str(artist))
        details.append(("Артист", artist_name))

    event_seat = getattr(ticket, "seat", None)
    if event_seat and getattr(event_seat, "seat", None):
        seat_obj = event_seat.seat
        if getattr(event, "hall", None):
            hall_name = event.hall.name
        else:
            hall_name = "Зала"
        category_name = seat_obj.get_category_display()
        parts = [hall_name]
        if seat_obj.sector:
            parts.append(f"Сектор {seat_obj.sector}")
        parts.append(f"Ряд {seat_obj.row}, Місце {seat_obj.number} ({category_name})")
        seat_str = " • ".join(parts)
        details.append(("Місце", seat_str))
        price = event_seat.price
    else:
        details.append(("Місце", "Вільна зона (без прив'язки до місця)"))
        price = getattr(event, "price", None)

    if price is not None:
        details.append(("Вартість", f"{price} грн"))

    user_name = ticket.user.get_full_name().strip() or ticket.user.username
    details.append(("Власник квитка", user_name))

    current_y = card_top - 58 * mm
    for label, value in details:
        pdf.setFillColor(colors.HexColor("#94a3b8"))
        pdf.setFont("Arial", 9.5)
        pdf.drawString(content_x, current_y, label.upper())

        pdf.setFillColor(colors.HexColor("#e2e8f0"))
        pdf.setFont("Arial-Bold", 12)
        pdf.drawString(content_x, current_y - 5.5 * mm, str(value))
        current_y -= 13.5 * mm

    tear_y = card_bottom + 82 * mm
    pdf.setStrokeColor(colors.HexColor("#a855f7"))
    pdf.setDash(4, 4)
    pdf.line(margin_x + 6 * mm, tear_y, margin_x + card_w - 6 * mm, tear_y)
    pdf.setDash()

    qr_size = 48 * mm
    qr_x = (width - qr_size) / 2
    qr_y = card_bottom + 24 * mm

    pdf.setFillColor(colors.white)
    pdf.setStrokeColor(colors.HexColor("#a855f7"))
    pdf.setLineWidth(1.5)
    pdf.roundRect(
        qr_x - 3 * mm,
        qr_y - 3 * mm,
        qr_size + 6 * mm,
        qr_size + 6 * mm,
        3 * mm,
        fill=1,
        stroke=1,
    )

    qr_png_bytes = generate_qr_png(ticket.qr_token)
    qr_image = ImageReader(io.BytesIO(qr_png_bytes))
    pdf.drawImage(qr_image, qr_x, qr_y, width=qr_size, height=qr_size)

    pdf.setFillColor(colors.HexColor("#d8b4fe"))
    pdf.setFont("Arial-Bold", 10)
    pdf.drawCentredString(
        width / 2, qr_y - 9 * mm, "Покажіть цей QR-код контролеру на вході"
    )

    pdf.setFillColor(colors.HexColor("#94a3b8"))
    pdf.setFont("Arial", 8.5)
    pdf.drawCentredString(
        width / 2, qr_y - 15 * mm, f"Код перевірки: {ticket.qr_token}"
    )

    pdf.setFillColor(colors.HexColor("#64748b"))
    pdf.setFont("Arial", 8.5)
    pdf.drawCentredString(
        width / 2,
        11 * mm,
        "Eventify • Згенеровано автоматично • Один квиток дійсний для одного входу",
    )

    pdf.showPage()
    pdf.save()
    return buffer.getvalue()
