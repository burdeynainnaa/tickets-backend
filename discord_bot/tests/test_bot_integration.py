import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import requests

from discord_bot.api_client import EventifyApiClient, EventifyApiError
from discord_bot.bot import create_bot
from discord_bot.config import BotSettings, load_bot_settings
from discord_bot.formatters import format_event_detail, format_events_list

pytestmark = pytest.mark.django_db


def test_load_bot_settings_requires_token(monkeypatch):
    monkeypatch.delenv("DISCORD_BOT_TOKEN", raising=False)
    with patch("discord_bot.config.config") as mock_config:
        mock_config.side_effect = lambda key, default=None, cast=str: (
            "" if key == "DISCORD_BOT_TOKEN" else default
        )
        with pytest.raises(ValueError, match="DISCORD_BOT_TOKEN"):
            load_bot_settings()


def test_load_bot_settings_reads_env():
    with patch("discord_bot.config.config") as mock_config:

        def side_effect(key, default=None, cast=str):
            values = {
                "DISCORD_BOT_TOKEN": "secret-test-token",
                "DISCORD_BOT_PREFIX": "?",
                "EVENTIFY_API_BASE_URL": "http://localhost:8000/api/",
                "EVENTIFY_API_TIMEOUT": 3.5,
            }
            return values.get(key, default)

        mock_config.side_effect = side_effect
        settings = load_bot_settings()
        assert settings.token == "secret-test-token"
        assert settings.command_prefix == "?"
        assert settings.api_base_url == "http://localhost:8000/api"
        assert settings.request_timeout == 3.5


def test_api_client_search_and_network_error():
    client = EventifyApiClient(base_url="http://127.0.0.1:8000/api", timeout=2.0)

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = [
        {"id": 1, "title": "Концерт гурту", "price": 500}
    ]

    with patch(
        "discord_bot.api_client.requests.get", return_value=mock_response
    ) as mock_get:
        events = client.search_events("Концерт")
        assert len(events) == 1
        assert events[0]["title"] == "Концерт гурту"
        mock_get.assert_called_once_with(
            "http://127.0.0.1:8000/api/events/",
            params={"title": "Концерт"},
            timeout=2.0,
        )

    with patch(
        "discord_bot.api_client.requests.get", side_effect=requests.Timeout("timeout")
    ):
        with pytest.raises(EventifyApiError):
            client.search_events("Концерт")


def test_formatters_output():
    empty_msg = format_events_list([], query="Джаз")
    assert "Джаз" in empty_msg

    detail_msg = format_event_detail({"id": 2, "title": "Театр", "price": 300})
    assert "Театр" in detail_msg
    assert "300 грн" in detail_msg

    long_desc = "A" * 2500
    long_msg = format_event_detail(
        {"id": 3, "title": "Фестиваль", "description": long_desc}
    )
    assert len(long_msg) <= 2000
    assert "…" in long_msg


def test_bot_commands_faq_and_events():
    settings = BotSettings(
        token="dummy-token",
        command_prefix="!",
        api_base_url="http://127.0.0.1:8000/api",
        request_timeout=5.0,
    )
    mock_client = MagicMock(spec=EventifyApiClient)
    mock_client.search_events.return_value = [
        {"id": 10, "title": "Вечір стендапу", "date": "2026-12-01", "price": 450}
    ]

    bot = create_bot(settings=settings, api_client=mock_client)
    assert bot.allowed_mentions.everyone is False
    assert bot.allowed_mentions.users is False
    assert bot.allowed_mentions.roles is False
    assert bot.allowed_mentions.replied_user is False

    ctx = MagicMock()
    ctx.send = AsyncMock()

    asyncio.run(bot.get_command("faq").callback(ctx))
    ctx.send.assert_awaited_once()
    assert "FAQ" in ctx.send.call_args[0][0]

    ctx.send.reset_mock()
    asyncio.run(bot.get_command("events").callback(ctx, query="стендап"))
    mock_client.search_events.assert_called_once_with(query="стендап")
    ctx.send.assert_awaited_once()
    assert "Вечір стендапу" in ctx.send.call_args[0][0]
