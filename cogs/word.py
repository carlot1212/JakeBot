"""Jake's Word: a daily word game.

Everyone gets the same secret word each day. Guesses are private. When you
finish, the bot posts how you did in the channel without giving the word away.

You play in a pop-out window, which needs some setup first (see the README).

  /word          play today's word
  /wordscores    today's results and everyone's totals
  /wordreset     new word for today, for testing (admins only)

The rules, and settings like the number of guesses, are in games/word_game.py.
The words are in games/words.txt. The window is in games/word_window.py.
Jake's Stack (cogs/stack.py) opens in the same window.
"""

import logging
import os
from datetime import date
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands
from discord.utils import escape_markdown

from games.word_game import HIT, MAX_GUESSES, MISS, NEAR, WordGame, check, today
from games.word_window import PORT, WordWindow

# ---- Settings: change these to taste -------------------------------------
NAME = "Jake's Word"
SYMBOLS = {HIT: "🟢", NEAR: "🟣", MISS: "⚫"}
# ---------------------------------------------------------------------------

SAVE_FILE = Path(__file__).parent.parent / "data" / "word_game.json"

log = logging.getLogger(__name__)


def title(day: date) -> str:
    return f"{NAME} · {day:%A, %B} {day.day}"


def circles(guess: str, word: str) -> str:
    return " ".join(SYMBOLS[mark] for mark in check(guess, word))


class PlayView(discord.ui.View):
    """The Play button on public messages."""

    def __init__(self, cog: "Word") -> None:
        super().__init__(timeout=None)  # with a custom_id, this keeps the button working after a restart
        self.cog = cog

    @discord.ui.button(label="Play", style=discord.ButtonStyle.primary, custom_id="word:play")
    async def play(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        await self.cog.open(interaction)


class Word(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.game = WordGame(SAVE_FILE)
        self.window: WordWindow | None = None  # None if it isn't set up or couldn't start

    async def cog_load(self) -> None:
        # Makes the Play button on messages from before a restart work.
        self.bot.add_view(PlayView(self))

        secret = os.getenv("DISCORD_CLIENT_SECRET", "").strip()
        if not secret:
            log.warning("Nobody can play the games: there's no DISCORD_CLIENT_SECRET in .env")
            return
        window = WordWindow(self, secret)
        try:
            await window.start()
        except OSError as error:
            log.error("Nobody can play the games: the window can't use port %d: %s", PORT, error)
            return
        self.window = window
        log.info("The game window is ready on port %d", PORT)

    async def cog_unload(self) -> None:
        if self.window:
            await self.window.stop()

    # ---- playing ----------------------------------------------------------------

    async def open(self, interaction: discord.Interaction, game: str = "word", name: str = NAME) -> None:
        """Open the window on a game ("word" or "stack"), or say so if it can't be opened."""
        if self.window:
            self.window.wants[interaction.user.id] = game
            try:
                await interaction.response.launch_activity()
                return
            except discord.HTTPException as error:
                # Most likely Activities aren't turned on in the Developer Portal.
                log.warning("Discord wouldn't open the %s window: %s", name, error)
        await interaction.response.send_message(f"{name} can't open right now. Try again later.", ephemeral=True)

    # ---- what people see ------------------------------------------------------

    def result(self, player: int, name: str, day: date) -> dict:
        """The message that tells the channel how someone did, without showing any letters."""
        word, guesses = self.game.word_on(day), self.game.guesses(day, player)
        name = escape_markdown(name)
        if self.game.is_solved(day, player):
            text = f"**{name}** got today's {len(word)}-letter word in **{len(guesses)}/{MAX_GUESSES}**"
            streak = self.game.streak(day, player)
            if streak > 1:
                text += f" · 🔥 {streak} days in a row"
        else:
            text = f"**{name}** didn't get today's {len(word)}-letter word"
        text = "\n".join([text, *(circles(guess, word) for guess in guesses)])
        return {"content": text, "view": PlayView(self)}

    # ---- commands -------------------------------------------------------------

    @commands.hybrid_command(name="word", description=f"Play {NAME}, the daily word game")
    @commands.guild_only()
    async def word(self, ctx: commands.Context) -> None:
        if ctx.interaction:
            await self.open(ctx.interaction)
        else:
            # Replies to an @mention can't be private, so give everyone a button instead.
            length = len(self.game.word_on(today()))
            await ctx.send(f"**{title(today())}**\nToday's word has {length} letters.", view=PlayView(self))

    @commands.hybrid_command(name="wordscores", description=f"See today's results and the {NAME} standings")
    @commands.guild_only()
    async def wordscores(self, ctx: commands.Context) -> None:
        day = today()
        embed = discord.Embed(title=f"{NAME} scores", color=discord.Color.blurple())

        results = [
            f"{escape_markdown(name)} **{score or 'X'}/{MAX_GUESSES}**"
            for name, score in self.game.results_on(day, ctx.guild.id)
        ]
        embed.add_field(name="Today", value=shorten(results) or "Nobody has finished today's word yet.", inline=False)

        rows = []
        for place, row in enumerate(self.game.standings(day, ctx.guild.id)[:10], start=1):
            text = f"{place}. **{escape_markdown(row['name'])}** solved {row['solved']} of {row['played']}"
            if row["average"]:
                text += f" · {row['average']:.1f} guesses on average"
            if row["streak"] > 1:
                text += f" · 🔥 {row['streak']}"
            rows.append(text)
        if rows:
            embed.add_field(name="All time", value=shorten(rows), inline=False)
        await ctx.send(embed=embed, view=PlayView(self))

    @commands.hybrid_command(name="wordreset", description="Start today's word over with a new word", hidden=True)
    @commands.guild_only()
    @commands.has_permissions(manage_guild=True)
    @app_commands.default_permissions(manage_guild=True)  # only admins see it in the / menu
    async def wordreset(self, ctx: commands.Context) -> None:
        cleared = self.game.reset(today())
        log.info("%s reset today's word", ctx.author)
        players = f"{cleared} player{'' if cleared == 1 else 's'}"
        await ctx.reply(
            f"Today has a new word, and today's guesses are cleared ({players}). Earlier days are unchanged.\n"
            "Type `/word` to play. If the window is already open, close it and open it again.",
            ephemeral=True,
        )


def shorten(lines: list[str]) -> str:
    """Join the lines, dropping the last ones if they won't fit in an embed field (1024 characters)."""
    while len("\n".join(lines)) > 1024:
        lines = lines[:-1]
    return "\n".join(lines)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Word(bot))
