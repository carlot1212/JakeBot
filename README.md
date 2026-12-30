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
| `/stack` | `@JakeBot stack` | Plays today's Jake's Stack (see below) |
| `/stackscores` | `@JakeBot stackscores` | Shows today's Jake's Stack results and totals |
| `/play` | `@JakeBot play` | Opens a menu with all the daily games (see below) |
| `/play game:` | `@JakeBot play tune` | Opens one of the [eleven newer games](#more-daily-games) |
| `/gamescores game:` | `@JakeBot gamescores tune` | Shows today's results and totals for one of them |
| `/help` | `@JakeBot help` | Lists all commands |

Mention commands:
- The mention has to come **first**. `hey @JakeBot ping` is ignored.
- Capital letters don't matter.
- If the bot doesn't know a command, it says so and points you to `help`.
- In commands with several options, an option with spaces needs quotes, unless it's the last one. For example, with the template's `pick` command: `@JakeBot pick "ice cream" cake`

You don't need to turn on the Message Content intent for this. Discord always lets a bot read messages that mention it.

## Jake's Word

A daily word game. Everyone gets the same secret 5-letter word and 6 guesses to find it.

Type `/word` to play. It opens in a pop-out window, where you can type on a real keyboard or tap the one on screen. The window needs [some setup](#setting-up-the-pop-out-window) first, and nobody can play until that's done.

After each guess:

- 🟢 right letter, right spot
- 🟣 in the word, but in another spot
- ⚫ not in the word

The keyboard remembers what you've used: letters turn green or purple, and letters that aren't in the word fade.

Only you see your board. When you finish, the bot posts how you did in the channel without giving the word away, with a **Play** button for everyone else.

Good to know:
- The new word arrives at midnight Pacific time.
- Any letters count as a guess, even if they don't spell a real word.
- The bot picks each day's word at random, so nobody can look up what's coming, not even in the code.
- Scores are saved in `data/word_game.json`. Copy that file somewhere now and then if you'd hate to lose your streaks.
- To add or remove words, edit `games/words.txt`. To change the number of guesses, or have longer words on some days, edit the settings at the top of `games/word_game.py`. Restart the bot after changing settings.
- To play again on the same day while testing, type `/wordreset` (admins only). It picks a new word and clears everyone's guesses for today, including finished games. Earlier days stay as they are.

### Setting up the pop-out window

The window is a web page that the bot serves and Discord shows inside the app (Discord calls this an "Activity"). Discord needs an `https://` address to reach the bot. These steps use [Tailscale Funnel](https://tailscale.com/docs/features/tailscale-funnel), which gives a Mac one that stays the same. Only the game is reachable through it.

**1. Give the bot an address** (on the Mac that runs the bot)

1. Install [Tailscale](https://tailscale.com/download/mac) and sign in. Set it to open at login.
2. In Tailscale's **Settings**, find **CLI integration** → **Show me how** → **Install Now**.
3. In Terminal, run the command below. The first time, it gives you a link to approve Funnel.

   ```bash
   tailscale funnel --bg 8765
   ```

4. It prints an address like `https://your-mac.something.ts.net`. Copy it.

**2. Turn it on in Discord** ([Developer Portal](https://discord.com/developers/applications) → your app)

1. **OAuth2** → **Redirects**: add `https://127.0.0.1` and save. Discord requires one, but nothing uses it.
2. **OAuth2** → **Client Secret**: copy it (you may have to reset it to see it). On the Mac, add it to `.env`:

   ```
   DISCORD_CLIENT_SECRET=paste-it-here
   ```

3. **Activities** → **URL Mappings**: set the `/` prefix to your address, without `https://`.
4. **Activities** → **Settings**: turn on **Enable Activities**, and tick the platforms people play on (web/desktop, iOS, Android).

**3. Restart the bot** with `bash macos_service.sh restart`, then type `/word`.

**Who can open it:** Discord limits apps it hasn't verified. You can open the window, and so can people you add to the app as testers or put on its developer team, in servers with fewer than 25 members. Check [Discord's current rules](https://support-dev.discord.com/hc/en-us/articles/26576097154199-What-are-Verified-and-Unverified-Activities). Nobody else can play.

To turn all the games off, clear `DISCORD_CLIENT_SECRET` in `.env`, restart the bot and run `tailscale funnel reset`.

## Jake's Stack

A daily guessing game: how many of one thing make another, like bowling balls and a car. Everyone gets the same 4 questions, with 3 tries at each. Getting within 10% scores 3, 2 or 1 points depending on the try.

Type `/stack` to play. It opens in the same pop-out window as Jake's Word, so [set that up](#setting-up-the-pop-out-window) first. The **All games** button at the top of the window switches to the other games. When you finish, the bot posts your score in the channel without giving any answers away.

- New questions arrive at midnight Pacific time. With 20 questions in the list, they come around again after 5 days.
- To add questions or change the rules, edit the top of `games/stack_game.py` and restart the bot. Keep every answer under 100,000.
- Scores are saved in `data/stack_game.json`.

## More daily games

Eleven more games, each with a new puzzle every day at midnight Pacific time. Type `/play` for a menu with all of them, or `/play game:` to go straight to one. They open in the same pop-out window as Jake's Word, so [set that up](#setting-up-the-pop-out-window) first.

| Game | What you do | Best score |
|---|---|---|
| Jake's Chain | Link words that fit the theme by their last letters | 15 |
| Jake's Craft | Guess the secret Minecraft item by comparing crafting recipes | 6 |
| Jake's Critter | Find the hidden animal with yes-or-no questions | 10 |
| Jake's Leftovers | Pack 14 words into three groups, then link the two left over | 12 |
| Jake's Line-Up | Put eight things in order | 24 |
| Jake's Postcard | Work out which city a smudged postcard came from | 6 |
| Jake's Shelf | Put nine things in the right spots, using clues | 5 |
| Jake's Slice | Judge how much of each bake is left | 100 |
| Jake's Stretch | Name things. Longer answers score more | 50 |
| Jake's Tune | Play back a short tune by ear | 5 |
| Jake's Yard Sale | Work out five prices from the deals | 10 |

When someone finishes, the bot posts their score in the channel without giving anything away, with a **Play** button for everyone else. It also mentions a streak if they've played several days in a row. `/gamescores` shows today's results and everyone's totals.

- **Scores** are saved in `data/daily/`, one file for each game.
- **To change a game,** edit its folder in `games/daily/` and restart the bot. The settings are at the top of `game.py`. Most of the words, places and facts are in a file of their own, and the top of that file says how to add more.
- **Jake's Craft** has 282 items, with recipes checked against Minecraft Java Edition 26.1.2 and 26.4.1. After a big Minecraft update, check `recipes.txt` in its folder for changes. The pictures were drawn for this game, and it isn't an official Minecraft product.
- **To remove a game,** take its folder out of `games/daily/` and restart the bot.
- **To add a game,** make a folder with a `game.py`, `page.js` and `page.css`. The top of `games/daily_game.py` explains what goes in them, and the others are there to copy from.

### Midnight summary

Just after midnight Pacific time, when the new games arrive, the bot posts everyone's results from the day before. It covers all the games, including Jake's Word and Jake's Stack, with a 👑 for the best score in each and the number of days in a row that someone in the server has finished a game.

- It goes in the channel where someone last finished a game, or in `#general` if the bot can't post there. To always use the same channel, set `CHANNEL` at the top of `cogs/summary.py` and restart the bot.
- Nobody gets pinged, and it doesn't buzz anyone's phone.
- If nobody finished a game that day, there's no post.
- If the bot is off at midnight, it posts when it's back, as long as it's still the next day.
- To see how today's looks so far and where it will go, type `/summary` (admins only).

### Trying the games without Discord

This opens all the games in your browser, on this computer only. You get new puzzles each time you start it, and nothing is saved. It doesn't start the bot, so it's fine to use while the bot runs somewhere else. It does need the `.venv` folder from the bot's first start.

On Windows:

```powershell
.venv\Scripts\python -m games.preview
```

On a Mac:

```bash
.venv/bin/python -m games.preview
```

Then open http://127.0.0.1:8770, and press Ctrl+C in the terminal when you're done.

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
cogs/word.py      Jake's Word: commands and results
cogs/stack.py     Jake's Stack: commands and results
cogs/daily.py     the other daily games: commands and results
cogs/summary.py   the midnight summary of everyone's results
games/            the games' rules, word lists and pop-out window
games/daily/      a folder for each of the eleven newer games
cogs/_template.py copy this to add your own commands
.env              your token and server ID (secret - don't share)
data/             sent reminders, summaries and game scores (created by the bot)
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

The bot only connects *out* to Discord, so you don't need to open any ports on your router. (That's still true with the Jake's Word window: the tunnel takes care of it.)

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
- **A game says it can't open right now:** check the bot's log. It says why: no client secret, the window's port is taken, or Activities aren't turned on in the Developer Portal.
- **The Jake's Word window stays blank:** open your `ts.net` address in a browser. "This game runs inside Discord" means the tunnel works, so check the URL mapping. Anything else means the tunnel or the bot isn't running.
- **The window says Discord couldn't confirm who you are:** if the log says `invalid_client`, the client secret in `.env` is wrong.
- **Mac: `$'\r': command not found`:** the `.sh` file got Windows line endings while being copied. Fix it with `sed -i '' $'s/\r$//' *.sh`.
- **Mac: `CERTIFICATE_VERIFY_FAILED`:** the scripts already handle this. If you run `bot.py` some other way, use `start.sh` instead.
