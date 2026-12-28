"""Event reminders.

Pings @everyone in #general about every upcoming event on your server's
Events tab, at 10 AM Pacific time:
  - on the Monday of the week it's happening
  - on the day itself (or the day before, for events at 10 AM or earlier)

Create the event in Discord (it can repeat weekly) and the bot takes care
of the reminders.

Admins can type  @JakeBot reminders  (or /reminders) to see which events
the bot found and when it will post.

The bot only posts while it's running.
"""

import json
import logging
from datetime import datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import discord
from discord import app_commands
from discord.ext import commands, tasks
from discord.utils import format_dt

# ---- Settings: change these to taste -------------------------------------
CHANNEL = "general"  # channel to post in
POST_HOUR = 10  # post at 10:00 in the morning (24-hour clock: 18 = 6 PM)
TIME_ZONE = "America/Los_Angeles"  # Pacific time: PST in winter, PDT in summer
ONLY_NAMED = ""  # "" = every event. Put e.g. "game night" to only remind about events with that in their name

# {name} = event name, {weekday} = e.g. Friday, {time} = start time
# (shown in each person's own time zone), {link} = the event card
WEEK_MESSAGE = "@everyone 📅 **{name}** is this {weekday} at {time}! {link}"
TODAY_MESSAGE = "@everyone 📅 **{name}** is today at {time}! {link}"
# Events at POST_HOUR or earlier would already have started by then, so they
# get this one at POST_HOUR the day before instead.
TOMORROW_MESSAGE = "@everyone 📅 **{name}** is tomorrow at {time}! {link}"
# ---------------------------------------------------------------------------

# Remembers which reminders went out, so a restart doesn't post them twice.
SENT_FILE = Path(__file__).parent.parent / "data" / "announced.json"

PING_EVERYONE = discord.AllowedMentions(everyone=True, users=False, roles=False)

log = logging.getLogger(__name__)

try:
    ZONE = ZoneInfo(TIME_ZONE)
except ZoneInfoNotFoundError:
    # Happens on Windows without the tzdata package (pip install -r requirements.txt).
    log.warning("Don't know the time zone %r; using this computer's clock instead", TIME_ZONE)
    ZONE = None  # astimezone(None) = the computer's own time zone


def now() -> datetime:
    return datetime.now().astimezone(ZONE)


def gets_reminders(event: discord.ScheduledEvent) -> bool:
    if event.status is not discord.EventStatus.scheduled:
        return False  # already started, finished or cancelled

    def simplify(text: str) -> str:
        return text.lower().replace(" ", "")

    return simplify(ONLY_NAMED) in simplify(event.name)  # always true when ONLY_NAMED is ""


def planned_posts(event: discord.ScheduledEvent) -> list[tuple[str, str, datetime, datetime, str]]:
    """The reminders for one event: (id, label, post from, post until, message)."""
    start = event.start_time.astimezone(ZONE)
    day = start.date()
    fields = {"name": event.name, "weekday": start.strftime("%A"), "time": format_dt(start, "t"), "link": event.url}

    def at(d, hour):
        moment = datetime.combine(d, time(hour), tzinfo=ZONE)
        return moment if ZONE else moment.astimezone()

    def end_of(d):
        return min(at(d + timedelta(days=1), 0), start)

    # Each reminder can go out from POST_HOUR until the end of that day (or
    # until the event starts), so if the bot is offline at POST_HOUR it still
    # posts when it comes back.
    #
    # The first item is what gets remembered as sent. The Monday reminder is
    # remembered by week, so moving an event to another day that week doesn't
    # ping everyone a second time.
    posts = []
    monday = day - timedelta(days=day.weekday())
    day_before = day - timedelta(days=1)
    monday_key = f"{monday}:week"
    if at(day, POST_HOUR) < start:
        posts.append((f"{day}:today", "Day-of reminder", at(day, POST_HOUR), start, TODAY_MESSAGE))
    elif day_before != monday:
        posts.append(
            (f"{day}:day-before", "Day-before reminder", at(day_before, POST_HOUR), end_of(day_before), TOMORROW_MESSAGE)
        )
    else:  # early on a Tuesday: the Monday reminder is the only one, so it has to go out for this day
        monday_key = f"{day}:day-before"
    if monday != day:  # an event on a Monday just gets the day-of reminder
        posts.insert(0, (monday_key, "Monday reminder", at(monday, POST_HOUR), end_of(monday), WEEK_MESSAGE))

    return [
        (f"{event.id}:{key}", label, post_from, post_until, message.format(**fields))
        for key, label, post_from, post_until, message in posts
    ]


class Reminders(commands.Cog):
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
                    if not gets_reminders(event):
                        continue
                    for key, _, post_from, post_until, message in planned_posts(event):
                        if key not in self.sent and post_from <= current < post_until:
                            if await self.post(guild, message):
                                self.sent.add(key)
                                self.save_sent()
        except Exception:
            log.exception("Event reminder check failed")

    @check.before_loop
    async def before_check(self) -> None:
        await self.bot.wait_until_ready()

    async def post(self, guild: discord.Guild, message: str) -> bool:
        channel, problem = self.find_channel(guild)
        if channel is None:
            self.warn(f"{guild.id}:{problem}", f"Can't post event reminders in {guild.name}: {problem}")
            return False
        if not channel.permissions_for(guild.me).mention_everyone:
            self.warn(
                f"{guild.id}:ping",
                f"Posting event reminders in {guild.name} without the @everyone ping: "
                "give the bot's role the 'Mention @everyone, @here, and All Roles' permission",
            )
        try:
            await channel.send(message, allowed_mentions=PING_EVERYONE)
        except discord.HTTPException as error:
            self.warn(f"{guild.id}:send", f"Couldn't post an event reminder in {guild.name}: {error}")
            return False
        log.info("Posted event reminder in %s #%s", guild.name, channel.name)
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

    # ---- @JakeBot reminders: check what the bot will do --------------------

    @commands.hybrid_command(name="reminders", description="See when the event reminders go out", hidden=True)
    @commands.guild_only()
    @commands.has_permissions(manage_guild=True)
    @app_commands.default_permissions(manage_guild=True)  # only admins see it in the / menu
    async def reminders(self, ctx: commands.Context) -> None:
        events = sorted((e for e in ctx.guild.scheduled_events if gets_reminders(e)), key=lambda e: e.start_time)
        if not events:
            which = f'with "{ONLY_NAMED}" in the name' if ONLY_NAMED else "on the Events tab"
            await ctx.reply(
                f"I don't see any upcoming events {which}. Create one and I'll remind everyone.",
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

        # Where it posts, and any problem, goes first so it never gets cut off below.
        channel, problem = self.find_channel(ctx.guild)
        if channel is None:
            notes = [f"⚠️ I can't post: {problem}."]
        else:
            notes = [f"Reminders go to {channel.mention}."]
            if not channel.permissions_for(ctx.guild.me).mention_everyone:
                notes.append(
                    "⚠️ I'm not allowed to ping @everyone there. Give my role the "
                    "**Mention @everyone, @here, and All Roles** permission."
                )

        # Discord messages max out at 2000 characters; a busy Events tab can go past that.
        text = "\n".join(notes + [""] + lines)
        if len(text) > 2000:
            text = text[:1990].rsplit("\n", 1)[0] + "\n…"
        await ctx.reply(text, ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Reminders(bot))
