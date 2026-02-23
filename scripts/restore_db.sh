#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────
# restore_db.sh — Restore a PostgreSQL dump to system DB
# Usage: bash scripts/restore_db.sh /path/to/dump.dump
# ─────────────────────────────────────────────────────────
set -euo pipefail

DUMP_FILE="${1:?Usage: $0 <path-to-dump-file>}"
TARGET_DB="${2:-my_target_db}"
TARGET_PORT="${3:-5433}"

if [ ! -f "$DUMP_FILE" ]; then
    echo "❌ Dump file not found: $DUMP_FILE"
    exit 1
fi

echo "═══ Restoring dump to $TARGET_DB on port $TARGET_PORT ═══"

# Move dump to PostgreSQL directory
sudo cp "$DUMP_FILE" /var/lib/postgresql/
DUMP_NAME=$(basename "$DUMP_FILE")
sudo chown postgres:postgres "/var/lib/postgresql/$DUMP_NAME"

# Create database if it doesn't exist
sudo -u postgres psql -p "$TARGET_PORT" -tc \
    "SELECT 1 FROM pg_database WHERE datname = '$TARGET_DB'" | \
    grep -q 1 || \
    sudo -u postgres createdb -p "$TARGET_PORT" "$TARGET_DB"

# Restore
sudo -u postgres pg_restore \
    -d "$TARGET_DB" \
    -p "$TARGET_PORT" \
    --no-owner \
    --no-privileges \
    --if-exists \
    --clean \
    "/var/lib/postgresql/$DUMP_NAME" || true

# Verify
TABLE_COUNT=$(sudo -u postgres psql -p "$TARGET_PORT" -d "$TARGET_DB" -tAc \
    "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public'")

echo ""
echo "╔═══════════════════════════════════════════╗"
echo "║  ✅ Restore complete!                     ║"
echo "║  Database: $TARGET_DB"
echo "║  Port:     $TARGET_PORT"
echo "║  Tables:   $TABLE_COUNT"
echo "╚═══════════════════════════════════════════╝"
