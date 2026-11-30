import asyncio
import logging

import discord
from discord.ext import commands

from .api_client import EventifyApiClient, EventifyApiError
from .config import BotSettings, load_bot_settings
from .formatters import (
    FAQ_TEXT,
    SUPPORT_TEXT,
    format_event_detail,
    format_events_list,
    format_help,
)

logger = logging.getLogger("tickets")


def create_bot(
    settings: BotSettings, api_client: EventifyApiClient | None = None
) -> commands.Bot:
    intents = discord.Intents.default()
    intents.message_content = True

    bot = commands.Bot(
        command_prefix=settings.command_prefix,
        intents=intents,
        allowed_mentions=discord.AllowedMentions.none(),
    )
    client = api_client or EventifyApiClient(
        base_url=settings.api_base_url, timeout=settings.request_timeout
    )

    @bot.event
    async def on_ready() -> None:
        logger.info("Discord bot logged in as %s", bot.user)

    @bot.command(name="help_bot")
    async def help_bot_cmd(ctx: commands.Context) -> None:
        await ctx.send(format_help(settings.command_prefix))

    @bot.command(name="events")
    async def events_cmd(ctx: commands.Context, *, query: str = "") -> None:
        try:
            events = await asyncio.to_thread(client.search_events, query=query)
            await ctx.send(format_events_list(events, query=query))
        except EventifyApiError as exc:
            await ctx.send(str(exc))

    @bot.command(name="event")
    async def event_detail_cmd(ctx: commands.Context, event_id: int) -> None:
        try:
            event = await asyncio.to_thread(client.get_event_detail, event_id=event_id)
            await ctx.send(format_event_detail(event))
        except EventifyApiError as exc:
            await ctx.send(str(exc))

    @bot.command(name="faq")
    async def faq_cmd(ctx: commands.Context) -> None:
        await ctx.send(FAQ_TEXT)

    @bot.command(name="support")
    async def support_cmd(ctx: commands.Context) -> None:
        await ctx.send(SUPPORT_TEXT)

    return bot


def run_bot() -> None:
    settings = load_bot_settings()
    bot = create_bot(settings=settings)
    bot.run(settings.token)
