from typing import Any

MAX_DESCRIPTION_LEN = 1850

FAQ_TEXT = (
    "**Часті питання (FAQ) — Eventify**\n"
    "• **Як обрати та купити квиток?** Перейдіть на сайт Eventify, оберіть подію, "
    "додайте квитки до кошика та оформіть замовлення.\n"
    "• **Де знайти куплені квитки та QR-код?** У розділі «Мої квитки» / замовлень "
    "після входу в акаунт.\n"
    "• **Пошук подій:** використайте команду `!events назва` або `!event <id>`."
)

SUPPORT_TEXT = (
    "**Підтримка Eventify**\n"
    "Якщо виникли питання щодо замовлення, оплати або доступу до акаунту — "
    "зверніться до адміністратора або перевірте статус замовлення на сайті."
)


def _truncate_description(
    raw_description: Any, max_len: int = MAX_DESCRIPTION_LEN
) -> str:
    if raw_description is None:
        return "Опис відсутній."
    text = str(raw_description).strip()
    if not text:
        return "Опис відсутній."
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rstrip() + "…"


def format_events_list(events: list[dict[str, Any]], query: str = "") -> str:
    if not events:
        if query.strip():
            return f"За запитом «{query.strip()}» подій не знайдено."
        return "Наразі немає доступних подій."

    lines = ["**Найближчі події:**"]
    for item in events[:8]:
        event_id = item.get("id", "?")
        title = item.get("title", "Без назви")
        price = item.get("price")
        date_str = item.get("date", "")
        parts = [f"• **#{event_id} {title}**"]
        if date_str:
            parts.append(str(date_str))
        if price is not None:
            parts.append(f"{price} грн")
        lines.append(" — ".join(parts))

    return "\n".join(lines)


def format_event_detail(event: dict[str, Any] | None) -> str:
    if not event:
        return "Подію не знайдено. Перевірте ID або скористайтеся командою `!events`."

    title = event.get("title", "Без назви")
    description = _truncate_description(event.get("description"))
    date_str = event.get("date") or "Дата уточнюється"
    price = event.get("price")
    price_line = f"\n**Ціна:** {price} грн" if price is not None else ""

    return f"**{title}**\n{description}\n**Дата:** {date_str}{price_line}"


def format_help(prefix: str = "!") -> str:
    return (
        "**Команди бота Eventify:**\n"
        f"• `{prefix}events [назва]` — список або пошук подій\n"
        f"• `{prefix}event <id>` — деталі події\n"
        f"• `{prefix}faq` — часті запитання\n"
        f"• `{prefix}support` — інформація про підтримку"
    )
