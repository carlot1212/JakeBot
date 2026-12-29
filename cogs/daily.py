"""The daily games in games/daily/, all opened with one command.

They share the pop-out window with Jake's Word, so they need the same setup (see
the README). When someone finishes a game, the bot posts their score in the channel.

  /play         open a game, or the menu with all of them
  /gamescores   a game's results for today and everyone's totals

To add a game, see the top of games/daily_game.py.
"""

from datetime import date
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands
from discord.utils import escape_markdown

from games.daily_game import DailyGame, load_games
from games.word_game import today

SAVE_FOLDER = Path(__file__).parent.parent / "data" / "daily"
MENU = "menu"
# Games with their own commands that are in the menu too.
OTHERS = {"word": "Jake's Word", "stack": "Jake's Stack"}


class PlayButton(discord.ui.DynamicItem[discord.ui.Button], template=r"daily:play:(?P<game>[a-z]+)"):
    """Opens a game. The button's ID holds which one, so it keeps working after a restart."""

    def __init__(self, game: str) -> None:
        button = discord.ui.Button(label="Play", style=discord.ButtonStyle.primary, custom_id=f"daily:play:{game}")
        super().__init__(button)
        self.game = game

    @classmethod
    async def from_custom_id(cls, interaction: discord.Interaction, item: discord.ui.Button, match) -> "PlayButton":
        return cls(match["game"])

    async def callback(self, interaction: discord.Interaction) -> None:
        await interaction.client.get_cog("Daily").open(interaction, self.game)


def play_view(game: str) -> discord.ui.View:
    view = discord.ui.View(timeout=None)
    view.add_item(PlayButton(game))
    return view


class Daily(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.games: dict[str, DailyGame] = load_games(SAVE_FOLDER)

    async def cog_load(self) -> None:
        self.bot.add_dynamic_items(PlayButton)

    async def open(self, interaction: discord.Interaction, game: str) -> None:
        # Jake's Word runs the window for all the games.
        name = self.games[game].name if game in self.games else OTHERS.get(game, "The game menu")
        await self.bot.get_cog("Word").open(interaction, game, name)

    def result(self, game: DailyGame, player: int, day: date) -> dict:
        """The message that tells the channel how someone did, without giving any answers away."""
        today = game.day(day)
        entry = today["players"][str(player)]
        text = f"**{escape_markdown(entry['name'])}** scored **{entry['score']}/{entry['max']}** in today's {game.name}"
        streak = game.streak(day, player)
        if streak > 1:
            text += f" · 🔥 {streak} days in a row"
        marks = game.marks(today["puzzle"], entry["play"])
        return {"content": f"{text}\n{marks}".strip(), "view": play_view(game.id)}

    def find(self, text: str, extra: dict[str, str]) -> str | None:
        """The ID of the game someone picked or typed, like "slice" or "Jake's Slice"."""
        text = text.lower().replace("’", "'").removeprefix("jake's ").replace(" ", "").replace("-", "")
        names = {game.id: game.name for game in self.games.values()} | extra
        for game, name in names.items():
            if text in (game, name.lower().removeprefix("jake's ").replace(" ", "").replace("-", "")):
                return game
        return None

    async def suggest(self, _: discord.Interaction, typed: str) -> list[app_commands.Choice[str]]:
        names = {game.id: game.name for game in self.games.values()}
        return [
            app_commands.Choice(name=name, value=game)
            for game, name in sorted(names.items(), key=lambda item: item[1])
            if typed.lower() in name.lower()
        ][:25]

    # ---- commands -------------------------------------------------------------

    @commands.hybrid_command(name="play", description="Play one of the daily games, or pick from the menu")
    @app_commands.describe(game="Which game? Leave this out to see them all")
    @commands.guild_only()
    async def play(self, ctx: commands.Context, *, game: str = MENU) -> None:
        found = MENU if game == MENU else self.find(game, OTHERS)
        if found is None:
            await ctx.reply("I don't know that game. Use `/play` on its own to see them all.", ephemeral=True)
        elif ctx.interaction:
            await self.open(ctx.interaction, found)
        else:
            # Only a slash command or a button can open the window.
            name = self.games[found].name if found in self.games else OTHERS.get(found, "Jake's daily games")
            await ctx.send(f"**{name}**", view=play_view(found))

    @commands.hybrid_command(name="gamescores", description="See a daily game's results and standings")
    @app_commands.describe(game="Which game?")
    @commands.guild_only()
    async def gamescores(self, ctx: commands.Context, *, game: str) -> None:
        found = self.find(game, {})
        if found is None:
            hint = " Jake's Word has `/wordscores`, and Jake's Stack has `/stackscores`."
            await ctx.reply(f"I don't know that game.{hint}", ephemeral=True)
            return
        played = self.games[found]
        embed = discord.Embed(title=f"{played.name} scores", color=discord.Color.blurple())
        results = [
            f"{escape_markdown(name)} **{score}/{most}**"
            for name, score, most in played.results_on(today(), ctx.guild.id)[:15]
        ]
        embed.add_field(name="Today", value="\n".join(results) or "Nobody has finished today's yet.", inline=False)
        rows = [
            f"{place}. **{escape_markdown(row['name'])}** {row['points']} points in {row['played']} "
            f"day{'' if row['played'] == 1 else 's'}"
            for place, row in enumerate(played.standings(ctx.guild.id)[:10], start=1)
        ]
        if rows:
            embed.add_field(name="All time", value="\n".join(rows), inline=False)
        await ctx.send(embed=embed, view=play_view(found))

    play.autocomplete("game")(suggest)
    gamescores.autocomplete("game")(suggest)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Daily(bot))
