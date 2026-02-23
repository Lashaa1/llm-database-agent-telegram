"""OpenClaw agent interface — executes natural language queries via subprocess."""

import logging
import subprocess
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class AgentResponse:
    """Structured response from OpenClaw agent."""

    text: str
    success: bool
    session_id: str


def session_id_for_chat(chat_id: int) -> str:
    """Generate a deterministic session ID for a Telegram chat."""
    return f"telegram:{chat_id}"


async def ask_openclaw(
    text: str,
    chat_id: int,
    command: str = "openclaw",
    timeout: int = 300,
) -> AgentResponse:
    """Send a natural language query to OpenClaw and return the response.

    Args:
        text: The user's message (natural language query).
        chat_id: Telegram chat ID for session isolation.
        command: Path to the openclaw CLI binary.
        timeout: Maximum seconds to wait for a response.

    Returns:
        AgentResponse with the result text and success status.
    """
    sid = session_id_for_chat(chat_id)
    logger.info("Query from chat %d: %s", chat_id, text[:100])

    try:
        result = subprocess.run(
            [command, "agent", "--local", "--session-id", sid, "-m", text],
            capture_output=True,
            text=True,
            timeout=timeout,
        )

        if result.returncode == 0:
            output = (result.stdout or "").strip()
            response_text = output if output else "(empty reply from agent)"
            logger.info("Response for chat %d: %d chars", chat_id, len(response_text))
            return AgentResponse(text=response_text, success=True, session_id=sid)
        else:
            err = (result.stderr or "").strip()
            logger.error("OpenClaw error for chat %d: %s", chat_id, err[:200])
            return AgentResponse(
                text=f"OpenClaw error:\n{err}" if err else "Unknown OpenClaw error",
                success=False,
                session_id=sid,
            )

    except subprocess.TimeoutExpired:
        logger.error("OpenClaw timeout for chat %d after %ds", chat_id, timeout)
        return AgentResponse(
            text=f"❌ Timeout — OpenClaw did not respond within {timeout}s.",
            success=False,
            session_id=sid,
        )
    except FileNotFoundError:
        logger.error("OpenClaw binary not found: %s", command)
        return AgentResponse(
            text=f"❌ OpenClaw binary not found: {command}",
            success=False,
            session_id=sid,
        )
    except Exception as e:
        logger.exception("Unexpected error for chat %d", chat_id)
        return AgentResponse(
            text=f"System error: {e}",
            success=False,
            session_id=sid,
        )
