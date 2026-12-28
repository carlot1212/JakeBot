"""Jake's Word: a daily word game.

Everyone gets the same secret word each day. Guesses are private. When you
finish, the bot posts how you did in the channel without giving the word away.

  /word          play today's word
  /wordscores    today's results and everyone's totals

The rules, and settings like the number of guesses, are in games/word_game.py.
The words are in games/words.txt.
"""

from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import discord
from discord.ext import commands
from discord.utils import escape_markdown, format_dt

from games.word_game import HIT, MAX_GUESSES, MISS, NEAR, WordGame, check

# ---- Settings: change these to taste -------------------------------------
NAME = "Jake's Word"
ZONE = ZoneInfo("America/Los_Angeles")  # the new word arrives at midnight here
SYMBOLS = {HIT: "🟢", NEAR: "🟣", MISS: "⚫"}
# ---------------------------------------------------------------------------

SAVE_FILE = Path(__file__).parent.parent / "data" / "word_game.json"


def today() -> date:
    return datetime.now(ZONE).date()


def title(day: date) -> str:
    return f"{NAME} · {day:%A, %B} {day.day}"


def big_letters(word: str) -> str:
    """The word in letter emoji. The spaces stop pairs like U S turning into flags."""
    return " ".join(chr(ord("🇦") + ord(letter) - ord("a")) for letter in word)


def circles(guess: str, word: str) -> str:
    return " ".join(SYMBOLS[mark] for mark in check(guess, word))


class PlayView(discord.ui.View):
    """The Play button on public messages: opens your own private board."""

    def __init__(self, cog: "Word") -> None:
        super().__init__(timeout=None)  # with a custom_id, this keeps the button working after a restart
        self.cog = cog

    @discord.ui.button(label="Play", style=discord.ButtonStyle.primary, custom_id="word:play")
    async def play(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        await interaction.response.send_message(**self.cog.board(interaction.user, today()), ephemeral=True)


class GuessView(discord.ui.View):
    """The Guess button on your private board."""

    def __init__(self, cog: "Word") -> None:
        super().__init__(timeout=None)
        self.cog = cog

    @discord.ui.button(label="Guess", style=discord.ButtonStyle.primary, custom_id="word:guess")
    async def guess(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        day = today()
        old_board = interaction.message.embeds[0].title != title(day)
        if old_board or self.cog.game.is_over(day, interaction.user.id):
            note = "There's a new word! Here's today's." if old_board else ""
            await interaction.response.edit_message(**{"view": None, **self.cog.board(interaction.user, day, note)})
        else:
            await interaction.response.send_modal(GuessBox(self.cog, day))


class GuessBox(discord.ui.Modal):
    """The box you type a guess into."""

    def __init__(self, cog: "Word", day: date) -> None:
        super().__init__(title=NAME)
        self.cog = cog
        self.day = day
        length = len(cog.game.word_on(day))
        self.text = discord.ui.TextInput(label=f"Your {length}-letter word", min_length=length, max_length=length)
        self.add_item(self.text)

    async def on_submit(self, interaction: discord.Interaction) -> None:
        user, game, day = interaction.user, self.cog.game, today()
        if day != self.day:
            problem = "Time ran out on that word. Here's today's."
        else:
            problem = game.guess(day, user.id, user.display_name, interaction.guild_id, self.text.value)
        await interaction.response.edit_message(**{"view": None, **self.cog.board(user, day, problem or "")})
        if problem is None and game.is_over(day, user.id):
            await self.cog.post_result(interaction, day)


class Word(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.game = WordGame(SAVE_FILE)

    async def cog_load(self) -> None:
        # Makes the buttons on messages from before a restart work.
        self.bot.add_view(PlayView(self))
        self.bot.add_view(GuessView(self))

    # ---- what people see ------------------------------------------------------

    def board(self, user: discord.abc.User, day: date, note: str = "") -> dict:
        """A player's board, ready to send: the embed, plus the Guess button if they're still playing."""
        word = self.game.word_on(day)
        guesses = self.game.guesses(day, user.id)
        lines = [f"⚠️ {note}", ""] if note else []

        if not guesses:
            lines += [
                f"Guess the **{len(word)}-letter** word. You get {MAX_GUESSES} guesses.",
                "",
                f"{SYMBOLS[HIT]} right letter, right spot",
                f"{SYMBOLS[NEAR]} in the word, but in another spot",
                f"{SYMBOLS[MISS]} not in the word",
            ]
        for guess in guesses:
            lines += [big_letters(guess), circles(guess, word)]

        embed = discord.Embed(title=title(day), color=discord.Color.blurple())
        if self.game.is_over(day, user.id):
            midnight = datetime.combine(day + timedelta(days=1), time(), tzinfo=ZONE)
            if self.game.is_solved(day, user.id):
                lines += ["", f"🎉 You got **{word.upper()}** in {len(guesses)}/{MAX_GUESSES}!"]
            else:
                lines += ["", f"Out of guesses. It was **{word.upper()}**."]
            lines.append(f"Next word {format_dt(midnight, 'R')}.")
            embed.description = "\n".join(lines)
            return {"embed": embed}

        if guesses:
            # Sort every letter tried so far by the best result it got.
            best: dict[str, str] = {}
            for guess in guesses:
                for letter, mark in zip(guess, check(guess, word)):
                    if mark == HIT or best.get(letter, MISS) == MISS:
                        best[letter] = mark
            lines.append("")
            for mark in (HIT, NEAR, MISS):
                letters = " ".join(sorted(letter.upper() for letter in best if best[letter] == mark))
                if letters:
                    lines.append(f"{SYMBOLS[mark]} {letters}")
            left = MAX_GUESSES - len(guesses)
            lines += ["", f"{left} guess{'es' if left > 1 else ''} left"]
        embed.description = "\n".join(lines)
        return {"embed": embed, "view": GuessView(self)}

    async def post_result(self, interaction: discord.Interaction, day: date) -> None:
        """Tell the channel how someone did, without showing any letters."""
        user = interaction.user
        word, guesses = self.game.word_on(day), self.game.guesses(day, user.id)
        name = escape_markdown(user.display_name)
        if self.game.is_solved(day, user.id):
            text = f"**{name}** got today's {len(word)}-letter word in **{len(guesses)}/{MAX_GUESSES}**"
            streak = self.game.streak(day, user.id)
            if streak > 1:
                text += f" · 🔥 {streak} days in a row"
        else:
            text = f"**{name}** didn't get today's {len(word)}-letter word"
        text = "\n".join([text, *(circles(guess, word) for guess in guesses)])
        try:
            await interaction.channel.send(text, view=PlayView(self))
        except discord.Forbidden:
            # The bot can't post in this channel by itself, but it can reply to the player there.
            await interaction.followup.send(text, view=PlayView(self))

    # ---- commands -------------------------------------------------------------

    @commands.hybrid_command(name="word", description=f"Play {NAME}, the daily word game")
    @commands.guild_only()
    async def word(self, ctx: commands.Context) -> None:
        if ctx.interaction:
            await ctx.send(**self.board(ctx.author, today()), ephemeral=True)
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


def shorten(lines: list[str]) -> str:
    """Join the lines, dropping the last ones if they won't fit in an embed field (1024 characters)."""
    while len("\n".join(lines)) > 1024:
        lines = lines[:-1]
    return "\n".join(lines)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Word(bot))
