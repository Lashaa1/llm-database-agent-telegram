"""Tests for src/agent.py."""

import subprocess
from unittest.mock import patch, MagicMock

import pytest

from src.agent import ask_openclaw, session_id_for_chat, AgentResponse


class TestSessionId:
    def test_format(self):
        assert session_id_for_chat(12345) == "telegram:12345"

    def test_deterministic(self):
        assert session_id_for_chat(999) == session_id_for_chat(999)

    def test_unique_per_chat(self):
        assert session_id_for_chat(111) != session_id_for_chat(222)


class TestAgentResponse:
    def test_dataclass_fields(self):
        resp = AgentResponse(text="hello", success=True, session_id="test:1")
        assert resp.text == "hello"
        assert resp.success is True
        assert resp.session_id == "test:1"


class TestAskOpenClaw:
    @pytest.mark.asyncio
    async def test_successful_query(self):
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "Tables: users, orders, products\n"
        mock_result.stderr = ""

        with patch("src.agent.subprocess.run", return_value=mock_result):
            resp = await ask_openclaw("show tables", 12345)

        assert resp.success is True
        assert "Tables" in resp.text
        assert resp.session_id == "telegram:12345"

    @pytest.mark.asyncio
    async def test_empty_response(self):
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = ""
        mock_result.stderr = ""

        with patch("src.agent.subprocess.run", return_value=mock_result):
            resp = await ask_openclaw("test", 1)

        assert resp.success is True
        assert "empty reply" in resp.text

    @pytest.mark.asyncio
    async def test_error_response(self):
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stdout = ""
        mock_result.stderr = "connection refused"

        with patch("src.agent.subprocess.run", return_value=mock_result):
            resp = await ask_openclaw("test", 1)

        assert resp.success is False
        assert "connection refused" in resp.text

    @pytest.mark.asyncio
    async def test_timeout(self):
        with patch("src.agent.subprocess.run", side_effect=subprocess.TimeoutExpired(cmd="openclaw", timeout=5)):
            resp = await ask_openclaw("test", 1, timeout=5)

        assert resp.success is False
        assert "Timeout" in resp.text

    @pytest.mark.asyncio
    async def test_binary_not_found(self):
        with patch("src.agent.subprocess.run", side_effect=FileNotFoundError()):
            resp = await ask_openclaw("test", 1, command="/nonexistent")

        assert resp.success is False
        assert "not found" in resp.text

    @pytest.mark.asyncio
    async def test_unexpected_exception(self):
        with patch("src.agent.subprocess.run", side_effect=RuntimeError("oops")):
            resp = await ask_openclaw("test", 1)

        assert resp.success is False
        assert "oops" in resp.text

    @pytest.mark.asyncio
    async def test_custom_command(self):
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "ok"
        mock_result.stderr = ""

        with patch("src.agent.subprocess.run", return_value=mock_result) as mock_run:
            await ask_openclaw("test", 1, command="/usr/local/bin/oc")

        args = mock_run.call_args[0][0]
        assert args[0] == "/usr/local/bin/oc"

    @pytest.mark.asyncio
    async def test_session_id_in_command(self):
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "ok"
        mock_result.stderr = ""

        with patch("src.agent.subprocess.run", return_value=mock_result) as mock_run:
            await ask_openclaw("test", 42)

        args = mock_run.call_args[0][0]
        assert "telegram:42" in args
