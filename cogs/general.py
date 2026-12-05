"""Basic starter commands."""

import discord
from discord import app_commands
from discord.ext import commands


class General(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="ping", description="Check that the bot is alive")
    async def ping(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message(f"Pong! {round(self.bot.latency * 1000)} ms")

    @app_commands.command(name="hello", description="Get a greeting from the bot")
    async def hello(self, interaction: discord.Interaction) -> None:
        await interaction.response.send_message(f"Hey {interaction.user.mention}! 👋")

    @app_commands.command(name="echo", description="Make the bot repeat something")
    @app_commands.describe(message="What should the bot say?")
    async def echo(self, interaction: discord.Interaction, message: str) -> None:
        # AllowedMentions.none() stops people using the bot to ping @everyone.
        await interaction.response.send_message(
            message, allowed_mentions=discord.AllowedMentions.none()
        )

    @app_commands.command(name="help", description="List the bot's commands")
    async def help(self, interaction: discord.Interaction) -> None:
        embed = discord.Embed(title="Commands", color=discord.Color.blurple())
        for cmd in sorted(self.bot.tree.get_commands(), key=lambda c: c.name):
            embed.add_field(name=f"/{cmd.name}", value=cmd.description or "-", inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(General(bot))
