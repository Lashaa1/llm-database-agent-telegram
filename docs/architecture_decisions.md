# Architecture Decision Records

## ADR-001: Subprocess Bridge Pattern

**Status:** Accepted

**Context:** We need to connect a Telegram bot to the OpenClaw agent framework. OpenClaw provides a CLI interface (`openclaw agent --local --session-id ... -m ...`) but no native Python SDK.

**Decision:** Use Python's `subprocess.run()` to invoke the OpenClaw CLI from the Telegram bot handler. Each message spawns a subprocess with a chat-specific session ID.

**Consequences:**
- Simple integration — no need to reverse-engineer OpenClaw internals
- Session isolation via `--session-id` per Telegram chat
- 300s timeout prevents hung processes
- Trade-off: subprocess overhead (~100ms per call), acceptable for chat latency
- Allows swapping OpenClaw for any CLI-based agent

---

## ADR-002: Dual PostgreSQL Instances

**Status:** Accepted

**Context:** The project requires both isolated (Docker) and system-level (OS-integrated) PostgreSQL access for different workloads.

**Decision:** Run Docker PostgreSQL 17 on port 5432 and system PostgreSQL 16 on port 5433 on the same EC2 instance.

**Consequences:**
- Docker PG: isolated, portable, version-independent
- System PG: direct OS integration, pg_hba.conf fine-tuning
- Both registered as separate OpenClaw datasources
- Agent can route queries to either instance by name

---

## ADR-003: aiogram 3 for Telegram Integration

**Status:** Accepted

**Context:** Need an async Telegram bot framework compatible with Python 3.11+.

**Decision:** Use aiogram v3 (async/await native, Dispatcher pattern).

**Alternatives considered:**
- python-telegram-bot: Synchronous by default, heavier
- Telethon: More suited for user accounts, not bots
- Raw HTTP: Too low-level for production

**Consequences:**
- Native async — non-blocking I/O during OpenClaw subprocess calls
- Mature middleware/filter ecosystem
- Clean handler registration pattern

---

## ADR-004: Chat-ID Access Control

**Status:** Accepted

**Context:** The bot must restrict access to authorized users only.

**Decision:** Use `ALLOWED_CHAT_ID` environment variable with comma-separated Telegram chat IDs. Messages from unauthorized chats are silently dropped.

**Consequences:**
- Simple, effective for single-user or small-team deployments
- No database dependency for auth
- Easily extensible to role-based access in the future

---

## ADR-005: GCP → AWS Migration Strategy

**Status:** Accepted

**Context:** Database originally hosted on Google Cloud SQL needs to be migrated to AWS EC2.

**Decision:** Use `pg_dump` / `pg_restore` for offline migration via SCP transfer.

**Consequences:**
- Zero-downtime not required (development/staging workload)
- Full schema + data fidelity via custom-format dump
- Repeatable via `scripts/restore_db.sh`
- Alternative: AWS DMS for continuous replication (future consideration)

---

## ADR-006: Multi-LLM Provider Support

**Status:** Accepted

**Context:** OpenClaw supports multiple AI providers. We need flexibility to switch between them.

**Decision:** Document and pre-configure three LLM providers: Gemini (free tier), Claude Sonnet (recommended), and GPT-4 (alternative).

**Consequences:**
- Free experimentation via Gemini 2.0 Flash
- Production-grade reasoning via Claude Sonnet
- Easy provider switching through `openclaw configure`
- Cost optimization by choosing the right model per use case
