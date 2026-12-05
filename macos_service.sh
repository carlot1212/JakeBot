#!/bin/bash
# Run this bot as a background service on a Mac. It starts when the Mac boots
# (nobody needs to log in) and restarts by itself if it crashes.
#
#   bash macos_service.sh install     set up and start the service
#   bash macos_service.sh restart     restart after you change code or .env
#   bash macos_service.sh status      check whether it's running
#   bash macos_service.sh logs        watch the bot's output (Ctrl+C stops watching, not the bot)
#   bash macos_service.sh uninstall   stop the bot and remove the service
#
# Each bot folder gets its own service, named after the folder, so you can
# install several bots side by side.
set -euo pipefail

BOT_DIR="$(cd "$(dirname "$0")" && pwd)"
BOT_NAME="$(basename "$BOT_DIR" | tr -c 'A-Za-z0-9._\n-' '_')"
LABEL="local.discordbot.${BOT_NAME}"
PLIST="/Library/LaunchDaemons/${LABEL}.plist"
LOG_FILE="$BOT_DIR/logs/bot.log"
PYTHON="$BOT_DIR/.venv/bin/python"

die() { echo "Error: $*" >&2; exit 1; }

xml_escape() { printf '%s' "$1" | sed -e 's/&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g'; }

is_loaded() { sudo launchctl print "system/$LABEL" >/dev/null 2>&1; }

require_installed() { [[ -f "$PLIST" ]] || die "The service isn't installed yet. Run: bash macos_service.sh install"; }

unload() {
    if is_loaded; then
        sudo launchctl bootout "system/$LABEL" 2>/dev/null || true
        for _ in 1 2 3 4 5 6 7 8 9 10; do
            is_loaded || return 0
            sleep 1
        done
    fi
}

log_lines() { if [[ -f "$LOG_FILE" ]]; then wc -l < "$LOG_FILE" | tr -d ' '; else echo 0; fi; }

wait_for_login() {
    local before="$1"
    echo "Waiting for the bot to log in..."
    for _ in $(seq 1 30); do
        if tail -n +"$((before + 1))" "$LOG_FILE" 2>/dev/null | grep -q "Logged in as"; then
            echo
            tail -n +"$((before + 1))" "$LOG_FILE" | grep "Logged in as" | tail -n 1
            echo "The bot is running. It will start by itself whenever this Mac boots."
            return 0
        fi
        sleep 1
    done
    echo
    echo "The bot didn't log in within 30 seconds. Here's what it printed:"
    echo "------------------------------------------------------------------"
    if [[ -f "$LOG_FILE" ]] && [[ "$(log_lines)" -gt "$before" ]]; then
        tail -n +"$((before + 1))" "$LOG_FILE" | tail -n 20
    else
        echo "(nothing yet)"
    fi
    echo "------------------------------------------------------------------"
    echo "Fix the problem, then run: bash macos_service.sh restart"
    return 1
}

check_sleep() {
    local sleep_minutes
    sleep_minutes="$(pmset -g 2>/dev/null | awk '$1 == "sleep" { print $2; exit }')"
    if [[ -n "$sleep_minutes" && "$sleep_minutes" != "0" ]]; then
        echo
        echo "Heads up: this Mac is set to sleep after $sleep_minutes minutes, and the bot goes offline while it sleeps."
        echo "To keep it awake, turn on \"Prevent automatic sleeping when the display is off\" in"
        echo "System Settings > Energy (on a laptop: Battery > Options), or run:  sudo pmset -a sleep 0"
    fi
}

cmd_install() {
    case "$BOT_DIR/" in
        "$HOME/Desktop/"* | "$HOME/Documents/"* | "$HOME/Downloads/"* | "$HOME/Library/Mobile Documents/"* | /Volumes/*)
            die "macOS doesn't let background services use files in Desktop, Documents, Downloads,
iCloud Drive or external drives. Move this folder into your home folder first, for example:

    mkdir -p ~/bots && mv \"$BOT_DIR\" ~/bots/

then run this script again from its new place."
            ;;
    esac

    [[ -f "$BOT_DIR/.env" ]] || die "No .env file in $BOT_DIR. Copy it over from your PC.
(Finder hides files that start with a dot: press Cmd+Shift+. to show them.)"
    if grep -q "paste-your-bot-token-here" "$BOT_DIR/.env" || ! grep -Eq '^DISCORD_TOKEN=[^[:space:]]' "$BOT_DIR/.env"; then
        die "Put your bot token in .env first (after DISCORD_TOKEN=)."
    fi

    command -v python3 >/dev/null 2>&1 || die "Python isn't installed. Install it with Homebrew (brew install python) or from python.org."
    python3 -c "import sys; sys.exit(sys.version_info < (3, 10))" 2>/dev/null \
        || die "Python 3.10 or newer is needed. Install it with Homebrew (brew install python) or from python.org."

    if [[ ! -x "$PYTHON" ]]; then
        echo "Creating the Python environment..."
        python3 -m venv "$BOT_DIR/.venv"
    fi
    echo "Installing packages..."
    "$PYTHON" -m pip install -q --disable-pip-version-check -r "$BOT_DIR/requirements.txt"
    local cert_file
    cert_file="$("$PYTHON" -c 'import certifi; print(certifi.where())')"

    mkdir -p "$BOT_DIR/logs"
    local tmp
    tmp="$(mktemp)"
    cat > "$tmp" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>$LABEL</string>
    <key>UserName</key>
    <string>$(xml_escape "$(id -un)")</string>
    <key>ProgramArguments</key>
    <array>
        <string>$(xml_escape "$PYTHON")</string>
        <string>$(xml_escape "$BOT_DIR/bot.py")</string>
    </array>
    <key>WorkingDirectory</key>
    <string>$(xml_escape "$BOT_DIR")</string>
    <key>EnvironmentVariables</key>
    <dict>
        <key>PYTHONUNBUFFERED</key>
        <string>1</string>
        <key>SSL_CERT_FILE</key>
        <string>$(xml_escape "$cert_file")</string>
    </dict>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>ThrottleInterval</key>
    <integer>10</integer>
    <key>StandardOutPath</key>
    <string>$(xml_escape "$LOG_FILE")</string>
    <key>StandardErrorPath</key>
    <string>$(xml_escape "$LOG_FILE")</string>
</dict>
</plist>
EOF
    plutil -lint "$tmp" >/dev/null || { rm -f "$tmp"; die "The service file came out invalid. Please report this."; }

    echo "Installing the service. macOS will ask for your password."
    unload
    sudo install -m 644 -o root -g wheel "$tmp" "$PLIST"
    rm -f "$tmp"

    local before
    before="$(log_lines)"
    sudo launchctl enable "system/$LABEL"
    sudo launchctl bootstrap system "$PLIST"
    wait_for_login "$before" || true
    check_sleep
}

cmd_restart() {
    require_installed
    local before
    before="$(log_lines)"
    if is_loaded; then
        sudo launchctl kickstart -k "system/$LABEL"
    else
        sudo launchctl bootstrap system "$PLIST"
    fi
    wait_for_login "$before"
}

cmd_status() {
    require_installed
    if is_loaded; then
        local info
        info="$(sudo launchctl print "system/$LABEL")"
        if grep -q "state = running" <<<"$info"; then
            echo "$BOT_NAME is running ($(grep -m1 -E '^[[:space:]]*pid = ' <<<"$info" | tr -d '[:space:]'))."
        else
            echo "$BOT_NAME is installed but not running right now. It may be restarting after a crash."
        fi
    else
        echo "$BOT_NAME is installed but stopped. Start it with: bash macos_service.sh restart"
    fi
    echo
    echo "Last lines of the log:"
    tail -n 10 "$LOG_FILE" 2>/dev/null || echo "(no log yet)"
}

cmd_logs() {
    [[ -f "$LOG_FILE" ]] || die "No log yet at $LOG_FILE"
    tail -n 50 -f "$LOG_FILE"
}

cmd_uninstall() {
    require_installed
    echo "Removing the service. macOS may ask for your password."
    unload
    sudo rm -f "$PLIST"
    echo "Done. $BOT_NAME is stopped and won't start at boot anymore. Its files are untouched."
}

[[ "$(uname)" == "Darwin" ]] || die "This script is for macOS. On Windows use start.bat."
[[ $EUID -ne 0 ]] || die "Run this without sudo. It asks for your password when it needs it."

case "${1:-}" in
    install) cmd_install ;;
    restart) cmd_restart ;;
    status) cmd_status ;;
    logs) cmd_logs ;;
    uninstall) cmd_uninstall ;;
    *)
        echo "Usage: bash macos_service.sh install | restart | status | logs | uninstall"
        exit 1
        ;;
esac
