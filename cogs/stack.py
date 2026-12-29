"""Jake's Stack: a daily game of guessing how many of one thing make another.

It opens in the same pop-out window as Jake's Word, so it needs the same setup
(see the README). When you finish, the bot posts your score in the channel.

  /stack         play today's questions
  /stackscores   today's results and everyone's totals

The questions, and settings like the number of tries, are in games/stack_game.py.
"""

from datetime import date
from pathlib import Path

import discord
from discord.ext import commands
from discord.utils import escape_markdown

from games.stack_game import PER_DAY, TRIES, StackGame
from games.word_game import today

# ---- Settings: change these to taste -------------------------------------
NAME = "Jake's Stack"
MEDALS = {3: "🥇", 2: "🥈", 1: "🥉", 0: "⚫"}  # by points for a question
# ---------------------------------------------------------------------------

SAVE_FILE = Path(__file__).parent.parent / "data" / "stack_game.json"


class StackPlayView(discord.ui.View):
    """The Play button on public messages."""

    def __init__(self, cog: "Stack") -> None:
        super().__init__(timeout=None)  # with a custom_id, this keeps the button working after a restart
        self.cog = cog

    @discord.ui.button(label="Play", style=discord.ButtonStyle.primary, custom_id="stack:play")
    async def play(self, interaction: discord.Interaction, _: discord.ui.Button) -> None:
        await self.cog.open(interaction)


class Stack(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.game = StackGame(SAVE_FILE)

    async def cog_load(self) -> None:
        self.bot.add_view(StackPlayView(self))  # makes buttons from before a restart work

    async def open(self, interaction: discord.Interaction) -> None:
        # Jake's Word runs the window for both games.
        await self.bot.get_cog("Word").open(interaction, "stack", NAME)

    def result(self, player: int, name: str, day: date) -> dict:
        """The message that tells the channel how someone did, without giving any answers away."""
        points = self.game.points(day, player)
        text = f"**{escape_markdown(name)}** scored **{sum(points)}/{len(points) * TRIES}** in today's {NAME}"
        streak = self.game.streak(day, player)
        if streak > 1:
            text += f" · 🔥 {streak} days in a row"
        text += "\n" + " ".join(MEDALS.get(p, "🏅") for p in points)
        return {"content": text, "view": StackPlayView(self)}

    # ---- commands -------------------------------------------------------------

    @commands.hybrid_command(name="stack", description=f"Play {NAME}, the daily how-many game")
    @commands.guild_only()
    async def stack(self, ctx: commands.Context) -> None:
        if ctx.interaction:
            await self.open(ctx.interaction)
        else:
            await ctx.send(f"**{NAME}**\nToday has {PER_DAY} new questions.", view=StackPlayView(self))

    @commands.hybrid_command(name="stackscores", description=f"See today's results and the {NAME} standings")
    @commands.guild_only()
    async def stackscores(self, ctx: commands.Context) -> None:
        day = today()
        most = len(self.game.questions_on(day)) * TRIES
        embed = discord.Embed(title=f"{NAME} scores", color=discord.Color.teal())
        results = [
            f"{escape_markdown(name)} **{points}/{most}**"
            for name, points in self.game.results_on(day, ctx.guild.id)[:15]
        ]
        embed.add_field(name="Today", value="\n".join(results) or "Nobody has finished today's yet.", inline=False)
        rows = [
            f"{place}. **{escape_markdown(row['name'])}** {row['points']} points in {row['played']} "
            f"day{'' if row['played'] == 1 else 's'}"
            for place, row in enumerate(self.game.standings(ctx.guild.id)[:10], start=1)
        ]
        if rows:
            embed.add_field(name="All time", value="\n".join(rows), inline=False)
        await ctx.send(embed=embed, view=StackPlayView(self))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Stack(bot))
