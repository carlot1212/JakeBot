"""Rules and scores for Jake's Word, the daily word game.

There's no Discord code in here: cogs/word.py handles the commands and buttons,
and games/word_window.py the pop-out window.
"""

import json
import logging
import os
import secrets
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

# ---- Settings: change these to taste -------------------------------------
LENGTHS = (5, 5, 5, 5, 5, 5, 5)  # letters in the word, Monday to Sunday (4 to 7)
MAX_GUESSES = 6
ZONE = ZoneInfo("America/Los_Angeles")  # the new word arrives at midnight here
# ---------------------------------------------------------------------------

WORDS_FILE = Path(__file__).parent / "words.txt"

# What each letter of a guess can be.
HIT = "hit"  # right letter, right spot
NEAR = "near"  # in the word, but in another spot
MISS = "miss"  # not in the word (or not that many times)

log = logging.getLogger(__name__)


def today() -> date:
    return datetime.now(ZONE).date()


def next_word_at(day: date) -> datetime:
    """When the word after this day's word arrives."""
    return datetime.combine(day + timedelta(days=1), time(), tzinfo=ZONE)


def load_words() -> dict[int, list[str]]:
    """The answers in words.txt, grouped by length."""
    words: dict[int, list[str]] = {}
    for line in WORDS_FILE.read_text(encoding="utf-8").splitlines():
        for word in line.split("#")[0].lower().split():
            words.setdefault(len(word), []).append(word)
    return words


def check(guess: str, word: str) -> list[str]:
    """HIT, NEAR or MISS for each letter of the guess."""
    marks = [HIT if g == w else MISS for g, w in zip(guess, word)]
    # Each letter of the word can only be used up once, and hits come first.
    left = [w for g, w in zip(guess, word) if g != w]
    for i, letter in enumerate(guess):
        if marks[i] == MISS and letter in left:
            marks[i] = NEAR
            left.remove(letter)
    return marks


class WordGame:
    """Everyone's games, saved to a file after every guess."""

    def __init__(self, file: Path) -> None:
        self.file = file
        self.words: dict[str, str] = {}  # "2027-01-04" -> that day's word
        self.games: dict[str, dict[str, dict]] = {}  # day -> player ID -> {"name", "guild", "guesses"}
        self.load()

    # ---- playing ------------------------------------------------------------

    def word_on(self, day: date) -> str:
        """The day's word. It's picked the first time someone needs it, then remembered.

        Picking it here, rather than working it out from the date, means nobody
        can look up the coming words in the code.
        """
        key = day.isoformat()
        if key not in self.words:
            self.words[key] = self.pick(day)
            self.save()
        return self.words[key]

    def pick(self, day: date) -> str:
        """A random word of the day's length that hasn't been used yet."""
        choices = load_words()[LENGTHS[day.weekday()]]
        used = set(self.words.values())
        return secrets.choice([w for w in choices if w not in used] or choices)

    def reset(self, day: date) -> int:
        """Give the day a new word and clear everyone's guesses for it. Returns how many players had any."""
        key = day.isoformat()
        self.words[key] = self.pick(day)
        cleared = len(self.games.pop(key, {}))
        self.save()
        return cleared

    def guesses(self, day: date, player: int) -> list[str]:
        return self.games.get(day.isoformat(), {}).get(str(player), {}).get("guesses", [])

    def guess(self, day: date, player: int, name: str, guild: int, text: str) -> str | None:
        """Play a guess. Returns what's wrong with it, or None if it counted."""
        text = text.strip().lower()
        word = self.word_on(day)
        guesses = self.guesses(day, player)
        if self.is_over(day, player):
            return "You've already finished today's word."
        if len(text) != len(word) or not (text.isascii() and text.isalpha()):
            return f"Your guess has to be {len(word)} letters, A to Z."
        if text in guesses:
            return f"You already tried {text.upper()}."
        self.games.setdefault(day.isoformat(), {})[str(player)] = {
            "name": name,
            "guild": guild,
            "guesses": [*guesses, text],
        }
        self.save()
        return None

    def is_solved(self, day: date, player: int) -> bool:
        guesses = self.guesses(day, player)
        return bool(guesses) and guesses[-1] == self.words.get(day.isoformat())

    def is_over(self, day: date, player: int) -> bool:
        return self.is_solved(day, player) or len(self.guesses(day, player)) >= MAX_GUESSES

    # ---- scores -------------------------------------------------------------

    def streak(self, today: date, player: int) -> int:
        """Days solved in a row. Not having solved today's word yet doesn't end it."""
        day = today if self.is_over(today, player) else today - timedelta(days=1)
        count = 0
        while self.is_solved(day, player):
            count += 1
            day -= timedelta(days=1)
        return count

    def results_on(self, day: date, guild: int) -> list[tuple[str, int | None]]:
        """(name, guesses needed or None) for everyone who finished that day, best first."""
        results = [
            (game["name"], len(game["guesses"]) if self.is_solved(day, int(player)) else None)
            for player, game in self.games.get(day.isoformat(), {}).items()
            if game["guild"] == guild and self.is_over(day, int(player))
        ]
        return sorted(results, key=lambda r: r[1] or MAX_GUESSES + 1)

    def standings(self, today: date, guild: int) -> list[dict]:
        """Every player's totals in one server: most words solved first, then fewest guesses."""
        players: dict[str, dict] = {}
        for key in sorted(self.games):
            day = date.fromisoformat(key)
            for player, game in self.games[key].items():
                if game["guild"] != guild or not self.is_over(day, int(player)):
                    continue
                row = players.setdefault(player, {"played": 0, "solved": 0, "guesses": 0})
                row["name"] = game["name"]  # days go oldest to newest, so this ends up as their latest name
                row["played"] += 1
                if self.is_solved(day, int(player)):
                    row["solved"] += 1
                    row["guesses"] += len(game["guesses"])
        for player, row in players.items():
            row["average"] = row["guesses"] / row["solved"] if row["solved"] else None
            row["streak"] = self.streak(today, int(player))
        return sorted(players.values(), key=lambda r: (-r["solved"], r["average"] or 0, r["played"]))

    # ---- saving ---------------------------------------------------------------

    def load(self) -> None:
        try:
            saved = json.loads(self.file.read_text(encoding="utf-8"))
            self.words, self.games = saved["words"], saved["games"]
        except FileNotFoundError:
            pass
        except (ValueError, KeyError, TypeError):
            # Keep the damaged file, in case the scores in it can be rescued.
            backup = self.file.with_suffix(".damaged.json")
            os.replace(self.file, backup)
            log.warning("%s is damaged; moved it to %s and starting fresh", self.file, backup.name)

    def save(self) -> None:
        self.file.parent.mkdir(exist_ok=True)
        # Write a new file, then swap it in, so a crash halfway can't wreck the scores.
        new = self.file.with_suffix(".new")
        new.write_text(json.dumps({"words": self.words, "games": self.games}, indent=1), encoding="utf-8")
        os.replace(new, self.file)
