"""Template for a new group of commands.

To use it:
  1. Copy this file to a new name WITHOUT the leading underscore, e.g. cogs/fun.py
  2. Rename the class and fill in your commands
  3. Restart the bot - every cogs/*.py file is loaded automatically
"""

import discord
from discord import app_commands
from discord.ext import commands


class MyFeature(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    # A slash command with an option
    @app_commands.command(name="example", description="Describe what this does")
    @app_commands.describe(text="Some input from the user")
    async def example(self, interaction: discord.Interaction, text: str) -> None:
        await interaction.response.send_message(f"You said: {text}")

    # A command only people with Manage Messages can use
    @app_commands.command(name="adminexample", description="Moderators only")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def admin_example(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message("You're a mod!", ephemeral=True)

    # An event listener (fires for every event of that type)
    # Reading message.content requires the message_content intent - see bot.py
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot:
            return
        # do something with the message here


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(MyFeature(bot))
