"""Joke and easter-egg commands.

These are @mention-only (commands.command, not hybrid), so they don't show up
in the / menu. hidden=True also keeps them out of help. Remove hidden=True if
you want a command listed there.
"""

from discord.ext import commands


class Fun(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    # @JakeBot fuck me  ->  yes daddy
    @commands.command(name="fuck", hidden=True)
    async def fuck(self, ctx: commands.Context, *, rest: str = "") -> None:
        if rest.strip().lower().rstrip("!?. ") == "me":
            await ctx.reply("yes daddy")
        else:
            await ctx.reply(f"I don't know that one. Type `@{ctx.me.display_name} help` to see what I can do.")


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Fun(bot))
