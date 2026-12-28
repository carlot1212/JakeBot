#!/bin/bash
# Run the bot in this Terminal window (macOS or Linux):   bash start.sh
# Press Ctrl+C to stop it. To run it in the background on a Mac, use macos_service.sh.
set -e
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import sys; sys.exit(sys.version_info < (3, 10))" 2>/dev/null; then
    echo "Python 3.10 or newer is needed. Install it with Homebrew (brew install python) or from python.org."
    exit 1
fi

if [[ ! -x .venv/bin/python ]]; then
    echo "Setting up for the first time..."
    python3 -m venv .venv
fi
if ! .venv/bin/python -c "import discord, dotenv, certifi, tzdata; discord.ui.LayoutView" 2>/dev/null; then
    .venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt
fi

# Python from python.org on macOS has no SSL certificates set up, which breaks the
# connection to Discord. Point it at the certificate bundle from the certifi package.
export SSL_CERT_FILE="${SSL_CERT_FILE:-$(.venv/bin/python -c 'import certifi; print(certifi.where())')}"

exec .venv/bin/python bot.py
