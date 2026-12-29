"""Try the games in a browser on this computer, without Discord.

  python -m games.preview          then open http://127.0.0.1:8770
  python -m games.preview 9000     on another port

You get new puzzles every time you start it, and nothing is saved. It only
listens on this computer, and has nothing to do with the running bot.
"""

import asyncio
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

from aiohttp import web

from games import word_window
from games.daily_game import load_games
from games.stack_game import StackGame
from games.word_game import WordGame


class Preview(word_window.WordWindow):
    async def page(self, request: web.Request) -> web.Response:
        page = await super().page(request)
        page.text = page.text.replace("<body ", '<body data-preview="yes" ')
        return page

    async def login(self, _: web.Request) -> web.Response:
        return word_window.problem("Restart the preview and reload the page.")


async def main() -> None:
    word_window.PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8770
    with tempfile.TemporaryDirectory() as folder:
        data = Path(folder)
        cogs = {
            "Daily": SimpleNamespace(games=load_games(data)),
            "Stack": SimpleNamespace(game=StackGame(data / "stack.json")),
        }
        bot = SimpleNamespace(application_id=0, get_cog=cogs.get)
        window = Preview(SimpleNamespace(bot=bot, game=WordGame(data / "word.json")), "")
        window.players["preview"] = word_window.Player(1, "You", 1, None, time.time())
        await window.start()
        print(f"Open http://127.0.0.1:{word_window.PORT} (press Ctrl+C to stop)", flush=True)
        try:
            await asyncio.Event().wait()
        finally:
            await window.stop()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
