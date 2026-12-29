"""Rules and scores for Jake's Stack, the daily "how many of these make one of those?" game.

There's no Discord code in here: cogs/stack.py handles the commands, and
games/word_window.py the pop-out window it shares with Jake's Word.
"""

import json
import logging
import os
import random
from datetime import date, timedelta
from pathlib import Path

# ---- Settings: change these to taste -------------------------------------
PER_DAY = 4  # questions a day
TRIES = 3  # tries at each question. Getting it on the first try is worth this many points
CLOSE = 0.1  # how near counts as right (0.1 = 10%)
MOST = 100_000  # the right end of the slider, so no answer can be bigger

# (small thing, how to ask it, big thing, size of the small one, size of the big one, unit, pictures of both)
# Both sizes use the same unit. Sizes are typical or rounded figures.
QUESTIONS = [
    ("giraffes", "standing on each other would be as tall as", "the Eiffel Tower", 5, 330, "m", "🦒", "🗼"),
    ("school buses", "end to end would be as long as", "the Golden Gate Bridge", 12, 2737, "m", "🚌", "🌉"),
    ("African elephants", "would weigh as much as", "a big blue whale", 6, 150, "tonnes", "🐘", "🐋"),
    ("Empire State Buildings", "stacked up would be as tall as", "Mount Everest", 443, 8849, "m", "🏢", "🏔️"),
    ("laps of a running track", "would be as long as", "a marathon", 400, 42195, "m", "🏃", "🏅"),
    ("cans of soda", "would fill", "a bathtub", 0.355, 150, "liters", "🥫", "🛁"),
    ("bathtubs", "of water would fill", "an Olympic swimming pool", 150, 2500000, "liters", "🛁", "🏊"),
    ("3-minute songs", "in a row would last", "a whole day", 3, 1440, "minutes", "🎵", "🌞"),
    ("Earths", "side by side would reach", "the Moon", 12742, 384400, "km", "🌍", "🌕"),
    ("bananas", "end to end would be as long as", "a football field with its end zones", 0.18, 109.7, "m", "🍌", "🏈"),
    ("Earths", "side by side would be as wide as", "the Sun", 12742, 1391000, "km", "🌍", "🌞"),
    ("22-minute sitcom episodes", "in a row would last", "a whole year", 22, 525600, "minutes", "📺", "📅"),
    ("bowling balls", "would weigh as much as", "a family car", 6, 1500, "kg", "🎳", "🚗"),
    ("king-size beds", "end to end would be as long as", "a jumbo jet", 2.03, 70.7, "m", "🛏️", "✈️"),
    ("soda cans", "stacked up would reach", "a basketball hoop", 12.2, 305, "cm", "🥫", "🏀"),
    ("house cats", "would weigh as much as", "a concert grand piano", 4.5, 480, "kg", "🐈", "🎹"),
    ("tennis courts", "end to end would be as long as the height of", "the Burj Khalifa", 23.77, 828, "m", "🎾", "🏙️"),
    ("bowling lanes", "end to end would be as long as", "the Titanic", 18.3, 269, "m", "🎳", "🚢"),
    ("two-minute tooth brushings", "in a row would last", "a whole week", 2, 10080, "minutes", "🪥", "📆"),
    ("tablespoons", "of milk would fill", "a gallon jug", 14.79, 3785, "ml", "🥄", "🥛"),
]
# ---------------------------------------------------------------------------

log = logging.getLogger(__name__)


def answer_to(question: list) -> int:
    return round(question[4] / question[3])


def mark(amount: int, question: list) -> str:
    """"close" if it counts as right, otherwise "few" or "many"."""
    answer = question[4] / question[3]
    if abs(amount - answer) <= answer * CLOSE:
        return "close"
    return "few" if amount < answer else "many"


class StackGame:
    """Everyone's games, saved to a file after every try."""

    def __init__(self, file: Path) -> None:
        self.file = file
        self.questions: dict[str, list[list]] = {}  # "2027-01-04" -> that day's questions
        self.games: dict[str, dict[str, dict]] = {}  # day -> player ID -> {"name", "guild", "tries"}
        self.load()

    # ---- playing ------------------------------------------------------------

    def questions_on(self, day: date) -> list[list]:
        """The day's questions, picked at random the first time someone needs them, then remembered."""
        key = day.isoformat()
        if key not in self.questions:
            # Go for the ones that haven't been asked for the longest time.
            last_asked = {q[0] + q[2]: past for past in sorted(self.questions) for q in self.questions[past]}
            choices = random.sample(QUESTIONS, len(QUESTIONS))
            choices.sort(key=lambda q: last_asked.get(q[0] + q[2], ""))
            self.questions[key] = [list(q) for q in choices[:PER_DAY]]
            self.save()
        return self.questions[key]

    def tries(self, day: date, player: int) -> list[list[int]]:
        """The player's tries at each of the day's questions."""
        game = self.games.get(day.isoformat(), {}).get(str(player))
        return game["tries"] if game else [[] for _ in self.questions_on(day)]

    def guess(self, day: date, player: int, name: str, guild: int, number: int, amount: int) -> str | None:
        """Play a try at a question (0 is the first). Returns what's wrong with it, or None if it counted."""
        tries = self.tries(day, player)
        if not 0 <= number < len(tries):
            return "There's no such question."
        if self.is_done(day, player, number):
            return "You've already finished that question."
        if not 1 <= amount <= MOST:
            return f"Pick a number from 1 to {MOST:,}."
        if amount in tries[number]:
            return f"You already tried {amount:,}."
        tries = [[*t, amount] if i == number else t for i, t in enumerate(tries)]
        self.games.setdefault(day.isoformat(), {})[str(player)] = {"name": name, "guild": guild, "tries": tries}
        self.save()
        return None

    def points(self, day: date, player: int) -> list[int]:
        """The points for each question so far."""
        return [
            TRIES + 1 - len(tries) if tries and mark(tries[-1], question) == "close" else 0
            for question, tries in zip(self.questions_on(day), self.tries(day, player))
        ]

    def is_done(self, day: date, player: int, number: int) -> bool:
        return self.points(day, player)[number] > 0 or len(self.tries(day, player)[number]) >= TRIES

    def is_over(self, day: date, player: int) -> bool:
        return all(self.is_done(day, player, i) for i in range(len(self.questions_on(day))))

    # ---- scores -------------------------------------------------------------

    def results_on(self, day: date, guild: int) -> list[tuple[str, int]]:
        """(name, points) for everyone who finished that day, best first."""
        results = [
            (game["name"], sum(self.points(day, int(player))))
            for player, game in self.games.get(day.isoformat(), {}).items()
            if game["guild"] == guild and self.is_over(day, int(player))
        ]
        return sorted(results, key=lambda r: -r[1])

    def standings(self, guild: int) -> list[dict]:
        """Every player's totals in one server, most points first."""
        players: dict[str, dict] = {}
        for key in sorted(self.games):
            day = date.fromisoformat(key)
            for player, game in self.games[key].items():
                if game["guild"] != guild or not self.is_over(day, int(player)):
                    continue
                row = players.setdefault(player, {"played": 0, "points": 0})
                row["name"] = game["name"]  # days go oldest to newest, so this ends up as their latest name
                row["played"] += 1
                row["points"] += sum(self.points(day, int(player)))
        return sorted(players.values(), key=lambda r: (-r["points"], r["played"]))

    def streak(self, today: date, player: int) -> int:
        """Days finished in a row. Not having finished today yet doesn't end it."""
        day = today if self.finished(today, player) else today - timedelta(days=1)
        count = 0
        while self.finished(day, player):
            count += 1
            day -= timedelta(days=1)
        return count

    def finished(self, day: date, player: int) -> bool:
        return str(player) in self.games.get(day.isoformat(), {}) and self.is_over(day, player)

    # ---- saving ---------------------------------------------------------------

    def load(self) -> None:
        try:
            saved = json.loads(self.file.read_text(encoding="utf-8"))
            self.questions, self.games = saved["questions"], saved["games"]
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
        data = {"questions": self.questions, "games": self.games}
        new.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(new, self.file)
