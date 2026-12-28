"""Entry point for the Discord bot.

Run with:  python bot.py

Commands work two ways:
  /roll 20               slash command
  @JakeBot roll 20       mention the bot, then the command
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

# Discord's own "Launch" command (see sync_globally).
LAUNCH_TYPE = 4
LAUNCH_FIELDS = ("id", "type", "name", "description", "handler", "integration_types", "contexts")

log = logging.getLogger("bot")


def mention_prefixes(bot: commands.Bot, message: discord.Message) -> list[str]:
    """Messages starting with @Bot are treated as commands.

    Also accepts the bot's own role, which Discord's @ menu sometimes
    suggests instead of the bot when they share a name.
    """
    prefixes = commands.when_mentioned(bot, message)
    role = message.guild.self_role if message.guild else None
    if role is not None:
        prefixes.append(f"<@&{role.id}> ")
    return prefixes


class Bot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        # Privileged intents: turn these on here AND in the Developer Portal
        # (Bot tab -> Privileged Gateway Intents) only if you need them.
        # Not needed for @mention commands: Discord always lets a bot read
        # messages that mention it.
        # intents.message_content = True  # read the text of every message
        # intents.members = True          # member join/leave events, full member lists
        super().__init__(
            command_prefix=mention_prefixes,
            intents=intents,
            help_command=None,  # we have our own /help in cogs/general.py
            case_insensitive=True,  # "@Bot Ping" works the same as "@Bot ping"
            strip_after_prefix=True,  # extra spaces after the mention are fine
            # Never let the bot ping @everyone or roles, and don't ping people it replies to.
            allowed_mentions=discord.AllowedMentions(everyone=False, roles=False, replied_user=False),
        )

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
            await self.sync_globally()

    async def sync_globally(self) -> None:
        """Like self.tree.sync(), but keeps the "Launch" command.

        Discord adds that command itself when Activities are turned on (for the
        Jake's Word window), and doesn't accept a list of commands without it.
        """
        launch = [
            {key: command[key] for key in LAUNCH_FIELDS if command.get(key)}  # Discord rejects empty ones
            for command in await self.http.get_global_commands(self.application_id)
            if command["type"] == LAUNCH_TYPE
        ]
        commands = [command.to_dict(self.tree) for command in self.tree.get_commands()]
        await self.http.bulk_upsert_global_commands(self.application_id, payload=commands + launch)
        log.info("Synced %d slash command(s) globally", len(commands))

    async def on_ready(self) -> None:
        log.info("Logged in as %s (ID: %s)", self.user, self.user.id)
        log.info("Connected to %d server(s)", len(self.guilds))

    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot:
            return
        # Someone sent just "@Bot" with nothing after it: point them to help.
        if message.content.strip() in {p.strip() for p in mention_prefixes(self, message)}:
            me = message.guild.me if message.guild else self.user
            await message.reply(f"Hi! Type `@{me.display_name} help` to see what I can do.")
            return
        await self.process_commands(message)

    async def on_command_error(self, ctx: commands.Context, error: commands.CommandError) -> None:
        """Friendly replies when a command goes wrong (both @mention and slash)."""
        if isinstance(error, commands.HybridCommandError):
            error = error.original
        me = f"@{ctx.me.display_name}"

        if isinstance(error, commands.CommandNotFound):
            message = f"I don't know `{ctx.invoked_with}`. Type `{me} help` to see what I can do."
        elif isinstance(error, commands.MissingRequiredArgument):
            usage = f"{me} {ctx.command.qualified_name} {ctx.command.signature}".strip()
            message = f"You left out `{error.param.name}`. Try: `{usage}`"
        elif isinstance(error, commands.BadArgument):
            message = f"That doesn't look right: {error}"
        elif isinstance(error, (commands.MissingPermissions, app_commands.MissingPermissions)):
            message = "You don't have permission to use that command."
        elif isinstance(error, (commands.CommandOnCooldown, app_commands.CommandOnCooldown)):
            message = f"Slow down! Try again in {error.retry_after:.1f}s."
        elif isinstance(error, (commands.NoPrivateMessage, app_commands.NoPrivateMessage)):
            message = "That command only works in a server."
        else:
            log.error("Error in command %s", ctx.command, exc_info=error)
            message = "Something went wrong running that command."

        await ctx.reply(message, ephemeral=True)  # ephemeral: only they see it (slash only)

    async def on_app_command_error(
        self, interaction: discord.Interaction, error: app_commands.AppCommandError
    ) -> None:
        """Friendly replies for slash-only commands (app_commands.command)."""
        if isinstance(error, app_commands.MissingPermissions):
            message = "You don't have permission to use that command."
        elif isinstance(error, app_commands.CommandOnCooldown):
            message = f"Slow down! Try again in {error.retry_after:.1f}s."
        else:
            log.error("Error in /%s", interaction.command and interaction.command.name, exc_info=error)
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
