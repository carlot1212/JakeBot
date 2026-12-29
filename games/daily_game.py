"""What all the daily games in games/daily/ share: puzzles, saving, scores and streaks.

Each game is a folder in games/daily/ with three files:

  game.py    the rules: a class called Game, based on DailyGame below
  page.js    draws the game in the pop-out window
  page.css   how it looks

New folders are picked up when the bot starts. There's no Discord code in here:
cogs/daily.py handles the commands, and games/word_window.py the window.
"""

import copy
import importlib
import json
import logging
import os
import random
from datetime import date, timedelta
from pathlib import Path

FOLDER = Path(__file__).parent / "daily"

log = logging.getLogger(__name__)


class DailyGame:
    """One daily game. A game fills in the settings and the methods in the first half."""

    id = ""  # the folder's name
    name = ""  # "Jake's ..."
    blurb = ""  # a few words for the menu
    icon = ""  # one emoji for the menu

    def new_puzzle(self, rng: random.Random, past: list[dict]) -> dict:
        """Make a day's puzzle, answers included. past has the earlier puzzles, oldest first, to avoid repeats."""
        raise NotImplementedError

    def new_play(self, puzzle: dict) -> dict:
        """What a player's game looks like before their first move."""
        raise NotImplementedError

    def move(self, puzzle: dict, play: dict, move: dict) -> str | None:
        """Play a move by changing play. Returns what's wrong with it, or None if it counted.

        The move comes from the page, which can be tampered with, so check everything in it.
        """
        raise NotImplementedError

    def is_over(self, puzzle: dict, play: dict) -> bool:
        raise NotImplementedError

    def view(self, puzzle: dict, play: dict) -> dict:
        """Everything the page may know. Leave the answers out until the player has earned them."""
        raise NotImplementedError

    def score(self, puzzle: dict, play: dict) -> int:
        """Points so far. More is better."""
        raise NotImplementedError

    def max_score(self, puzzle: dict) -> int:
        raise NotImplementedError

    def marks(self, puzzle: dict, play: dict) -> str:
        """A line of emoji for the channel that shows how it went without giving anything away."""
        return ""

    # ---- the rest is the same for every game ------------------------------------

    def __init__(self, file: Path) -> None:
        self.file = file
        # "2027-01-04" -> {"puzzle": ..., "players": {player ID: {"name", "guild", "play", "over", "score", "max"}}}
        self.days: dict[str, dict] = {}
        self.load()

    def day(self, day: date) -> dict:
        """The day's puzzle and players. The puzzle is made the first time someone needs it, then remembered."""
        key = day.isoformat()
        if key not in self.days:
            past = [self.days[past]["puzzle"] for past in sorted(self.days)]
            puzzle = self.new_puzzle(random.Random(), past)
            # Going through JSON now means it looks the same today as after a restart.
            self.days[key] = {"puzzle": json.loads(json.dumps(puzzle)), "players": {}}
            self.save()
        return self.days[key]

    def play_of(self, day: date, player: int) -> dict:
        today = self.day(day)
        entry = today["players"].get(str(player))
        return entry["play"] if entry else self.new_play(today["puzzle"])

    def make_move(self, day: date, player: int, name: str, guild: int, move: dict) -> str | None:
        """Play a move. Returns what's wrong with it, or None if it counted."""
        today = self.day(day)
        puzzle = today["puzzle"]
        play = copy.deepcopy(self.play_of(day, player))
        if self.is_over(puzzle, play):
            return "You've already finished today's game."
        try:
            wrong = self.move(puzzle, play, move)
        except (KeyError, IndexError, TypeError, ValueError, AttributeError):
            log.warning("%s couldn't use the move %.200r", self.name, move, exc_info=True)
            return "That move didn't work."
        if wrong:
            return wrong
        today["players"][str(player)] = {
            "name": name,
            "guild": guild,
            "play": play,
            "over": self.is_over(puzzle, play),
            "score": self.score(puzzle, play),
            "max": self.max_score(puzzle),
        }
        self.save()
        return None

    def finished(self, day: date, player: int) -> bool:
        return self.days.get(day.isoformat(), {}).get("players", {}).get(str(player), {}).get("over", False)

    # ---- scores -------------------------------------------------------------------

    def results_on(self, day: date, guild: int) -> list[tuple[str, int, int]]:
        """(name, points, most points) for everyone in the server who finished that day, best first."""
        players = self.days.get(day.isoformat(), {}).get("players", {}).values()
        results = [(p["name"], p["score"], p["max"]) for p in players if p["guild"] == guild and p["over"]]
        return sorted(results, key=lambda r: -r[1])

    def standings(self, guild: int) -> list[dict]:
        """Every player's totals in one server, most points first."""
        rows: dict[str, dict] = {}
        for key in sorted(self.days):
            for player, entry in self.days[key]["players"].items():
                if entry["guild"] != guild or not entry["over"]:
                    continue
                row = rows.setdefault(player, {"played": 0, "points": 0})
                row["name"] = entry["name"]  # days go oldest to newest, so this ends up as their latest name
                row["played"] += 1
                row["points"] += entry["score"]
        return sorted(rows.values(), key=lambda r: (-r["points"], r["played"]))

    def streak(self, today: date, player: int) -> int:
        """Days finished in a row. Not having finished today yet doesn't end it."""
        day = today if self.finished(today, player) else today - timedelta(days=1)
        count = 0
        while self.finished(day, player):
            count += 1
            day -= timedelta(days=1)
        return count

    # ---- saving ---------------------------------------------------------------------

    def load(self) -> None:
        try:
            self.days = json.loads(self.file.read_text(encoding="utf-8"))["days"]
        except FileNotFoundError:
            pass
        except (ValueError, KeyError, TypeError):
            # Keep the damaged file, in case the scores in it can be rescued.
            backup = self.file.with_suffix(".damaged.json")
            os.replace(self.file, backup)
            log.warning("%s is damaged; moved it to %s and starting fresh", self.file, backup.name)

    def save(self) -> None:
        self.file.parent.mkdir(parents=True, exist_ok=True)
        # Write a new file, then swap it in, so a crash halfway can't wreck the scores.
        new = self.file.with_suffix(".new")
        # json.dumps writes special characters as codes, so nothing a player types can break the file.
        new.write_text(json.dumps({"days": self.days}), encoding="utf-8")
        os.replace(new, self.file)


def load_games(data: Path) -> dict[str, DailyGame]:
    """Every game in games/daily/, by ID. A broken one is left out, so it can't stop the bot."""
    games = {}
    for folder in sorted(FOLDER.iterdir()):
        if not folder.is_dir() or folder.name.startswith(("_", ".")):
            continue
        missing = [name for name in ("game.py", "page.js", "page.css") if not (folder / name).is_file()]
        if missing:
            log.warning("Leaving out the game in %s: it has no %s", folder, " or ".join(missing))
            continue
        try:
            game = importlib.import_module(f"games.daily.{folder.name}.game").Game(data / f"{folder.name}.json")
        except Exception:
            log.exception("Couldn't load the game in %s", folder)
            continue
        games[game.id] = game
    return games
