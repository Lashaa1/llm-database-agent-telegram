"""Shared test fixtures."""

import os
from unittest.mock import patch

import pytest


@pytest.fixture(autouse=True)
def _clean_env():
    """Ensure tests don't leak environment variables."""
    env_backup = os.environ.copy()
    yield
    os.environ.clear()
    os.environ.update(env_backup)


@pytest.fixture
def mock_env():
    """Set up standard test environment variables."""
    env = {
        "TELEGRAM_BOT_TOKEN": "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11",
        "ALLOWED_CHAT_ID": "5173084426",
        "OPENCLAW_COMMAND": "openclaw",
        "OPENCLAW_TIMEOUT": "60",
        "LOG_LEVEL": "DEBUG",
    }
    with patch.dict(os.environ, env, clear=False):
        yield env
