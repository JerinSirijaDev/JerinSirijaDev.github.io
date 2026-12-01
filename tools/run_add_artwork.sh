#!/usr/bin/env bash
set -e

TOOLS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$TOOLS_DIR/.." && pwd)"

cd "$PROJECT_DIR"
exec "$PROJECT_DIR/.venv/bin/python" "$TOOLS_DIR/add_artwork.py"
