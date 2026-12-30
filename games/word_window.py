"""The pop-out window for all the games (a Discord "Activity").

An app only gets one window, so every game is on the same page, with a menu to
pick one.

Discord shows a web page inside the app. This serves that page, works out who's
playing, and checks their guesses. The page is in games/word_page/. The rules and
scores are in games/word_game.py, games/stack_game.py and games/daily/.

It only listens on this computer. A tunnel (see the README) lets Discord reach it.
"""

import hashlib
import logging
import re
import secrets
import time
from pathlib import Path
from typing import NamedTuple

import aiohttp
import discord
from aiohttp import web

from games import stack_game
from games.daily_game import FOLDER, DailyGame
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
        self.wants: dict[int, str] = {}  # player ID -> the game they're opening

    async def start(self) -> None:
        app = web.Application(client_max_size=4096)
        app.add_routes([
            web.get("/", self.page),
            web.get("/style.css", self.file),
            web.get("/game.js", self.file),
            web.post("/api/login", self.login),
            web.get("/api/board", self.board),
            web.post("/api/guess", self.guess),
            web.get("/stack.css", self.file),
            web.get("/stack.js", self.file),
            web.get("/api/stack", self.stack),
            web.post("/api/stack/guess", self.stack_guess),
            web.get("/daily.css", self.file),
            web.get("/daily.js", self.file),
            web.get(r"/games/{game}/{file:page\.(?:js|css)}", self.game_file),
            web.get("/api/menu", self.menu),
            web.get("/api/daily/{game}", self.daily),
            web.post("/api/daily/{game}", self.daily_move),
        ])
        self.runner = web.AppRunner(app, access_log=None)
        await self.runner.setup()
        try:
            await web.TCPSite(self.runner, "127.0.0.1", PORT).start()
        except OSError:
            await self.runner.cleanup()
            raise

    @property
    def games(self) -> dict[str, DailyGame]:
        return self.cog.bot.get_cog("Daily").games

    async def stop(self) -> None:
        await self.runner.cleanup()

    # ---- the page ---------------------------------------------------------------

    async def page(self, _: web.Request) -> web.Response:
        html = (PAGE / "index.html").read_text(encoding="utf-8")
        html = html.replace('data-app="APP_ID"', f'data-app="{self.cog.bot.application_id}"')
        # Discord can hold on to old copies of the other files, which breaks the page after an update.
        # Adding ?v=... that changes with the file's contents makes it fetch the new one.
        html = re.sub(r'(?<=href="|\ssrc=")[a-z]+\.(?:css|js)(?=")', self.versioned, html)
        tags = []
        for game in self.games:
            folder = FOLDER / game
            tags.append(f'<link rel="stylesheet" href="games/{game}/page.css?v={version(folder / "page.css")}">')
            tags.append(f'<script src="games/{game}/page.js?v={version(folder / "page.js")}"></script>')
        html = html.replace("<!-- GAMES -->", "\n  ".join(tags))
        return web.Response(text=html, content_type="text/html", headers={"Cache-Control": "no-store"})

    def versioned(self, name: re.Match) -> str:
        return f"{name[0]}?v={version(PAGE / name[0])}"

    async def game_file(self, request: web.Request) -> web.FileResponse:
        if request.match_info["game"] not in self.games:
            raise web.HTTPNotFound
        path = FOLDER / request.match_info["game"] / request.match_info["file"]
        return web.FileResponse(path, headers={"Cache-Control": "no-cache"})

    async def file(self, request: web.Request) -> web.FileResponse:
        # Only the files listed in start() get here.
        return web.FileResponse(PAGE / request.path.lstrip("/"), headers={"Cache-Control": "no-cache"})

    # ---- who's playing ------------------------------------------------------------

    async def login(self, request: web.Request) -> web.Response:
        data = await read(request)
        guild_id, channel_id = number(data.get("guild")), number(data.get("channel"))
        guild = self.cog.bot.get_guild(guild_id)
        if guild is None:
            return problem("Open the games from a server that has JakeBot in it.")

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
        return web.json_response({"session": session, "board": self.describe(player), "game": self.wants.pop(user_id, "menu")})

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
                        log.warning("Discord refused a game sign-in: %s", answer.get("error"))
                        return None
                headers = {"Authorization": f"Bearer {answer['access_token']}"}
                async with http.get(f"{DISCORD}/users/@me", headers=headers) as reply:
                    reply.raise_for_status()
                    return int((await reply.json())["id"])
        except (aiohttp.ClientError, TimeoutError) as error:
            log.warning("Couldn't reach Discord for a game sign-in: %s", error)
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
            await self.post(player, self.cog.result(player.id, player.name, day))
        return web.json_response(self.describe(player, wrong or ""))

    async def post(self, player: Player, result: dict) -> None:
        try:
            await player.channel.send(**result)
        except discord.HTTPException as error:
            log.warning("Couldn't post a game result: %s", error)
        else:
            self.cog.bot.dispatch("game_result", player.channel)  # cogs/summary.py posts the day's summary there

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

    # ---- playing Jake's Stack ---------------------------------------------------------

    async def stack(self, request: web.Request) -> web.Response:
        player = self.player(request)
        if player is None:
            return problem("Signed out.", 401)
        return web.json_response(self.describe_stack(player))

    async def stack_guess(self, request: web.Request) -> web.Response:
        player = self.player(request)
        if player is None:
            return problem("Signed out.", 401)
        data = await read(request)
        cog, day = self.cog.bot.get_cog("Stack"), today()
        if data.get("day") != day.isoformat():
            return web.json_response(self.describe_stack(player, "There are new questions! Here are today's."))
        question, amount = data.get("question"), data.get("amount")
        if type(question) is not int or type(amount) is not int:
            return problem("That isn't a number.")

        wrong = cog.game.guess(day, player.id, player.name, player.guild, question, amount)
        if wrong is None and cog.game.is_over(day, player.id) and player.channel is not None:
            await self.post(player, cog.result(player.id, player.name, day))
        return web.json_response(self.describe_stack(player, wrong or ""))

    def describe_stack(self, player: Player, note: str = "") -> dict:
        """Everything the page needs. An answer is only in it once they've finished that question."""
        game, day = self.cog.bot.get_cog("Stack").game, today()
        points, questions = game.points(day, player.id), []
        for i, (q, tries) in enumerate(zip(game.questions_on(day), game.tries(day, player.id))):
            small, ask, big, small_size, big_size, unit, small_picture, big_picture = q
            question = {
                "small": small,
                "ask": ask,
                "big": big,
                "pictures": [small_picture, big_picture],
                "tries": [{"amount": n, "mark": stack_game.mark(n, q)} for n in tries],
                "done": game.is_done(day, player.id, i),
                "points": points[i],
            }
            if question["done"]:
                question["answer"] = stack_game.answer_to(q)
                question["fact"] = f"{big_size:,} {unit} ÷ {small_size:,} {unit}"
            questions.append(question)
        state = {
            "day": day.isoformat(),
            "date": f"{day:%A, %B} {day.day}",
            "max": stack_game.TRIES,
            "most": stack_game.MOST,
            "close": round(stack_game.CLOSE * 100),
            "questions": questions,
            "over": all(q["done"] for q in questions),
            "note": note,
        }
        if state["over"]:
            state["streak"] = game.streak(day, player.id)
            state["next"] = next_word_at(day).timestamp()
            state["results"] = [{"name": n, "score": score} for n, score in game.results_on(day, player.guild)]
        return state

    # ---- the games in games/daily/ -------------------------------------------------------

    async def menu(self, request: web.Request) -> web.Response:
        player = self.player(request)
        if player is None:
            return problem("Signed out.", 401)
        day, stack = today(), self.cog.bot.get_cog("Stack").game
        items = [
            ("word", "Jake's Word", "Guess the five-letter word", "🔤", self.cog.game.is_over(day, player.id)),
            ("stack", "Jake's Stack", "How many of these make one of those?", "🥞", stack.finished(day, player.id)),
        ]
        items += [(g.id, g.name, g.blurb, g.icon, g.finished(day, player.id)) for g in self.games.values()]
        keys = ("id", "name", "blurb", "icon", "done")
        return web.json_response({"date": pretty(day), "games": [dict(zip(keys, item)) for item in items]})

    async def daily(self, request: web.Request) -> web.Response:
        player, game = self.player(request), self.games.get(request.match_info["game"])
        if player is None:
            return problem("Signed out.", 401)
        if game is None:
            return problem("There's no such game.", 404)
        return web.json_response(self.describe_daily(game, player))

    async def daily_move(self, request: web.Request) -> web.Response:
        player, game = self.player(request), self.games.get(request.match_info["game"])
        if player is None:
            return problem("Signed out.", 401)
        if game is None:
            return problem("There's no such game.", 404)
        data, day = await read(request), today()
        if data.get("day") != day.isoformat():
            return web.json_response(self.describe_daily(game, player, "There's a new game! Here's today's."))
        move = data.get("move")
        if not isinstance(move, dict):
            return problem("That move didn't work.")

        wrong = game.make_move(day, player.id, player.name, player.guild, move)
        if wrong is None and game.finished(day, player.id) and player.channel is not None:
            await self.post(player, self.cog.bot.get_cog("Daily").result(game, player.id, day))
        return web.json_response(self.describe_daily(game, player, wrong or ""))

    def describe_daily(self, game: DailyGame, player: Player, note: str = "") -> dict:
        """Everything the page needs. Each game's view() decides what the player may know."""
        day = today()
        puzzle, play = game.day(day)["puzzle"], game.play_of(day, player.id)
        state = {
            "id": game.id,
            "name": game.name,
            "day": day.isoformat(),
            "date": pretty(day),
            "score": game.score(puzzle, play),
            "max": game.max_score(puzzle),
            "over": game.is_over(puzzle, play),
            "note": note,
            "view": game.view(puzzle, play),
        }
        if state["over"]:
            state["streak"] = game.streak(day, player.id)
            state["next"] = next_word_at(day).timestamp()
            state["results"] = [{"name": n, "score": score} for n, score, _ in game.results_on(day, player.guild)]
        return state


def pretty(day) -> str:
    return f"{day:%A, %B} {day.day}"


def version(file: Path) -> str:
    """Changes whenever the file does."""
    return hashlib.sha256(file.read_bytes()).hexdigest()[:12]


async def read(request: web.Request) -> dict:
    """The JSON the page sent, or {} if it isn't what we expect."""
    try:
        data = await request.json()
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def number(text) -> int:
    return int(text) if isinstance(text, str) and text.isascii() and text.isdigit() and len(text) < 25 else 0
