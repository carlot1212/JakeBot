"""Template for a new group of commands.

To use it:
  1. Copy this file to a new name WITHOUT the leading underscore, e.g. cogs/fun.py
  2. Rename the class and fill in your commands
  3. Restart the bot - every cogs/*.py file is loaded automatically

Commands made with @commands.hybrid_command work both as /name and as @Bot name.
"""

import asyncio
import random

import discord
from discord import app_commands
from discord.ext import commands


class MyFeature(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    # /example hi there    or    @Bot example hi there
    @commands.hybrid_command(name="example", description="Describe what this does")
    @app_commands.describe(text="Some input from the user")
    async def example(self, ctx: commands.Context, *, text: str) -> None:
        await ctx.reply(f"You said: {text}")

    # Several options: /pick a b   or   @Bot pick pizza tacos
    # (with @mentions, wrap multi-word options in quotes: @Bot pick "ice cream" cake)
    @commands.hybrid_command(name="pick", description="Pick one of two things")
    @app_commands.describe(first="Option one", second="Option two")
    async def pick(self, ctx: commands.Context, first: str, second: str) -> None:
        await ctx.reply(f"I pick **{random.choice([first, second])}**!")

    # A user option: /hug @someone   or   @Bot hug @someone
    @commands.hybrid_command(name="hug", description="Hug someone")
    async def hug(self, ctx: commands.Context, member: discord.Member) -> None:
        await ctx.send(f"{ctx.author.display_name} hugs {member.mention} 🤗")

    # Mods only. has_permissions blocks others; default_permissions also hides
    # it from them in the / menu.
    @commands.hybrid_command(name="adminexample", description="Moderators only")
    @commands.has_permissions(manage_messages=True)
    @app_commands.default_permissions(manage_messages=True)
    async def admin_example(self, ctx: commands.Context) -> None:
        await ctx.send("You're a mod!", ephemeral=True)

    # Anything that takes over 3 seconds must wrap the slow part in ctx.typing(),
    # or Discord gives up waiting on the slash command.
    @commands.hybrid_command(name="slowexample", description="Takes a few seconds")
    async def slow_example(self, ctx: commands.Context) -> None:
        async with ctx.typing():
            await asyncio.sleep(5)  # pretend to do something slow
        await ctx.send("Done!")

    # An event listener (runs for every message the bot can see).
    # Without the message_content intent (see bot.py), message.content is
    # empty unless the message mentions the bot.
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot:
            return
        # do something with the message here


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(MyFeature(bot))
