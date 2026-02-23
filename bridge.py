#!/usr/bin/env python3
"""
Telegram ↔ OpenClaw Bridge Bot

Forwards natural language messages from Telegram to OpenClaw,
which translates them to SQL, executes against PostgreSQL,
and returns the results.

Usage:
    python bridge.py
"""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher

from src.config import load_config
from src.handlers import register_handlers


def setup_logging(level: str = "INFO") -> None:
    """Configure structured logging."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s │ %(levelname)-7s │ %(name)s │ %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
    )


async def main() -> None:
    """Initialize and start the Telegram bot."""
    config = load_config()
    setup_logging(config.log_level)

    logger = logging.getLogger(__name__)
    logger.info("Starting Telegram ↔ OpenClaw bridge")
    logger.info("Allowed chat IDs: %s", config.bot.allowed_chat_ids)

    bot = Bot(token=config.bot.token)
    dp = Dispatcher()

    register_handlers(dp, config)

    logger.info("Bot is polling... Send a message in Telegram.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
