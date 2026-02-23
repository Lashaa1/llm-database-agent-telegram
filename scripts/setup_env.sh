#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────
# setup_env.sh — Quick EC2 environment setup
# Installs Docker, PostgreSQL client, Python, and utilities
# ─────────────────────────────────────────────────────────
set -euo pipefail

echo "═══ Updating system packages ═══"
sudo apt update && sudo apt upgrade -y

echo "═══ Installing core utilities ═══"
sudo apt install -y \
    docker.io \
    docker-compose \
    postgresql-client \
    curl \
    git \
    python3 \
    python3-venv \
    python3-pip \
    jq \
    htop

echo "═══ Configuring Docker ═══"
sudo usermod -aG docker "$USER"
sudo systemctl enable docker
sudo systemctl start docker

echo "═══ Installing Node.js via nvm ═══"
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash
export NVM_DIR="$HOME/.nvm"
# shellcheck source=/dev/null
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
nvm install 22
nvm alias default 22

echo "═══ Installing pnpm ═══"
npm install -g pnpm

echo "═══ Setting up Python virtual environment ═══"
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "╔═══════════════════════════════════════════╗"
echo "║  ✅ Environment setup complete!           ║"
echo "║                                           ║"
echo "║  Next steps:                              ║"
echo "║  1. Log out and back in (for docker)      ║"
echo "║  2. cp .env.example .env && nano .env     ║"
echo "║  3. docker-compose up -d                  ║"
echo "║  4. source .venv/bin/activate             ║"
echo "║  5. python bridge.py                      ║"
echo "╚═══════════════════════════════════════════╝"
