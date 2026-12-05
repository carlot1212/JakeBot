# Discord Bot

A starter Discord bot built with [discord.py](https://discordpy.readthedocs.io/), using slash commands.

## Setup

1. **Get your token:** [Developer Portal](https://discord.com/developers/applications) → your app → **Bot** → **Reset Token** → copy it.
2. **Paste it into `.env`** after `DISCORD_TOKEN=`. Never share this token.
3. *(Optional but recommended)* Put your server ID after `GUILD_ID=` so commands show up instantly.
   Discord → User Settings → Advanced → turn on **Developer Mode**, then right-click your server icon → **Copy Server ID**.
4. **Run it:** double-click `start.bat`. The first run installs everything; later runs start right away.

When you see `Logged in as ...` in the window, type `/` in your server and you'll see the bot's commands.

Close the window (or press Ctrl+C) to stop the bot.

## Commands included

| Command | What it does |
|---|---|
| `/ping` | Replies with the bot's latency |
| `/hello` | Greets you |
| `/echo message:` | Repeats what you type |
| `/help` | Lists all commands |

## Project layout

```
bot.py            starts the bot, loads cogs, syncs slash commands
cogs/general.py   the starter commands above
cogs/_template.py copy this to add your own commands
.env              your token and server ID (secret - don't share)
start.bat         sets up and runs the bot on Windows
start.sh          sets up and runs the bot in a Mac/Linux Terminal
macos_service.sh  runs the bot in the background on a Mac, starting at boot
```

## Adding your own commands

1. Copy `cogs/_template.py` to a new file without the underscore, e.g. `cogs/fun.py`.
2. Edit the commands inside.
3. Restart the bot. Every file in `cogs/` (not starting with `_`) is loaded automatically.

## Hosting on a Mac home server

The bot only connects *out* to Discord, so you don't need to open any ports on your router.

**1. Install Python 3.10 or newer** on the Mac. Use [Homebrew](https://brew.sh) (`brew install python`) or the installer from [python.org](https://www.python.org/downloads/macos/). The Python that comes with macOS is too old.

**2. Copy the bot folder to the Mac.** Put it inside a `bots` folder in your home folder, e.g. `~/bots/jake_bot`.
- Bring `.env` along (it has your token). Finder hides files that start with a dot: press **Cmd+Shift+.** to show them.
- Leave out `.venv` and `logs`. They get rebuilt on the Mac.
- **Don't** put it in Desktop, Documents, Downloads, iCloud Drive or an external drive. macOS blocks background services from reading those, and the install script will refuse.

**3. Test it** in Terminal. Press Ctrl+C to stop it once you see `Logged in as ...`:

```bash
cd ~/bots/jake_bot
bash start.sh
```

**4. Install it as a service** so it runs in the background, starts at boot and restarts if it crashes:

```bash
bash macos_service.sh install
```

It asks for your Mac password, then waits until the bot has logged in.

**Day to day:**

| Command | What it does |
|---|---|
| `bash macos_service.sh restart` | Restart after you change code or `.env` |
| `bash macos_service.sh status` | Is it running? Shows the last log lines |
| `bash macos_service.sh logs` | Watch the bot's output live (Ctrl+C stops watching, not the bot) |
| `bash macos_service.sh uninstall` | Stop it and remove the service. Your files stay |
| `bash macos_service.sh install` | Run again if you move the folder or change `requirements.txt` |

**Keep the Mac awake and booting on its own:**
- System Settings → **Energy** → turn on **Prevent automatic sleeping when the display is off** and **Start up automatically after a power failure**. On a laptop, look under **Battery → Options**.
- If **FileVault** is on, the Mac waits for your password at the boot screen after a restart, and the bot only starts once you've unlocked it.

**More bots:** give each bot its own folder in `~/bots` (with its own token) and run `bash macos_service.sh install` inside each one. Each folder gets its own service.

**Only run a bot in one place at a time.** If the same bot runs on your PC and on the Mac, both copies receive every command and they clash. Stop it on your PC once it's on the Mac, and don't run `start.sh` while the service is running.

## Troubleshooting

- **Commands don't appear:** set `GUILD_ID` in `.env` and restart. Without it, commands are registered globally, which can take a while. You may also need to restart Discord (Ctrl+R).
- **`PrivilegedIntentsRequired` error:** you uncommented an intent in `bot.py` without turning it on in the Developer Portal (Bot tab → Privileged Gateway Intents).
- **`Improper token has been passed`:** the token in `.env` is wrong. Reset it in the Developer Portal and paste the new one.
- **Bot is online but says "The application did not respond":** check the bot's window for an error message (on the Mac service: `bash macos_service.sh logs`).
- **Mac: `$'\r': command not found`:** the `.sh` file got Windows line endings while being copied. Fix it with `sed -i '' $'s/\r$//' *.sh`.
- **Mac: `CERTIFICATE_VERIFY_FAILED`:** the scripts already handle this. If you run `bot.py` some other way, use `start.sh` instead.
