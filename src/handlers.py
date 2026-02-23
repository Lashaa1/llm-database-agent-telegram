"""Telegram message handlers for the OpenClaw bridge bot."""

import logging

from aiogram import Bot, Dispatcher, types

from src.agent import ask_openclaw
from src.config import AppConfig

logger = logging.getLogger(__name__)


def register_handlers(dp: Dispatcher, config: AppConfig) -> None:
    """Register all message handlers on the dispatcher."""

    @dp.message()
    async def handle_message(message: types.Message) -> None:
        """Process incoming Telegram messages and forward to OpenClaw."""
        if not message.chat or not message.text:
            return

        # Access control
        if message.chat.id not in config.bot.allowed_chat_ids:
            logger.warning("Unauthorized access attempt from chat %d", message.chat.id)
            return

        text = message.text.strip()
        if not text:
            return

        # Typing indicator
        await message.answer("⏳ Thinking...")

        # Query OpenClaw
        response = await ask_openclaw(
            text=text,
            chat_id=message.chat.id,
            command=config.openclaw.command,
            timeout=config.openclaw.timeout,
        )

        # Send response (split if > max length)
        await _send_response(message, response.text, config.max_message_length)


async def _send_response(
    message: types.Message,
    text: str,
    max_length: int = 4000,
) -> None:
    """Send a response, splitting into chunks if necessary."""
    if len(text) <= max_length:
        await message.answer(text)
    else:
        for i in range(0, len(text), max_length):
            chunk = text[i : i + max_length]
            await message.answer(chunk)
