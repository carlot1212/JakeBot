"""Rules for Jake's Stretch, the daily "longer answers are better" game.

Each day has five prompts, like "a fruit". The player names one thing for each, and
every letter stretches Jake's rubber band. An answer that isn't on the list snaps the
band. The band can be tied back together once per prompt, but not twice.

The prompts and their answers are in lists.txt. The top of that file says how to add more.
"""

import random
import re
import unicodedata
from pathlib import Path
from statistics import median

from games.daily_game import DailyGame

# ---- Settings: change these to taste -------------------------------------
PER_DAY = 5  # prompts a day
MISSES = 2  # the miss that ends a prompt with no points
MOST = 10  # points for a great answer
MIDDLE = 5  # points for an answer of middling length
GREAT = 0.9  # how long a great answer is, compared with the longest on the list
EXAMPLES = 3  # how many long answers to show after a prompt
LONGEST = 10  # they're picked from this many of the longest, so they aren't always the same
WAITING = 15  # each day picks from this many prompts, the ones that haven't been used for the longest time
LONGER = 2  # how many letters longer another name for an answer has to be to count instead of it
MAX_LENGTH = 60  # characters in an answer, so nobody can send a novel
FACES = [(10, "🌟"), (8, "💪"), (5, "👍"), (1, "🤏"), (0, "💥")]  # the emoji for at least this many points
# ---------------------------------------------------------------------------


def key(text: str) -> str:
    """Just the letters of an answer: "The Côte d'Ivoire" -> "cotedivoire"."""
    text = unicodedata.normalize("NFKD", text).lower().replace("&", " and ")
    text = re.sub(r"^\s*(a|an|the)\s+", "", text)
    return re.sub(r"[^a-z]", "", text)


def singulars(word: str) -> list[str]:
    """The word, and what it could be the plural of. Some won't be real words, which does no harm."""
    words = [word]
    if word.endswith("s") and not word.endswith("ss"):
        words.append(word[:-1])
    if word.endswith("es"):
        words.append(word[:-2])
    for plural, singles in {"ies": ["y"], "ves": ["f", "fe"], "men": ["man"]}.items():
        if word.endswith(plural):
            words += [word[: -len(plural)] + single for single in singles]
    return [w for w in words if len(w) > 1]


def undouble(word: str) -> str:
    """Drop double letters, which are easy to get wrong: "broccoli" -> "brocoli"."""
    return re.sub(r"(.)\1", r"\1", word)


class Prompt:
    """One prompt from lists.txt, with everything that counts as an answer."""

    def __init__(self, ask: str, group: str) -> None:
        self.ask = ask  # "a fruit"
        self.group = group  # "Food"
        self.answers: list[str] = []
        # The letters someone might type -> the answer it is, and the name for it that's worth the most letters.
        self.exact: dict[str, tuple[str, str]] = {}
        self.loose: dict[str, tuple[str, str]] = {}  # the same for plurals and missing double letters
        # Words from the prompt that people might add to an answer, like "tree" in "oak tree".
        words = [key(word) for word in ask.split()]
        self.extras = [word + end for word in words if len(word) > 2 for end in ("", "s")]

    def add(self, names: list[str]) -> None:
        answer = names[0]
        self.answers.append(answer)
        for name in names:
            found = (answer, self.counted(answer, name))
            self.exact.setdefault(key(name), found)
            for word in singulars(key(name)):
                self.loose.setdefault(word, found)
                self.loose.setdefault(undouble(word), found)

    def counted(self, answer: str, name: str) -> str:
        """The name to count the letters of. A longer name for the same thing, like "breakdancing" for
        "break dance", gets all its letters. A misspelling doesn't, and nor do words from the prompt."""
        padded = any(key(name).endswith(extra) for extra in self.extras)
        return name if len(key(name)) >= len(key(answer)) + LONGER and not padded else answer

    def find(self, text: str) -> tuple[str, str] | None:
        """The answer someone means and the name to count, or None if it isn't on the list."""
        word = key(text)
        while word:
            found = self.look_up(word)
            if found:
                return found
            word = next((word.removesuffix(extra) for extra in self.extras if word.endswith(extra)), "")
        return None

    def look_up(self, word: str) -> tuple[str, str] | None:
        words = singulars(word)
        for known in (self.exact, self.loose):
            for word in words:
                if word in known:
                    return known[word]
        return next((self.loose[undouble(word)] for word in words if undouble(word) in self.loose), None)

    def examples(self, rng: random.Random) -> list[str]:
        """A few long answers, longest first. One more than we show, in case the player's own answer is one of them."""
        longest = sorted(self.answers, key=lambda answer: -len(key(answer)))[:LONGEST]
        return sorted(rng.sample(longest, min(EXAMPLES + 1, len(longest))), key=lambda answer: -len(key(answer)))

    def needs(self) -> list[int]:
        """How many letters it takes to get 1 point, 2 points and so on.

        A middling answer on this list gets MIDDLE points, and one that's nearly as long
        as the longest gets them all. Everything else is in proportion. "The longest" here
        is the third longest, so one or two monsters don't make a prompt harder.
        """
        lengths = sorted((len(key(answer)) for answer in self.answers), reverse=True)
        middle = median(lengths)
        great = max(round(lengths[2] * GREAT), middle + 1)
        needs = [1]  # anything on the list is worth a point
        for points in range(2, MOST + 1):
            if points <= MIDDLE:
                letters = middle * points / MIDDLE
            else:
                letters = middle + (great - middle) * (points - MIDDLE) / (MOST - MIDDLE)
            needs.append(round(letters))
        return needs


def read_lists(file: Path) -> dict[str, Prompt]:
    prompts: dict[str, Prompt] = {}
    group, prompt = "", None
    for line in file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("=="):
            group = line.strip("= ")
        elif line.startswith("["):
            ask = line.strip("[] ")
            prompt = prompts.setdefault(ask, Prompt(ask, group))
        elif prompt:
            for entry in line.split(","):
                names = [name.strip() for name in entry.split("=") if key(name)]
                if names:
                    prompt.add(names)
    return prompts


PROMPTS = read_lists(Path(__file__).with_name("lists.txt"))


def shown(answer: str) -> str:
    return answer[0].upper() + answer[1:]


class Game(DailyGame):
    id = "stretch"
    name = "Jake's Stretch"
    blurb = "Longer answers stretch further"
    icon = "🤸"

    def new_puzzle(self, rng: random.Random, past: list[dict]) -> dict:
        last_used = {prompt["ask"]: day for day, puzzle in enumerate(past) for prompt in puzzle["prompts"]}
        choices = rng.sample(list(PROMPTS), len(PROMPTS))
        choices.sort(key=lambda ask: last_used.get(ask, -1))
        choices = choices[:WAITING]
        rng.shuffle(choices)
        # One from each group first, so a day isn't all food.
        picked, groups = [], set()
        for ask in choices:
            if PROMPTS[ask].group not in groups:
                picked.append(ask)
                groups.add(PROMPTS[ask].group)
        picked += [ask for ask in choices if ask not in picked]
        # The scoring is saved with the puzzle, so adding answers doesn't change it halfway through a day.
        return {
            "prompts": [
                {"ask": ask, "needs": PROMPTS[ask].needs(), "examples": PROMPTS[ask].examples(rng)}
                for ask in picked[:PER_DAY]
            ]
        }

    def new_play(self, puzzle: dict) -> dict:
        # done: the finished prompts, like
        #   {"answer": "break dance", "counted": "breakdancing", "typed": "Breakdancing", "points": 6, "misses": []}
        # misses: what they've tried at the current prompt that wasn't on the list
        return {"done": [], "misses": []}

    def move(self, puzzle: dict, play: dict, move: dict) -> str | None:
        """A move is {"prompt": 0, "answer": "apple"}, where 0 is the first prompt."""
        number, text = move["prompt"], move["answer"]
        if type(number) is not int or type(text) is not str:
            return "That move didn't work."
        if number != len(play["done"]):
            return "You're on a different prompt now. Here it is."  # they have the game open twice
        if len(text) > MAX_LENGTH:
            return "That's too long, even for Jake."
        text = " ".join("".join(c if c.isprintable() else " " for c in text).split())
        if not key(text):
            return "Type an answer first."
        if key(text) in [key(miss) for miss in play["misses"]]:
            return "You already tried that one."

        prompt = puzzle["prompts"][number]
        # A prompt that was taken out of lists.txt today has no answers left, but the game can still be finished.
        found = PROMPTS[prompt["ask"]].find(text) if prompt["ask"] in PROMPTS else None
        if found is None:
            play["misses"].append(text)
            if len(play["misses"]) < MISSES:
                return None
        answer, counted = found or (None, None)
        letters = len(key(counted)) if counted else 0
        points = sum(letters >= need for need in prompt["needs"])
        play["done"].append(
            {"answer": answer, "counted": counted, "typed": text, "points": points, "misses": play["misses"]}
        )
        play["misses"] = []
        return None

    def is_over(self, puzzle: dict, play: dict) -> bool:
        return len(play["done"]) >= len(puzzle["prompts"])

    def view(self, puzzle: dict, play: dict) -> dict:
        done = []
        for prompt, result in zip(puzzle["prompts"], play["done"]):
            answer = result["counted"]
            examples = [name for name in prompt["examples"] if name != result["answer"]][:EXAMPLES]
            done.append({
                "ask": prompt["ask"],
                "answer": answer and shown(answer),
                "letters": len(key(answer)) if answer else 0,
                "typed": result["typed"] if answer and key(result["typed"]) != key(answer) else None,
                "points": result["points"],
                "misses": result["misses"],
                "examples": [{"name": shown(name), "letters": len(key(name))} for name in examples],
            })
        now = None
        if not self.is_over(puzzle, play):
            prompt = puzzle["prompts"][len(done)]
            # needs gives away roughly how long the longest answers are, but not what they are.
            # The page uses it to show what an answer could be worth.
            now = {"ask": prompt["ask"], "needs": prompt["needs"], "misses": play["misses"]}
        return {"count": len(puzzle["prompts"]), "most": MOST, "done": done, "now": now}

    def score(self, puzzle: dict, play: dict) -> int:
        return sum(result["points"] for result in play["done"])

    def max_score(self, puzzle: dict) -> int:
        return MOST * len(puzzle["prompts"])

    def marks(self, puzzle: dict, play: dict) -> str:
        return "".join(next(face for least, face in FACES if r["points"] >= least) for r in play["done"])
