"""Configuration management for the Telegram-OpenClaw bridge."""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class BotConfig:
    """Telegram bot configuration."""

    token: str = field(default_factory=lambda: os.getenv("TELEGRAM_BOT_TOKEN", ""))
    allowed_chat_ids: list[int] = field(default_factory=lambda: _parse_chat_ids())

    def validate(self) -> None:
        if not self.token:
            raise ValueError("TELEGRAM_BOT_TOKEN is required")
        if not self.allowed_chat_ids:
            raise ValueError("ALLOWED_CHAT_ID is required")


@dataclass(frozen=True)
class OpenClawConfig:
    """OpenClaw agent configuration."""

    command: str = field(default_factory=lambda: os.getenv("OPENCLAW_COMMAND", "openclaw"))
    timeout: int = field(default_factory=lambda: int(os.getenv("OPENCLAW_TIMEOUT", "300")))
    gateway_url: str = field(default_factory=lambda: os.getenv("OPENCLAW_GATEWAY_URL", ""))


@dataclass(frozen=True)
class AppConfig:
    """Top-level application configuration."""

    bot: BotConfig = field(default_factory=BotConfig)
    openclaw: OpenClawConfig = field(default_factory=OpenClawConfig)
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    max_message_length: int = 4000


def _parse_chat_ids() -> list[int]:
    """Parse comma-separated chat IDs from environment."""
    raw = os.getenv("ALLOWED_CHAT_ID", "")
    if not raw:
        return []
    return [int(cid.strip()) for cid in raw.split(",") if cid.strip()]


def load_config() -> AppConfig:
    """Load and validate application configuration."""
    config = AppConfig()
    config.bot.validate()
    return config
