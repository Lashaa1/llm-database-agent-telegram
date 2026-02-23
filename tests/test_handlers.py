"""Tests for src/handlers.py."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.agent import AgentResponse
from src.config import AppConfig, BotConfig, OpenClawConfig
from src.handlers import _send_response, register_handlers


def _make_config(allowed_ids: list[int] | None = None) -> AppConfig:
    """Create a test AppConfig."""
    return AppConfig(
        bot=BotConfig(
            token="test:token",
            allowed_chat_ids=allowed_ids or [12345],
        ),
        openclaw=OpenClawConfig(command="openclaw", timeout=30),
    )


class TestSendResponse:
    @pytest.mark.asyncio
    async def test_short_message(self):
        message = AsyncMock()
        await _send_response(message, "Hello!", 4000)
        message.answer.assert_called_once_with("Hello!")

    @pytest.mark.asyncio
    async def test_long_message_splits(self):
        message = AsyncMock()
        text = "A" * 10000
        await _send_response(message, text, 4000)
        assert message.answer.call_count == 3

    @pytest.mark.asyncio
    async def test_exact_boundary(self):
        message = AsyncMock()
        text = "B" * 4000
        await _send_response(message, text, 4000)
        message.answer.assert_called_once()

    @pytest.mark.asyncio
    async def test_empty_message(self):
        message = AsyncMock()
        await _send_response(message, "", 4000)
        message.answer.assert_called_once_with("")
