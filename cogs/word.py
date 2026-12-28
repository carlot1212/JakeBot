"""Jake's Word: a daily word game.

Everyone gets the same secret word each day. Guesses are private. When you
finish, the bot posts how you did in the channel without giving the word away.

There are two ways to play: in a pop-out window, or in chat by tapping letters.
The window needs some setup (see the README). Without it, everything is in chat.

  /word          play today's word
  /wordscores    today's results and everyone's totals
  /wordreset     new word for today, for testing (admins only)

The rules, and settings like the number of guesses, are in games/word_game.py.
The words are in games/words.txt. The window is in games/word_window.py.
"""

import logging
import os
from datetime import date
from pathlib import Path
from string import ascii_lowercase

import discord
from discord import app_commands
from discord.ext import commands
from discord.utils import escape_markdown, format_dt

from games.word_game import HIT, MAX_GUESSES, MISS, NEAR, WordGame, check, next_word_at, today
from games.word_window import PORT, WordWindow

# ---- Settings: change these to taste -------------------------------------
NAME = "Jake's Word"
SYMBOLS = {HIT: "🟢", NEAR: "🟣", MISS: "⚫"}
# Discord only has a few button colors. Primary is the closest to purple.
KEY_COLORS = {
    HIT: discord.ButtonStyle.success,
    NEAR: discord.ButtonStyle.primary,
    MISS: discord.ButtonStyle.secondary,
}
# ---------------------------------------------------------------------------

SAVE_FILE = Path(__file__).parent.parent / "data" / "word_game.json"

log = logging.getLogger(__name__)


def title(day: date) -> str:
    return f"{NAME} · {day:%A, %B} {day.day}"


def big_letters(word: str) -> str:
    """The word in letter emoji. The spaces stop pairs like U S turning into flags."""
    return " ".join(chr(ord("🇦") + ord(letter) - ord("a")) for letter in word)


def circles(guess: str, word: str) -> str:
    return " ".join(SYMBOLS[mark] for mark in check(guess, word))


class PlayView(discord.ui.View):
    """The buttons on public messages. "Play in chat" is only there when Play opens the window."""

    def __init__(self, cog: "Word", in_chat: bool) -> None:
        super().__init__(timeout=None)  # with a custom_id, this keeps the buttons working after a restart
        self.cog = cog
        if not in_chat:
            self.remove_item(self.chat)

    @discord.ui.button(label="Play", style=discord.ButtonStyle.primary, custom_id="word:play")
    async def play(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        await self.cog.open(interaction)

    @discord.ui.button(label="Play in chat", style=discord.ButtonStyle.secondary, custom_id="word:chat")
    async def chat(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        await self.cog.open_in_chat(interaction)


class Key(discord.ui.DynamicItem[discord.ui.Button], template=r"word:(?P<day>[\d-]+):(?P<key>[a-z]+)"):
    """A key on your private board: a letter, "back" or "enter".

    The button's ID holds the day and the key, so it keeps working after a restart.
    """

    def __init__(self, day: str, key: str, **look) -> None:
        super().__init__(discord.ui.Button(custom_id=f"word:{day}:{key}", **look))
        self.day = day
        self.key = key

    @classmethod
    async def from_custom_id(cls, interaction: discord.Interaction, item: discord.ui.Button, match) -> "Key":
        return cls(match["day"], match["key"])

    async def callback(self, interaction: discord.Interaction) -> None:
        await interaction.client.get_cog("Word").press(interaction, self.day, self.key)


class Word(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.game = WordGame(SAVE_FILE)
        self.typed: dict[tuple[date, int], str] = {}  # (day, player ID) -> letters typed but not entered yet
        self.window: WordWindow | None = None  # the pop-out window, if it's set up

    async def cog_load(self) -> None:
        # Makes the buttons on messages from before a restart work.
        self.bot.add_view(PlayView(self, in_chat=True))
        self.bot.add_dynamic_items(Key)

        secret = os.getenv("DISCORD_CLIENT_SECRET", "").strip()
        if not secret:
            log.info("%s is chat only: there's no DISCORD_CLIENT_SECRET in .env", NAME)
            return
        window = WordWindow(self, secret)
        try:
            await window.start()
        except OSError as error:
            log.error("%s is chat only: the window can't use port %d: %s", NAME, PORT, error)
            return
        self.window = window
        log.info("The %s window is ready on port %d", NAME, PORT)

    async def cog_unload(self) -> None:
        if self.window:
            await self.window.stop()

    # ---- playing ----------------------------------------------------------------

    async def open(self, interaction: discord.Interaction) -> None:
        """Start playing: in the window if it's set up, otherwise in chat."""
        if self.window:
            try:
                await interaction.response.launch_activity()
                return
            except discord.HTTPException as error:
                # Most likely Activities aren't turned on in the Developer Portal.
                log.warning("Discord wouldn't open the %s window: %s", NAME, error)
        await self.open_in_chat(interaction)

    async def open_in_chat(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message(view=self.board(interaction.user, today()), ephemeral=True)

    async def press(self, interaction: discord.Interaction, board_day: str, key: str) -> None:
        """Someone tapped a key: update their board in place."""
        user, game, day = interaction.user, self.game, today()
        typed = self.typed.get((day, user.id), "")
        length = len(game.word_on(day))
        note, finished = "", False
        if board_day != day.isoformat():
            note = "There's a new word! Here's today's."
        elif key == "back":
            typed = typed[:-1]
        elif key == "enter":
            if len(typed) == length and not game.is_over(day, user.id):
                note = game.guess(day, user.id, user.display_name, interaction.guild_id, typed) or ""
                finished = game.is_over(day, user.id)
                typed = ""
        elif len(typed) < length:
            typed += key
        self.typed[day, user.id] = typed
        await interaction.response.edit_message(view=self.board(user, day, note))
        if finished:
            result = self.result(user.id, user.display_name, day)
            try:
                await interaction.channel.send(**result)
            except discord.Forbidden:
                # The bot can't post in this channel by itself, but it can reply to the player there.
                await interaction.followup.send(**result)

    # ---- what people see ------------------------------------------------------

    def board(self, user: discord.abc.User, day: date, note: str = "") -> discord.ui.LayoutView:
        """A player's private board, with the keyboard under it if they're still playing."""
        word = self.game.word_on(day)
        guesses = self.game.guesses(day, user.id)
        over = self.game.is_over(day, user.id)
        typed = self.typed.get((day, user.id), "")

        lines = [f"### {title(day)}"]
        if not guesses:
            lines += [
                f"Guess the **{len(word)}-letter** word. You get {MAX_GUESSES} guesses.",
                "",
                f"{SYMBOLS[HIT]} right letter, right spot",
                f"{SYMBOLS[NEAR]} in the word, but in another spot",
                f"{SYMBOLS[MISS]} not in the word",
                "",
            ]
        for guess in guesses:
            lines += [big_letters(guess), circles(guess, word)]

        if over:
            if self.game.is_solved(day, user.id):
                lines += ["", f"🎉 You got **{word.upper()}** in {len(guesses)}/{MAX_GUESSES}!"]
            else:
                lines += ["", f"Out of guesses. It was **{word.upper()}**."]
            lines.append(f"Next word {format_dt(next_word_at(day), 'R')}.")
        else:
            left = MAX_GUESSES - len(guesses)
            blanks = ["▫️"] * (len(word) - len(typed))
            lines += [" ".join([*big_letters(typed).split(), *blanks]), ""]
            lines.append(f"{left} guess{'es' if left > 1 else ''} left")
        if note:
            lines.append(f"⚠️ {note}")

        view = discord.ui.LayoutView(timeout=None)
        view.add_item(
            discord.ui.Container(discord.ui.TextDisplay("\n".join(lines)), accent_color=discord.Color.blurple())
        )
        if not over:
            for row in self.keyboard(day, word, guesses, typed):
                view.add_item(row)
        return view

    def keyboard(self, day: date, word: str, guesses: list[str], typed: str) -> list[discord.ui.ActionRow]:
        """The letter keys, colored by the best result each letter got so far. Letters not in the word are off.

        They're in ABC order because Discord only fits 5 buttons in a row, too few for a normal keyboard.
        """
        best: dict[str, str] = {}
        for guess in guesses:
            for letter, mark in zip(guess, check(guess, word)):
                if mark == HIT or best.get(letter, MISS) == MISS:
                    best[letter] = mark

        key_day = day.isoformat()
        keys = [
            Key(
                key_day,
                letter,
                label=letter.upper(),
                style=KEY_COLORS[best.get(letter, MISS)],
                disabled=best.get(letter) == MISS,
            )
            for letter in ascii_lowercase
        ]
        keys.append(Key(key_day, "back", label="⌫", disabled=not typed))
        ready = len(typed) == len(word)
        color = discord.ButtonStyle.success if ready else discord.ButtonStyle.secondary
        keys.append(Key(key_day, "enter", label="Enter", style=color, disabled=not ready))
        return [discord.ui.ActionRow(*keys[i : i + 5]) for i in range(0, len(keys), 5)]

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
        return {"content": text, "view": self.play_buttons()}

    def play_buttons(self) -> PlayView:
        return PlayView(self, in_chat=self.window is not None)

    # ---- commands -------------------------------------------------------------

    @commands.hybrid_command(name="word", description=f"Play {NAME}, the daily word game")
    @commands.guild_only()
    async def word(self, ctx: commands.Context) -> None:
        if ctx.interaction:
            await self.open(ctx.interaction)
        else:
            # Replies to an @mention can't be private, so give everyone a button instead.
            length = len(self.game.word_on(today()))
            await ctx.send(f"**{title(today())}**\nToday's word has {length} letters.", view=self.play_buttons())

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
        await ctx.send(embed=embed, view=self.play_buttons())

    @commands.hybrid_command(name="wordreset", description="Start today's word over with a new word", hidden=True)
    @commands.guild_only()
    @commands.has_permissions(manage_guild=True)
    @app_commands.default_permissions(manage_guild=True)  # only admins see it in the / menu
    async def wordreset(self, ctx: commands.Context) -> None:
        cleared = self.game.reset(today())
        self.typed.clear()
        log.info("%s reset today's word", ctx.author)
        players = f"{cleared} player{'' if cleared == 1 else 's'}"
        await ctx.reply(
            f"Today has a new word, and today's guesses are cleared ({players}). Earlier days are unchanged.\n"
            "Type `/word` to play. If your board is already open, close it and open it again.",
            ephemeral=True,
        )


def shorten(lines: list[str]) -> str:
    """Join the lines, dropping the last ones if they won't fit in an embed field (1024 characters)."""
    while len("\n".join(lines)) > 1024:
        lines = lines[:-1]
    return "\n".join(lines)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Word(bot))
