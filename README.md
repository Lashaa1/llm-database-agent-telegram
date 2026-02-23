# LLM Database Agent — Telegram

![hero](docs/images/hero_robot_agent.png)

![architecture](docs/images/architecture_pipeline.png)

![quality](docs/images/engineering_quality.png)

---

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?logo=telegram&logoColor=white)](https://core.telegram.org/bots)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17%20%2B%2016-4169E1?logo=postgresql&logoColor=white)](https://postgresql.org)
[![AWS](https://img.shields.io/badge/AWS-EC2-FF9900?logo=amazonec2&logoColor=white)](https://aws.amazon.com/ec2/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://docker.com)
[![Tests](https://img.shields.io/badge/Tests-29%20passed-34d399?logo=pytest&logoColor=white)](tests/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Talk to your database via Telegram.** Natural language → SQL translation powered by Gemini AI, OpenClaw agent framework, and dual PostgreSQL instances on AWS EC2.

---

## What This Does

Send a plain English message to your Telegram bot — the system translates it to SQL, executes it against PostgreSQL, and returns the results. No SQL knowledge required.

```
You:  "Show me all tables in the database"
Bot:  Tables found: ai_tool_insights, companies, documents, tools, ...
      (20 tables in postgres_ec2)
```

---

## Architecture

```
Telegram ←→ bridge.py ──→ OpenClaw Gateway ──→ Gemini AI ──→ PostgreSQL
  (user)     (aiogram)      (agent CLI)        (NL→SQL)      (Docker + System)
```

| Stage | Component | Role |
|-------|-----------|------|
| **1** | Telegram | User sends natural language query |
| **2** | bridge.py | Async bot receives message, applies access control |
| **3** | OpenClaw | Agent framework processes the query |
| **4** | Gemini AI | Translates natural language → SQL |
| **5** | PostgreSQL | Executes SQL, returns results |
| **6** | bridge.py | Formats and sends results back to Telegram |

---

## Quick Start

### Prerequisites

- AWS EC2 instance (Ubuntu 22.04+) with SSH access
- Telegram bot token from [@BotFather](https://t.me/botfather)
- Google AI Studio API key for Gemini

### 1. Clone & Setup

```bash
git clone https://github.com/Lashaa1/llm-database-agent-telegram.git
cd llm-database-agent-telegram
bash scripts/setup_env.sh
```

### 2. Configure

```bash
cp .env.example .env
nano .env  # Fill in your tokens
```

### 3. Start PostgreSQL

```bash
docker-compose up -d
```

### 4. Install & Configure OpenClaw

```bash
git clone https://github.com/clawdbot/clawdbot.git ~/openclaw
cd ~/openclaw && pnpm install && pnpm build
pnpm openclaw doctor --fix
pnpm openclaw configure  # Select Google → Gemini
```

Add your databases as data sources:

```bash
# Docker PostgreSQL (port 5432)
pnpm openclaw datasource add aws_postgres_docker \
  --type postgres --host 127.0.0.1 --port 5432 \
  --database docker_db --username docker_user \
  --password 'MyStrongPassword123!'

# System PostgreSQL (port 5433)
pnpm openclaw datasource add aws_postgres_ec2 \
  --type postgres --host 127.0.0.1 --port 5433 \
  --database my_target_db --username postgres \
  --password 'MyStrongPassword123!'
```

### 5. Run the Bot

```bash
source .venv/bin/activate
python bridge.py
```

In a separate terminal, ensure the OpenClaw Gateway is running:

```bash
cd ~/openclaw && pnpm openclaw gateway start
```

### 6. Test

Send a message to your bot in Telegram:

- `"Show tables in aws_postgres_ec2"`
- `"How many rows in the companies table?"`
- `"Run SQL: SELECT now()"`

---

## Database Migration (GCP → AWS)

### 1. Create a dump on GCP

```bash
pg_dump -U <user> -h <gcp_host> -d <db_name> -F c -f gcp_db_dump.dump
```

### 2. Transfer to EC2

```bash
scp -i "my-key.pem" gcp_db_dump.dump ubuntu@<EC2_IP>:/home/ubuntu/
```

### 3. Restore

```bash
bash scripts/restore_db.sh /home/ubuntu/gcp_db_dump.dump
```

---

## Dual PostgreSQL Setup

| Instance | Version | Port | Purpose |
|----------|---------|------|---------|
| **Docker** | PostgreSQL 17 | 5432 | Isolated workloads, portable |
| **System** | PostgreSQL 16 | 5433 | OS-level integration, migrated data |

Both are registered as separate OpenClaw datasources. The AI agent routes queries to the correct instance based on the datasource name.

---

## LLM Provider Options

OpenClaw supports multiple AI providers. Choose based on your needs:

| Provider | Model | Cost | Best For |
|----------|-------|------|----------|
| 🟢 **Google Gemini** | gemini-2.0-flash | Free tier | Prototyping, experimentation |
| 🔵 **Anthropic Claude** | claude-3.7-sonnet | ~$3/M tokens | SQL, agents, production |
| 🟠 **OpenAI** | gpt-4 | ~$30/M tokens | Complex reasoning |

**Recommended for this project:** Gemini 2.0 Flash (free) for development, Claude Sonnet for production.

---

## AWS Infrastructure

[![EC2 Instance](docs/images/ec2_my_bot_server.png)](docs/images/ec2_my_bot_server.png)

*EC2 instance `my-bot-server` (c7i-flex.large, eu-north-1b) running the bot, OpenClaw, and dual PostgreSQL.*

### Security Recommendations

- Configure Security Groups: allow SSH only from your IP
- Use SSH tunnels for local development
- Store all secrets in `.env` (never commit to Git)
- Set strong PostgreSQL passwords in `pg_hba.conf`
- Regularly backup databases

---

## Live Demo

[![Telegram Bot Demo](docs/images/telegram_bot_demo.png)](docs/images/telegram_bot_demo.png)

*Left: SSH session running `bridge.py`. Right: Telegram bot responding with database table listings.*

---

## Project Structure

```
llm-database-agent-telegram/
├── bridge.py                     # Entry point — starts the Telegram bot
├── Dockerfile                    # Bot container image
├── docker-compose.yml            # PostgreSQL + Bot orchestration
├── requirements.txt              # Production dependencies
├── requirements-dev.txt          # Development dependencies (pytest)
├── .env.example                  # Environment variables template
├── .gitignore                    # Git exclusions
├── LICENSE                       # MIT License
│
├── src/                          # Application modules
│   ├── __init__.py
│   ├── config.py                 # Configuration management (dataclasses)
│   ├── agent.py                  # OpenClaw subprocess interface
│   └── handlers.py               # Telegram message handlers
│
├── tests/                        # Test suite (29 tests)
│   ├── conftest.py               # Shared fixtures
│   ├── test_config.py            # Config parsing & validation tests
│   ├── test_agent.py             # Agent subprocess & error handling tests
│   └── test_handlers.py          # Message splitting & response tests
│
├── scripts/
│   ├── setup_env.sh              # One-command EC2 environment setup
│   └── restore_db.sh             # Database dump restoration
│
├── docs/
│   ├── architecture_decisions.md # 6 ADRs (design rationale)
│   └── images/                   # Visualizations & screenshots
│       ├── hero_robot_agent.png
│       ├── architecture_pipeline.png
│       ├── engineering_quality.png
│       ├── aws_console_home.png
│       ├── ec2_my_bot_server.png
│       └── telegram_bot_demo.png
│
└── .github/
    └── workflows/
        └── ci.yml                # GitHub Actions: test + lint + docker
```

---

## Running Tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -v
```

```
tests/test_agent.py      ✅ 12 passed  (subprocess, timeout, error handling)
tests/test_config.py     ✅ 13 passed  (parsing, validation, edge cases)
tests/test_handlers.py   ✅  4 passed  (message splitting, boundaries)
─────────────────────────────────────────
                         29 passed in 5s
```

---

## Connecting Gemini AI

1. Get an API key from [Google AI Studio](https://aistudio.google.com/app/projects)
2. Run `openclaw configure` → select **google**
3. Complete the OAuth flow (use SSH port forwarding if on EC2):
   ```bash
   ssh -L 8085:localhost:8085 -i "my-key.pem" ubuntu@<EC2_IP>
   ```
4. Open the OAuth URL in your local browser to authenticate

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Bot doesn't respond | Check `ALLOWED_CHAT_ID` matches your Telegram chat ID |
| OpenClaw timeout | Increase `OPENCLAW_TIMEOUT` in `.env` (default: 300s) |
| Gateway not running | `pnpm openclaw gateway start` in a separate terminal |
| Docker PG won't start | Check port 5432 isn't occupied: `sudo lsof -i :5432` |
| OAuth redirect fails | Use SSH port forwarding (`-L 8085:localhost:8085`) |
| Permission denied | Run `chmod +x scripts/*.sh` |

---

## Roadmap

- [ ] Multi-user access with role-based permissions
- [ ] Web dashboard for query history
- [ ] Query result caching (Redis)
- [ ] Scheduled reports via Telegram
- [ ] Support for MySQL / MongoDB datasources
- [ ] Webhook mode (replace polling for production)

---

## License

This project is distributed under the [MIT License](LICENSE).
