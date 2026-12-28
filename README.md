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

## Using commands

Every command works two ways:

- **Slash command:** type `/`, pick the command from the menu, fill in its options, press Enter.
- **Mention the bot:** start your message with `@JakeBot` (pick the bot from the @ list), then the command and its options: `@JakeBot roll 20`

| Slash | Mention | What it does |
|---|---|---|
| `/ping` | `@JakeBot ping` | Replies with the bot's latency |
| `/hello` | `@JakeBot hello` | Greets you |
| `/echo message:` | `@JakeBot echo hi everyone` | Repeats what you type |
| `/roll sides:` | `@JakeBot roll 20` | Rolls a dice (6 sides if you leave the number out) |
| `/word` | `@JakeBot word` | Plays today's word game (see below) |
| `/wordscores` | `@JakeBot wordscores` | Shows today's results and everyone's totals |
| `/help` | `@JakeBot help` | Lists all commands |

Mention commands:
- The mention has to come **first**. `hey @JakeBot ping` is ignored.
- Capital letters don't matter.
- If the bot doesn't know a command, it says so and points you to `help`.
- In commands with several options, an option with spaces needs quotes, unless it's the last one. For example, with the template's `pick` command: `@JakeBot pick "ice cream" cake`

You don't need to turn on the Message Content intent for this. Discord always lets a bot read messages that mention it.

## Jake's Word

A daily word game. Everyone gets the same secret 5-letter word and 7 guesses to find it.

Type `/word`, then click **Guess**. After each guess:

- 🟢 right letter, right spot
- 🟣 in the word, but in another spot
- ⚫ not in the word

Only you see your board. When you finish, the bot posts how you did in the channel without giving the word away, with a **Play** button for everyone else.

Good to know:
- The new word arrives at midnight Pacific time.
- Any letters count as a guess, even if they don't spell a real word.
- The bot picks each day's word at random, so nobody can look up what's coming, not even in the code.
- Scores are saved in `data/word_game.json`. Copy that file somewhere now and then if you'd hate to lose your streaks.
- To add or remove words, edit `games/words.txt`. To change the number of guesses, or have longer words on some days, edit the settings at the top of `games/word_game.py`. Restart the bot after changing settings.

## Event reminders

The bot pings `@everyone` in `#general` about every event on your server's Events tab, twice: at 10 AM Pacific time on the Monday of that week, and at 10 AM Pacific on the day itself.

1. **Create the event in Discord:** click the server name → **Create Event**. You can make it repeat weekly.
2. **Let the bot ping everyone:** Server Settings → **Roles** → JakeBot → turn on **Mention @everyone, @here, and All Roles**. Without it, the message shows `@everyone` but nobody gets notified.
3. **Check it:** type `@JakeBot reminders` (admins only). The bot shows the events it found and when each reminder will go out.

Good to know:
- The bot only posts while it's running. If it's off at 10 AM, it posts as soon as it's back, as long as it's still the same day and the event hasn't started.
- An event on a Monday gets one reminder that day, not two.
- An event at 10 AM or earlier would already have started by 10 AM that day, so it gets "is tomorrow at…" at 10 AM the day before instead. If the day before is the Monday, the Monday reminder covers it.
- An event created after its Monday only gets the second reminder.
- If you change an event, the reminders still to come use its new day, time and name. If you cancel it, they stop.
- Reminders always go by Pacific time (PST, or PDT in summer), whatever time zone the computer running the bot is set to. The event time in the message shows in each person's own time zone.
- To change the channel, the time, the time zone or the wording, or to only remind about some events, edit the settings at the top of `cogs/reminders.py` and restart the bot.

## Project layout

```
bot.py            starts the bot, loads cogs, syncs slash commands
cogs/general.py   the starter commands above
cogs/reminders.py event reminders
cogs/fun.py       joke commands
cogs/word.py      Jake's Word: commands and buttons
games/            Jake's Word: rules and word list
cogs/_template.py copy this to add your own commands
.env              your token and server ID (secret - don't share)
data/             sent reminders and word game scores (created by the bot)
start.bat         sets up and runs the bot on Windows
start.sh          sets up and runs the bot in a Mac/Linux Terminal
macos_service.sh  runs the bot in the background on a Mac, starting at boot
```

## Adding your own commands

1. Copy `cogs/_template.py` to a new file without the underscore, e.g. `cogs/fun.py`.
2. Edit the commands inside. The template has examples of text options, picking a user, mod-only commands and slow commands.
3. Restart the bot. Every file in `cogs/` (not starting with `_`) is loaded automatically.

Commands made with `@commands.hybrid_command` work as both `/name` and `@JakeBot name`, and show up in `help` automatically.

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

- **`@JakeBot something` does nothing:** make sure the bot is running and that the mention is the first thing in the message. When you type `@`, pick the bot itself (it has an **APP** tag), not a role with the same name.
- **Commands don't appear:** set `GUILD_ID` in `.env` and restart. Without it, commands are registered globally, which can take a while. You may also need to restart Discord (Ctrl+R).
- **`PrivilegedIntentsRequired` error:** you uncommented an intent in `bot.py` without turning it on in the Developer Portal (Bot tab → Privileged Gateway Intents).
- **`Improper token has been passed`:** the token in `.env` is wrong. Reset it in the Developer Portal and paste the new one.
- **Bot is online but says "The application did not respond":** check the bot's window for an error message (on the Mac service: `bash macos_service.sh logs`).
- **Mac: `$'\r': command not found`:** the `.sh` file got Windows line endings while being copied. Fix it with `sed -i '' $'s/\r$//' *.sh`.
- **Mac: `CERTIFICATE_VERIFY_FAILED`:** the scripts already handle this. If you run `bot.py` some other way, use `start.sh` instead.
