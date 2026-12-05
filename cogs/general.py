"""Starter commands.

Each command here is a "hybrid" command, so it works two ways:
  /roll 20               slash command
  @JakeBot roll 20       mention the bot, then the command name
"""

import math
import random

import discord
from discord import app_commands
from discord.ext import commands


class General(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.hybrid_command(name="ping", description="Check that the bot is alive")
    async def ping(self, ctx: commands.Context) -> None:
        latency = self.bot.latency  # not a real number for the first few seconds after startup
        await ctx.reply(f"Pong! {latency * 1000:.0f} ms" if math.isfinite(latency) else "Pong! (still connecting)")

    @commands.hybrid_command(name="hello", description="Get a greeting from the bot")
    async def hello(self, ctx: commands.Context) -> None:
        await ctx.reply(f"Hey {ctx.author.mention}! 👋")

    # The * means "everything after the command name", so
    # "@JakeBot echo hello there" repeats the whole "hello there".
    @commands.hybrid_command(name="echo", description="Make the bot repeat something")
    @app_commands.describe(message="What should the bot say?")
    async def echo(self, ctx: commands.Context, *, message: str) -> None:
        # AllowedMentions.none() stops people using the bot to ping anyone.
        await ctx.send(message, allowed_mentions=discord.AllowedMentions.none())

    # "= 6" makes sides optional. Range limits it to 2-1000.
    @commands.hybrid_command(name="roll", description="Roll a dice")
    @app_commands.describe(sides="How many sides the dice has (default 6)")
    async def roll(self, ctx: commands.Context, sides: commands.Range[int, 2, 1000] = 6) -> None:
        await ctx.reply(f"🎲 You rolled a **{random.randint(1, sides)}** (1-{sides})")

    @commands.hybrid_command(name="help", description="List the bot's commands")
    async def help(self, ctx: commands.Context) -> None:
        me = f"@{ctx.me.display_name}"
        embed = discord.Embed(
            title="Commands",
            description=f"Use a slash command like `/roll 20`, or mention me like `{me} roll 20`.",
            color=discord.Color.blurple(),
        )
        for cmd in sorted(self.bot.commands, key=lambda c: c.name):
            if cmd.hidden:
                continue
            usage = f"{cmd.name} {cmd.signature}".strip()
            embed.add_field(name=f"/{usage}  ·  {me} {usage}", value=cmd.description or "-", inline=False)
        embed.set_footer(text="<thing> = required   [thing] = optional")
        await ctx.send(embed=embed, ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(General(bot))
