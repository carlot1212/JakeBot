"""The pop-out window for Jake's Word (a Discord "Activity").

Discord shows a web page inside the app. This serves that page, works out who's
playing, and checks their guesses. It uses the same words, scores and streaks as
the version in chat. The page itself is in games/word_page/.

It only listens on this computer. A tunnel (see the README) lets Discord reach it.
"""

import logging
import secrets
import time
from pathlib import Path
from typing import NamedTuple

import aiohttp
import discord
from aiohttp import web

from games.word_game import MAX_GUESSES, check, next_word_at, today

# ---- Settings -------------------------------------------------------------
PORT = 8765  # the tunnel has to point at this
# ---------------------------------------------------------------------------

PAGE = Path(__file__).parent / "word_page"
DISCORD = "https://discord.com/api/v10"
SESSION_LENGTH = 24 * 60 * 60  # seconds

log = logging.getLogger(__name__)


class Player(NamedTuple):
    id: int
    name: str
    guild: int
    channel: discord.abc.Messageable | None  # where to post their result, if they can post there themselves
    since: float


def problem(text: str, status: int = 400) -> web.Response:
    return web.json_response({"problem": text}, status=status)


class WordWindow:
    def __init__(self, cog, secret: str) -> None:
        self.cog = cog  # the Word cog in cogs/word.py
        self.secret = secret
        self.players: dict[str, Player] = {}  # session -> who it belongs to

    async def start(self) -> None:
        app = web.Application(client_max_size=4096)
        app.add_routes([
            web.get("/", self.page),
            web.get("/style.css", self.file),
            web.get("/game.js", self.file),
            web.post("/api/login", self.login),
            web.get("/api/board", self.board),
            web.post("/api/guess", self.guess),
        ])
        self.runner = web.AppRunner(app, access_log=None)
        await self.runner.setup()
        try:
            await web.TCPSite(self.runner, "127.0.0.1", PORT).start()
        except OSError:
            await self.runner.cleanup()
            raise

    async def stop(self) -> None:
        await self.runner.cleanup()

    # ---- the page ---------------------------------------------------------------

    async def page(self, _: web.Request) -> web.Response:
        html = (PAGE / "index.html").read_text(encoding="utf-8")
        html = html.replace('data-app="APP_ID"', f'data-app="{self.cog.bot.application_id}"')
        return web.Response(text=html, content_type="text/html", headers={"Cache-Control": "no-cache"})

    async def file(self, request: web.Request) -> web.FileResponse:
        # Only the two files listed in start() get here.
        return web.FileResponse(PAGE / request.path.lstrip("/"), headers={"Cache-Control": "no-cache"})

    # ---- who's playing ------------------------------------------------------------

    async def login(self, request: web.Request) -> web.Response:
        data = await read(request)
        guild_id, channel_id = number(data.get("guild")), number(data.get("channel"))
        guild = self.cog.bot.get_guild(guild_id)
        if guild is None:
            return problem("Open Jake's Word from a server that has JakeBot in it.")

        user_id = await self.user_id(str(data.get("code")))
        if user_id is None:
            return problem("Discord couldn't confirm who you are. Try again in a bit.", 502)

        # The page tells us the server and channel, and a page can be tampered with,
        # so check with Discord that this person belongs there.
        try:
            member = await guild.fetch_member(user_id)
        except discord.NotFound:
            return problem("You have to be in the server to play there.", 403)
        channel = guild.get_channel_or_thread(channel_id)
        if channel is not None:
            can = channel.permissions_for(member)
            can_post = can.send_messages_in_threads if isinstance(channel, discord.Thread) else can.send_messages
            if not (can.view_channel and can_post):
                channel = None

        now = time.time()
        self.players = {key: player for key, player in self.players.items() if now - player.since < SESSION_LENGTH}
        session = secrets.token_urlsafe(32)
        player = self.players[session] = Player(user_id, member.display_name, guild.id, channel, now)
        return web.json_response({"session": session, "board": self.describe(player)})

    async def user_id(self, code: str) -> int | None:
        """Swap the page's one-time code for the player's Discord ID."""
        form = {
            "client_id": str(self.cog.bot.application_id),
            "client_secret": self.secret,
            "grant_type": "authorization_code",
            "code": code,
        }
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as http:
                async with http.post(f"{DISCORD}/oauth2/token", data=form) as reply:
                    answer = await reply.json()
                    if reply.status != 200:
                        # "invalid_client" means DISCORD_CLIENT_SECRET in .env is wrong.
                        log.warning("Discord refused a Jake's Word sign-in: %s", answer.get("error"))
                        return None
                headers = {"Authorization": f"Bearer {answer['access_token']}"}
                async with http.get(f"{DISCORD}/users/@me", headers=headers) as reply:
                    reply.raise_for_status()
                    return int((await reply.json())["id"])
        except (aiohttp.ClientError, TimeoutError) as error:
            log.warning("Couldn't reach Discord for a Jake's Word sign-in: %s", error)
            return None

    def player(self, request: web.Request) -> Player | None:
        player = self.players.get(request.headers.get("Authorization", ""))
        return player if player and time.time() - player.since < SESSION_LENGTH else None

    # ---- playing --------------------------------------------------------------------

    async def board(self, request: web.Request) -> web.Response:
        player = self.player(request)
        if player is None:
            return problem("Signed out.", 401)
        return web.json_response(self.describe(player))

    async def guess(self, request: web.Request) -> web.Response:
        player = self.player(request)
        if player is None:
            return problem("Signed out.", 401)
        data = await read(request)
        game, day = self.cog.game, today()
        if data.get("day") != day.isoformat():
            return web.json_response(self.describe(player, "There's a new word! Here's today's."))

        wrong = game.guess(day, player.id, player.name, player.guild, str(data.get("word")))
        if wrong is None and game.is_over(day, player.id) and player.channel is not None:
            try:
                await player.channel.send(**self.cog.result(player.id, player.name, day))
            except discord.HTTPException as error:
                log.warning("Couldn't post a Jake's Word result: %s", error)
        return web.json_response(self.describe(player, wrong or ""))

    def describe(self, player: Player, note: str = "") -> dict:
        """Everything the page needs to draw the board. The word is only in it once they've finished."""
        game, day = self.cog.game, today()
        word = game.word_on(day)
        over = game.is_over(day, player.id)
        board = {
            "day": day.isoformat(),
            "date": f"{day:%A, %B} {day.day}",
            "length": len(word),
            "max": MAX_GUESSES,
            "guesses": [{"word": guess, "marks": check(guess, word)} for guess in game.guesses(day, player.id)],
            "over": over,
            "note": note,
        }
        if over:
            board["word"] = word
            board["solved"] = game.is_solved(day, player.id)
            board["streak"] = game.streak(day, player.id)
            board["next"] = next_word_at(day).timestamp()
            board["results"] = [{"name": name, "score": score} for name, score in game.results_on(day, player.guild)]
        return board


async def read(request: web.Request) -> dict:
    """The JSON the page sent, or {} if it isn't what we expect."""
    try:
        data = await request.json()
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def number(text) -> int:
    return int(text) if isinstance(text, str) and text.isascii() and text.isdigit() and len(text) < 25 else 0
