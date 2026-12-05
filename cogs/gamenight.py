"""Game night reminders.

Pings @everyone in #general about game night twice:
  - on the Monday of the week it's happening
  - on the day itself

The bot finds game night on your server's Events tab: any upcoming event
with "game night" in its name. Create the event in Discord (it can repeat
weekly) and the bot takes care of the reminders.

Admins can type  @JakeBot gamenight  (or /gamenight) to see what the bot
found and when it will post.

Days and times follow the clock of the computer the bot runs on. The bot
only posts while it's running.
"""

import json
import logging
from datetime import datetime, time, timedelta
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands, tasks
from discord.utils import format_dt

# ---- Settings: change these to taste -------------------------------------
EVENT_NAME = "game night"  # events whose name contains this (capitals and spaces don't matter)
CHANNEL = "general"  # channel to post in
POST_HOUR = 10  # post at 10:00 in the morning (24-hour clock: 18 = 6 PM)

# {name} = event name, {weekday} = e.g. Friday, {time} = start time
# (shown in each person's own time zone), {link} = the event card
WEEK_MESSAGE = "@everyone 🎮 **{name}** is this {weekday} at {time}! {link}"
TODAY_MESSAGE = "@everyone 🎮 **{name}** is today at {time}! {link}"
# ---------------------------------------------------------------------------

# Remembers which reminders went out, so a restart doesn't post them twice.
SENT_FILE = Path(__file__).parent.parent / "data" / "announced.json"

PING_EVERYONE = discord.AllowedMentions(everyone=True, users=False, roles=False)

log = logging.getLogger(__name__)


def now() -> datetime:
    return datetime.now().astimezone()


def is_game_night(event: discord.ScheduledEvent) -> bool:
    def simplify(text: str) -> str:
        return text.lower().replace(" ", "")

    return event.status is discord.EventStatus.scheduled and simplify(EVENT_NAME) in simplify(event.name)


def planned_posts(event: discord.ScheduledEvent) -> list[tuple[str, str, datetime, datetime, str]]:
    """The reminders for one event: (id, label, post from, post until, message)."""
    start = event.start_time.astimezone()
    day = start.date()
    fields = {"name": event.name, "weekday": start.strftime("%A"), "time": format_dt(start, "t"), "link": event.url}

    def at(d, hour):
        return datetime.combine(d, time(hour)).astimezone()

    posts = []
    monday = day - timedelta(days=day.weekday())
    if monday != day:  # when game night is on a Monday, the day-of reminder covers it
        # If the bot is offline at POST_HOUR, it still posts when it comes back that Monday.
        end_of_monday = at(monday + timedelta(days=1), 0)
        posts.append(("week", "Monday reminder", at(monday, POST_HOUR), min(end_of_monday, start), WEEK_MESSAGE))
    # An event starting before POST_HOUR gets its reminder an hour before it starts.
    posts.append(("today", "Day-of reminder", min(at(day, POST_HOUR), start - timedelta(hours=1)), start, TODAY_MESSAGE))

    return [
        (f"{event.id}:{day.isoformat()}:{kind}", label, post_from, post_until, message.format(**fields))
        for kind, label, post_from, post_until, message in posts
    ]


class GameNight(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.sent = self.load_sent()
        self.warned: set[str] = set()  # problems already logged, so the log isn't flooded every minute

    async def cog_load(self) -> None:
        self.check.start()

    async def cog_unload(self) -> None:
        self.check.cancel()

    # ---- the reminders -----------------------------------------------------

    @tasks.loop(minutes=1)
    async def check(self) -> None:
        try:
            current = now()
            for guild in self.bot.guilds:
                for event in guild.scheduled_events:
                    if not is_game_night(event):
                        continue
                    for key, _, post_from, post_until, message in planned_posts(event):
                        if key not in self.sent and post_from <= current < post_until:
                            if await self.post(guild, message):
                                self.sent.add(key)
                                self.save_sent()
        except Exception:
            log.exception("Game night check failed")

    @check.before_loop
    async def before_check(self) -> None:
        await self.bot.wait_until_ready()

    async def post(self, guild: discord.Guild, message: str) -> bool:
        channel, problem = self.find_channel(guild)
        if channel is None:
            self.warn(f"{guild.id}:{problem}", f"Can't post the game night reminder in {guild.name}: {problem}")
            return False
        if not channel.permissions_for(guild.me).mention_everyone:
            self.warn(
                f"{guild.id}:ping",
                f"Posting the game night reminder in {guild.name} without the @everyone ping: "
                "give the bot's role the 'Mention @everyone, @here, and All Roles' permission",
            )
        try:
            await channel.send(message, allowed_mentions=PING_EVERYONE)
        except discord.HTTPException as error:
            self.warn(f"{guild.id}:send", f"Couldn't post the game night reminder in {guild.name}: {error}")
            return False
        log.info("Posted game night reminder in %s #%s", guild.name, channel.name)
        return True

    def find_channel(self, guild: discord.Guild) -> tuple[discord.TextChannel | None, str]:
        channel = discord.utils.get(guild.text_channels, name=CHANNEL)
        if channel is None:
            return None, f"there's no #{CHANNEL} channel"
        if not channel.permissions_for(guild.me).send_messages:
            return None, f"the bot isn't allowed to send messages in #{CHANNEL}"
        return channel, ""

    def warn(self, key: str, text: str) -> None:
        if key not in self.warned:
            self.warned.add(key)
            log.warning(text)

    # ---- remembering what was sent ------------------------------------------

    def load_sent(self) -> set[str]:
        try:
            return set(json.loads(SENT_FILE.read_text(encoding="utf-8")))
        except FileNotFoundError:
            return set()
        except ValueError:
            log.warning("%s is damaged; starting fresh", SENT_FILE)
            return set()

    def save_sent(self) -> None:
        SENT_FILE.parent.mkdir(exist_ok=True)
        SENT_FILE.write_text(json.dumps(sorted(self.sent), indent=2), encoding="utf-8")

    # ---- @JakeBot gamenight: check what the bot will do --------------------

    @commands.hybrid_command(name="gamenight", description="See when the game night reminders go out", hidden=True)
    @commands.guild_only()
    @commands.has_permissions(manage_guild=True)
    @app_commands.default_permissions(manage_guild=True)  # only admins see it in the / menu
    async def gamenight(self, ctx: commands.Context) -> None:
        events = sorted((e for e in ctx.guild.scheduled_events if is_game_night(e)), key=lambda e: e.start_time)
        if not events:
            await ctx.reply(
                f'I don\'t see any upcoming event with "{EVENT_NAME}" in its name. '
                "Create one on the server's Events tab and I'll remind everyone.",
                ephemeral=True,
            )
            return

        current = now()
        lines = []
        for event in events:
            lines.append(f"**{event.name}**: {format_dt(event.start_time, 'F')}")
            for key, label, post_from, post_until, _ in planned_posts(event):
                if key in self.sent:
                    status = "sent ✅"
                elif current < post_from:
                    status = f"{format_dt(post_from, 'f')} ({format_dt(post_from, 'R')})"
                elif current < post_until:
                    status = "posting within a minute"
                else:
                    status = "skipped (the bot was offline then, or the event was made later)"
                lines.append(f"- {label}: {status}")

        channel, problem = self.find_channel(ctx.guild)
        if channel is None:
            lines.append(f"\n⚠️ I can't post: {problem}.")
        else:
            lines.append(f"\nReminders go to {channel.mention}.")
            if not channel.permissions_for(ctx.guild.me).mention_everyone:
                lines.append(
                    "⚠️ I'm not allowed to ping @everyone there. Give my role the "
                    "**Mention @everyone, @here, and All Roles** permission."
                )

        await ctx.reply("\n".join(lines), ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(GameNight(bot))
