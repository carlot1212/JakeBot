"""Entry point for the Discord bot.

Run with:  python bot.py
"""

import logging
import os
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
GUILD_ID = os.getenv("GUILD_ID", "").strip()

COGS_DIR = Path(__file__).parent / "cogs"

log = logging.getLogger("bot")


class Bot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        # Privileged intents: turn these on here AND in the Developer Portal
        # (Bot tab -> Privileged Gateway Intents) only if you need them.
        # intents.message_content = True  # read message text / use "!" prefix commands
        # intents.members = True          # member join/leave events, full member lists
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self) -> None:
        # Load every cogs/*.py file (files starting with "_" are skipped).
        for file in sorted(COGS_DIR.glob("*.py")):
            if file.stem.startswith("_"):
                continue
            await self.load_extension(f"cogs.{file.stem}")
            log.info("Loaded cog: %s", file.stem)

        self.tree.on_error = self.on_app_command_error

        # Register slash commands with Discord.
        # With GUILD_ID set they appear in that server instantly;
        # without it they're registered globally (can take a while to show up).
        if GUILD_ID:
            guild = discord.Object(id=int(GUILD_ID))
            self.tree.copy_global_to(guild=guild)
            synced = await self.tree.sync(guild=guild)
            log.info("Synced %d slash command(s) to server %s", len(synced), GUILD_ID)
        else:
            synced = await self.tree.sync()
            log.info("Synced %d slash command(s) globally", len(synced))

    async def on_ready(self) -> None:
        log.info("Logged in as %s (ID: %s)", self.user, self.user.id)
        log.info("Connected to %d server(s)", len(self.guilds))

    async def on_app_command_error(
        self, interaction: discord.Interaction, error: app_commands.AppCommandError
    ) -> None:
        if isinstance(error, app_commands.MissingPermissions):
            message = "You don't have permission to use that command."
        elif isinstance(error, app_commands.CommandOnCooldown):
            message = f"Slow down! Try again in {error.retry_after:.1f}s."
        else:
            log.exception("Error in /%s", interaction.command and interaction.command.name, exc_info=error)
            message = "Something went wrong running that command."

        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
        else:
            await interaction.response.send_message(message, ephemeral=True)


def main() -> None:
    if not TOKEN or TOKEN == "paste-your-bot-token-here":
        raise SystemExit(
            "DISCORD_TOKEN is not set. Open the .env file and paste your bot token after DISCORD_TOKEN="
        )
    if GUILD_ID and not GUILD_ID.isdigit():
        raise SystemExit("GUILD_ID in .env must be a number (your server's ID), or left blank.")

    bot = Bot()
    bot.run(TOKEN, root_logger=True)


if __name__ == "__main__":
    main()
