"""Tests for src/config.py."""

import os
from unittest.mock import patch

import pytest

from src.config import AppConfig, BotConfig, OpenClawConfig, load_config, _parse_chat_ids


class TestParseCheatIds:
    def test_single_id(self):
        with patch.dict(os.environ, {"ALLOWED_CHAT_ID": "12345"}):
            assert _parse_chat_ids() == [12345]

    def test_multiple_ids(self):
        with patch.dict(os.environ, {"ALLOWED_CHAT_ID": "111,222,333"}):
            assert _parse_chat_ids() == [111, 222, 333]

    def test_empty_string(self):
        with patch.dict(os.environ, {"ALLOWED_CHAT_ID": ""}):
            assert _parse_chat_ids() == []

    def test_missing_env(self):
        env = os.environ.copy()
        env.pop("ALLOWED_CHAT_ID", None)
        with patch.dict(os.environ, env, clear=True):
            assert _parse_chat_ids() == []

    def test_whitespace_handling(self):
        with patch.dict(os.environ, {"ALLOWED_CHAT_ID": " 111 , 222 , 333 "}):
            assert _parse_chat_ids() == [111, 222, 333]


class TestBotConfig:
    def test_validate_missing_token(self):
        config = BotConfig(token="", allowed_chat_ids=[123])
        with pytest.raises(ValueError, match="TELEGRAM_BOT_TOKEN"):
            config.validate()

    def test_validate_missing_chat_ids(self):
        config = BotConfig(token="abc:xyz", allowed_chat_ids=[])
        with pytest.raises(ValueError, match="ALLOWED_CHAT_ID"):
            config.validate()

    def test_validate_success(self):
        config = BotConfig(token="abc:xyz", allowed_chat_ids=[123])
        config.validate()  # Should not raise


class TestOpenClawConfig:
    def test_defaults(self):
        with patch.dict(os.environ, {}, clear=True):
            config = OpenClawConfig()
            assert config.command == "openclaw"
            assert config.timeout == 300

    def test_custom_timeout(self):
        with patch.dict(os.environ, {"OPENCLAW_TIMEOUT": "60"}):
            config = OpenClawConfig()
            assert config.timeout == 60


class TestLoadConfig:
    def test_load_success(self, mock_env):
        config = load_config()
        assert config.bot.token == mock_env["TELEGRAM_BOT_TOKEN"]
        assert 5173084426 in config.bot.allowed_chat_ids
        assert config.openclaw.timeout == 60
        assert config.log_level == "DEBUG"

    def test_load_missing_token(self):
        with patch.dict(os.environ, {"ALLOWED_CHAT_ID": "123"}, clear=True):
            with pytest.raises(ValueError):
                load_config()

    def test_max_message_length_default(self, mock_env):
        config = load_config()
        assert config.max_message_length == 4000
