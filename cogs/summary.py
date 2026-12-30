"""The midnight summary: everyone's results from the day's games.

Just after midnight Pacific time, when the new games arrive, the bot posts how
everyone did the day before, with a crown for the best score in each game. It
goes in the channel where someone last finished a game. If nobody finished one
that day, there's no post.

Admins can type  @JakeBot summary  (or /summary) to see how today's looks so
far and where it will go.

If the bot is off at midnight, it posts when it's back, as long as it's still
the next day.
"""

import json
import logging
import os
from datetime import date, timedelta
from itertools import groupby
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands, tasks
from discord.utils import escape_markdown, format_dt

from cogs.daily import MENU, play_view
from games.stack_game import TRIES
from games.word_game import MAX_GUESSES, next_word_at, today

# ---- Settings: change these to taste -------------------------------------
CHANNEL = ""  # channel to post in, like "games". "" = wherever someone last finished a game
FALLBACK = "general"  # used when CHANNEL is "" and nobody has finished a game in a channel yet
SHOWN = 10  # players listed for each game. The rest are counted as "and 3 more"
# ---------------------------------------------------------------------------

# Remembers where people play and which days were posted, so a restart doesn't post one twice.
SAVE_FILE = Path(__file__).parent.parent / "data" / "summary.json"

MOST_IN_FIELD, MOST_IN_EMBED = 1024, 6000  # Discord's limits, in characters

log = logging.getLogger(__name__)

# A finished game: (player's name, score like "3/6", whether it's worth a crown)
Result = tuple[str, str, bool]


def scoreboard(results: list[Result], shown: int) -> str:
    """Players with the same score share a line, best first, like "👑 3/6: Ana, Ben"."""
    lines = []
    for place, (score, group) in enumerate(groupby(results[:shown], key=lambda r: r[1])):
        group = list(group)
        crown = "👑 " if place == 0 and group[0][2] else ""
        lines.append(f"{crown}**{score}**: {', '.join(escape_markdown(name) for name, _, _ in group)}")
    if len(results) > shown:
        lines.append(f"and {len(results) - shown} more")
    return "\n".join(lines)


class Summary(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.since = today().isoformat()  # the first day that gets a summary, so turning this on doesn't post an old one
        self.channels: dict[str, int] = {}  # server ID -> the channel where someone last finished a game
        self.posted: dict[str, str] = {}  # server ID -> the last day that was posted, like "2027-01-04"
        self.warned: set[str] = set()  # problems already logged, so the log isn't flooded every minute
        self.load()

    async def cog_load(self) -> None:
        self.check.start()

    async def cog_unload(self) -> None:
        self.check.cancel()

    # ---- the results ----------------------------------------------------------

    def results(self, guild: int, day: date) -> dict[str, list[Result]]:
        """Each game that someone in the server finished that day, and how everyone did, best first."""
        games: dict[str, list[Result]] = {}
        if word := self.bot.get_cog("Word"):
            games["🔤 Jake's Word"] = [
                (name, f"{guesses or 'X'}/{MAX_GUESSES}", guesses is not None)
                for name, guesses in word.game.results_on(day, guild)
            ]
        if stack := self.bot.get_cog("Stack"):
            games["🥞 Jake's Stack"] = [
                (name, f"{points}/{len(stack.game.questions_on(day)) * TRIES}", points > 0)
                for name, points in stack.game.results_on(day, guild)
            ]
        if daily := self.bot.get_cog("Daily"):
            for game in daily.games.values():
                games[f"{game.icon} {game.name}"] = [
                    (name, f"{points}/{most}", points > 0) for name, points, most in game.results_on(day, guild)
                ]
        return {title: results for title, results in games.items() if results}

    def streak(self, guild: int, day: date) -> int:
        """Days in a row, up to this one, that someone in the server finished a game."""
        count = 0
        while self.results(guild, day):
            count += 1
            day -= timedelta(days=1)
        return count

    def embed(self, guild: int, day: date) -> discord.Embed | None:
        """Everyone's results for the day, or None if nobody finished a game."""
        games = self.results(guild, day)
        if not games:
            return None
        for shown in range(SHOWN, 0, -1):  # list fewer players if it's too long for Discord
            embed = discord.Embed(title=f"{day:%A, %B} {day.day}", color=discord.Color.gold())
            for title, results in games.items():
                embed.add_field(name=title, value=scoreboard(results, shown))
            if len(embed) <= MOST_IN_EMBED and all(len(field.value) <= MOST_IN_FIELD for field in embed.fields):
                break
        return embed

    # ---- posting ----------------------------------------------------------------

    @tasks.loop(minutes=1)
    async def check(self) -> None:
        day = today() - timedelta(days=1)
        for guild in self.bot.guilds:
            try:
                if self.since <= day.isoformat() and self.posted.get(str(guild.id), "") < day.isoformat():
                    await self.post(guild, day)
            except Exception:
                log.exception("The daily summary failed in %s", guild.name)

    @check.before_loop
    async def before_check(self) -> None:
        await self.bot.wait_until_ready()

    async def post(self, guild: discord.Guild, day: date) -> None:
        embed = self.embed(guild.id, day)
        if embed is None:
            return
        channel, problem = self.find_channel(guild)
        if channel is None:
            self.warn(f"{guild.id}:{problem}", f"Can't post the daily summary in {guild.name}: {problem}")
            return
        text = "Here are yesterday's results:"
        streak = self.streak(guild.id, day)
        if streak > 1:
            text = f"This server is on a **{streak}-day streak**! 🔥 {text}"
        try:
            # silent: it shows up as unread, but doesn't buzz anyone's phone at midnight.
            await channel.send(text, embed=embed, view=play_view(MENU), silent=True)
        except discord.HTTPException as error:
            self.warn(f"{guild.id}:send", f"Couldn't post the daily summary in {guild.name}: {error}")
            return
        self.posted[str(guild.id)] = day.isoformat()
        self.save()
        log.info("Posted the daily summary in %s #%s", guild.name, channel.name)

    def find_channel(self, guild: discord.Guild) -> tuple[discord.abc.Messageable | None, str]:
        """The channel to post in, or None and what's wrong."""
        name = CHANNEL.lstrip("#")
        if not name:
            channel = guild.get_channel_or_thread(self.channels.get(str(guild.id), 0))
            if channel is not None and self.can_post(channel):
                return channel, ""
            name = FALLBACK
        channel = discord.utils.get(guild.text_channels, name=name)
        if channel is None:
            return None, f"there's no #{name} channel"
        if not self.can_post(channel):
            return None, f"the bot needs the Send Messages and Embed Links permissions in #{name}"
        return channel, ""

    def can_post(self, channel: discord.abc.GuildChannel | discord.Thread) -> bool:
        can = channel.permissions_for(channel.guild.me)
        send = can.send_messages_in_threads if isinstance(channel, discord.Thread) else can.send_messages
        return can.view_channel and send and can.embed_links

    def warn(self, key: str, text: str) -> None:
        if key not in self.warned:
            self.warned.add(key)
            log.warning(text)

    @commands.Cog.listener()
    async def on_game_result(self, channel: discord.abc.GuildChannel | discord.Thread) -> None:
        """The window (games/word_window.py) just posted someone's result in this channel."""
        if self.channels.get(str(channel.guild.id)) != channel.id:
            self.channels[str(channel.guild.id)] = channel.id
            self.save()

    # ---- remembering --------------------------------------------------------------

    def load(self) -> None:
        try:
            saved = json.loads(SAVE_FILE.read_text(encoding="utf-8"))
            self.since, self.channels, self.posted = saved["since"], saved["channels"], saved["posted"]
        except FileNotFoundError:
            self.save()  # so the first day is remembered
        except (ValueError, KeyError, TypeError):
            log.warning("%s is damaged; starting fresh", SAVE_FILE)
            self.save()

    def save(self) -> None:
        SAVE_FILE.parent.mkdir(exist_ok=True)
        # Write a new file, then swap it in, so a crash halfway can't damage it.
        new = SAVE_FILE.with_suffix(".new")
        data = {"since": self.since, "channels": self.channels, "posted": self.posted}
        new.write_text(json.dumps(data, indent=1), encoding="utf-8")
        os.replace(new, SAVE_FILE)

    # ---- @JakeBot summary: check what the bot will post -----------------------------

    @commands.hybrid_command(name="summary", description="See tonight's summary of the games so far", hidden=True)
    @commands.guild_only()
    @commands.has_permissions(manage_guild=True)
    @app_commands.default_permissions(manage_guild=True)  # only admins see it in the / menu
    async def summary(self, ctx: commands.Context) -> None:
        channel, problem = self.find_channel(ctx.guild)
        when = format_dt(next_word_at(today()), "R")
        where = f"It goes out {when} in {channel.mention}." if channel else f"⚠️ I can't post it: {problem}."
        embed = self.embed(ctx.guild.id, today())
        if embed:
            await ctx.reply(f"Here's today's summary so far. {where}", embed=embed, ephemeral=True)
        else:
            await ctx.reply(f"Nobody has finished a game today, so there's nothing to post yet. {where}", ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Summary(bot))
