from dataclasses import dataclass

from decouple import config


@dataclass(frozen=True)
class BotSettings:
    token: str
    command_prefix: str
    api_base_url: str
    request_timeout: float


def load_bot_settings() -> BotSettings:
    token = config("DISCORD_BOT_TOKEN", default="").strip()
    if not token:
        raise ValueError("DISCORD_BOT_TOKEN is not configured in environment/.env")

    prefix = config("DISCORD_BOT_PREFIX", default="!").strip() or "!"
    api_base_url = (
        config("EVENTIFY_API_BASE_URL", default="http://127.0.0.1:8000/api")
        .strip()
        .rstrip("/")
    )
    timeout = config("EVENTIFY_API_TIMEOUT", default=5.0, cast=float)
    if timeout <= 0:
        timeout = 5.0

    return BotSettings(
        token=token,
        command_prefix=prefix,
        api_base_url=api_base_url,
        request_timeout=timeout,
    )
