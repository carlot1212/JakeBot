"""Jake's Chain: a daily word chain.

Each day has a theme (animals, food, jobs...) and a starting word. Every answer has to
fit the theme and start with the last letter of the one before: tiger, rabbit, toad...
12 answers finish the chain, and 3 misses end the game early. Ending a word on one of
the day's golden letters is worth a bonus point.

The themes and the words that count are in themes.txt, which says how to add more.
"""

import random
import re
import unicodedata
from pathlib import Path

from games.daily_game import DailyGame

# ---- Settings: change these to taste -------------------------------------
GOAL = 12  # links that finish the chain, worth a point each
MISSES = 3  # this many misses end the game
GOLD = 3  # golden letters a day, worth a bonus point each
GOLD_WORDS = 8  # a letter can only be golden if at least this many of the theme's words end with it...
GOLD_SHARE = 0.12  # ...but no more than this share of them, or it's too easy
PLENTY = 8  # "Give me a new letter" picks one that at least this many of the theme's words start with
LONGEST = 60  # characters in an answer
# ---------------------------------------------------------------------------

LETTERS = "abcdefghijklmnopqrstuvwxyz"


def plain(text: str) -> str:
    """Only the letters and numbers, without capitals or accents: "Crème Brûlée" -> "cremebrulee"."""
    text = unicodedata.normalize("NFKD", text.replace("&", " and ")).casefold()
    return re.sub(r"[^a-z0-9]", "", text)


def simple_plurals(name: str) -> list[str]:
    if re.search(r"(?:[sxz]|ch|sh)$", name):
        return [name + "es"]
    if re.search(r"[^aeiou]y$", name):
        return [name[:-1] + "ies"]
    if name.endswith("man"):
        return [name[:-2] + "en", name + "s"]
    if name.endswith("o"):
        return [name + "s", name + "es"]
    return [name + "s"]


class Theme:
    def __init__(self, name: str) -> None:
        self.name = name
        self.info = {"icon": "", "nouns": "", "about": "", "start": "", "plurals": "yes"}  # the lines with a :
        self.answers: list[list[str]] = []  # each answer is a list of its names, main name first

    def prepare(self) -> None:
        """Get everything ready to look up, once all the answers are in."""
        # "icecream" -> ("ice cream", "ice cream"): the answer's main name, and how to write what was typed
        self.names: dict[str, tuple[str, str]] = {}
        # letter -> every (main name, name) that starts or ends with it
        self.starting: dict[str, list[tuple[str, str]]] = {letter: [] for letter in LETTERS}
        self.ending: dict[str, list[tuple[str, str]]] = {letter: [] for letter in LETTERS}
        for names in self.answers:
            for name in names:
                self.names.setdefault(plain(name), (names[0], name))
                self.starting[plain(name)[0]].append((names[0], name))
                self.ending[plain(name)[-1]].append((names[0], name))
        if self.info["plurals"] == "yes":
            for names in self.answers:
                for name in names:
                    for plural in simple_plurals(name):
                        self.names.setdefault(plain(plural), (names[0], plural))
        self.start = [word.strip() for word in self.info["start"].split(",") if self.find(word)]
        self.start = self.start or [names[0] for names in self.answers]

    def find(self, text: str) -> tuple[str, str] | None:
        """(the answer's main name, how to write it) for what a player typed, if it's on the list."""
        without = re.sub(r"^\s*(?:the|an?)\s+", "", text, flags=re.IGNORECASE)  # "the Bahamas"
        return self.names.get(plain(text)) or self.names.get(plain(without))

    def nearly(self, typed: str) -> bool:
        """Whether it's one slip away from something on the list, so it's probably a typing mistake."""
        return len(typed) >= 5 and any(name[0] == typed[0] and one_slip(name, typed) for name in self.names)

    def golden(self) -> list[str]:
        """Letters that are possible to end on, but not too easy. Adding an s would be too easy."""
        most = len(self.answers) * GOLD_SHARE
        counts = {letter: len({answer for answer, _ in names}) for letter, names in self.ending.items()}
        return [letter for letter in LETTERS if letter != "s" and GOLD_WORDS <= counts[letter] <= most]


def one_slip(a: str, b: str) -> bool:
    """Whether they're the same apart from one wrong, missing or extra letter, or two swapped ones."""
    while a and b and a[0] == b[0]:
        a, b = a[1:], b[1:]
    while a and b and a[-1] == b[-1]:
        a, b = a[:-1], b[:-1]
    return (len(a) <= 1 and len(b) <= 1) or (len(a) == 2 and a == b[::-1])


def read_themes(file: Path) -> dict[str, Theme]:
    themes: dict[str, Theme] = {}
    # NFC keeps é as one character, so the page can count along with us.
    for line in unicodedata.normalize("NFC", file.read_text(encoding="utf-8")).splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            name = line.strip("[]")
            theme = themes[name] = Theme(name)
        elif ":" in line:
            key, _, value = line.partition(":")
            theme.info[key.strip()] = value.strip()
        else:
            for answer in line.split(","):
                names = [name.strip() for name in answer.split("=")]
                names = [name for name in names if re.search(r"^[a-z](.*[a-z])?$", plain(name))]
                if names:
                    theme.answers.append(names)
    for theme in themes.values():
        theme.prepare()
    return themes


THEMES = read_themes(Path(__file__).with_name("themes.txt"))


def longest_ago(rng: random.Random, choices: list[str], used: list[str]) -> str:
    """A random choice that hasn't been used, or else the one that was used the longest ago."""
    last_used = {choice: i for i, choice in enumerate(used)}
    return min(rng.sample(choices, len(choices)), key=lambda choice: last_used.get(choice, -1))


def words_left(play: dict, names: list[tuple[str, str]]) -> list[str]:
    """One name for each answer that isn't in the chain yet."""
    used = {link["answer"] for link in play["links"]}
    left: dict[str, str] = {}
    for answer, name in names:
        if answer not in used:
            left.setdefault(answer, name)
    return list(left.values())


def golds_won(play: dict) -> set[str]:
    return {plain(link["word"])[-1] for link in play["links"] if link["gold"]}


class Game(DailyGame):
    id = "chain"
    name = "Jake's Chain"
    blurb = "Link words by their last letter"
    icon = "🔗"

    def new_puzzle(self, rng: random.Random, past: list[dict]) -> dict:
        theme = THEMES[longest_ago(rng, list(THEMES), [p.get("theme") for p in past])]
        golden = theme.golden()
        spares = [letter for letter in LETTERS if len({answer for answer, _ in theme.starting[letter]}) >= PLENTY]
        return {
            "theme": theme.name,
            "start": longest_ago(rng, theme.start, [p.get("start") for p in past]),
            "gold": sorted(rng.sample(golden, min(GOLD, len(golden)))),
            # "Give me a new letter" goes through these in order, so it's the same for everyone.
            "spares": rng.sample(spares, len(spares)),
        }

    def new_play(self, puzzle: dict) -> dict:
        theme, start = THEMES[puzzle["theme"]], puzzle["start"]
        play = {
            "links": [],  # the starting word, then each answer
            "misses": [],  # what they typed
            "swapped": False,  # whether they've used "Give me a new letter"
            "say": "",  # what Jake says about their last move
        }
        self.add_link(theme, play, *(theme.find(start) or (start, start)))
        return play

    def add_link(self, theme: Theme, play: dict, answer: str, word: str) -> dict:
        """Add a word to the chain and work out which letter comes next."""
        link = {"answer": answer, "word": word, "next": "", "at": -1, "gold": False}
        play["links"].append(link)
        # The last letter, or the nearest one before it that still has words left, so nobody gets stuck.
        for at in reversed(range(len(word))):
            if words_left(play, theme.starting.get(plain(word[at]), [])):
                link["next"], link["at"] = plain(word[at]), at
                break
        else:
            # No theme here is small enough for this to happen, but a new one could be.
            link["next"] = next(letter for letter in LETTERS if words_left(play, theme.starting[letter]))
        return link

    # ---- moves ----------------------------------------------------------------

    def move(self, puzzle: dict, play: dict, move: dict) -> str | None:
        theme = THEMES[puzzle["theme"]]
        if move.get("swap") is True:
            return self.new_letter(puzzle, theme, play)
        text = move.get("word")
        if not isinstance(text, str):
            return "Type a word first."
        if len(text) > LONGEST:
            return "That's too long to fit on the paper."
        typed = plain(text)
        if not typed:
            return "Type a word first."

        # Slips that don't cost anything.
        letter = play["links"][-1]["next"]
        found = theme.find(text)
        for link in play["links"]:
            if found and link["answer"] == found[0]:
                same = "" if plain(link["word"]) == plain(found[1]) else "That's the same thing as "
                return f"{same}“{link['word']}”{', which' if same else ''} is already in the chain. Try another one."
        if (plain(found[1]) if found else typed)[0] != letter:
            return f"The next word has to start with {letter.upper()}. No harm done, try again."
        if not found:
            if typed in [plain(miss) for miss in play["misses"]]:
                return "You already tried that one."
            if theme.nearly(typed):
                return "That's very close to one on my list. Check the spelling, it hasn't cost you anything."
            return self.miss(theme, play, text)

        answer, word = found
        link = self.add_link(theme, play, answer, word)
        last = plain(word)[-1]
        link["gold"] = last in puzzle["gold"] and last not in golds_won(play)
        said = [f"Golden {last.upper()}! That's a bonus point." if link["gold"] else f"Added “{word}”."]
        if len(play["links"]) > GOAL:
            said.append(f"That's {GOAL} links, and the chain is finished!")
        elif link["next"] != last:
            said.append(
                f"No {theme.info['nouns']} are left that start with {last.upper()}, "
                f"so Jake passes the chain on to {link['next'].upper()}."
            )
        else:
            said.append(f"Next letter: {last.upper()}.")
        play["say"] = " ".join(said)
        return None

    def miss(self, theme: Theme, play: dict, text: str) -> None:
        text = " ".join("".join(letter for letter in text if letter.isprintable()).split())
        play["misses"].append(text)
        left = MISSES - len(play["misses"])
        rest = f"{left} {'miss' if left == 1 else 'misses'} left." if left else "That was your last miss."
        play["say"] = f"“{text}” isn't on my list of {theme.info['nouns']}. {rest}"

    def new_letter(self, puzzle: dict, theme: Theme, play: dict) -> str | None:
        if play["swapped"]:
            return "You've already had your new letter."
        link = play["links"][-1]
        choices = [spare for spare in puzzle["spares"] if spare != link["next"] and words_left(play, theme.starting[spare])]
        if not choices:
            return "There's no better letter to give you."
        link["next"], link["at"], play["swapped"] = choices[0], -1, True
        play["say"] = f"Jake snips off the old letter. Your new one is {choices[0].upper()}."
        return None

    # ---- how it's going ----------------------------------------------------------

    def is_over(self, puzzle: dict, play: dict) -> bool:
        return len(play["links"]) > GOAL or len(play["misses"]) >= MISSES

    def view(self, puzzle: dict, play: dict) -> dict:
        theme, over = THEMES[puzzle["theme"]], self.is_over(puzzle, play)
        won = golds_won(play)
        view = {
            "theme": theme.name,
            "icon": theme.info["icon"],
            "about": theme.info["about"],
            "goal": GOAL,
            "links": [{key: link[key] for key in ("word", "next", "at", "gold")} for link in play["links"]],
            "gold": [{"letter": letter, "won": letter in won} for letter in puzzle["gold"]],
            "misses": play["misses"],
            "most": MISSES,
            "swapped": play["swapped"],
            "say": play["say"],
            "ideas": [],
        }
        if over:
            # A few words that would have worked. Short ones are usually the ones people know.
            letter = play["links"][-1]["next"]
            missed = [(f"Starting with {letter.upper()}", theme.starting[letter])] if len(play["links"]) <= GOAL else []
            missed += [(f"Ending with {gold.upper()}", theme.ending[gold]) for gold in puzzle["gold"] if gold not in won]
            view["ideas"] = [{"text": text, "words": sorted(words_left(play, names), key=len)[:3]} for text, names in missed]
        return view

    def score(self, puzzle: dict, play: dict) -> int:
        return len(play["links"]) - 1 + sum(link["gold"] for link in play["links"])

    def max_score(self, puzzle: dict) -> int:
        return GOAL + len(puzzle["gold"])

    def marks(self, puzzle: dict, play: dict) -> str:
        return "".join("🌟" if link["gold"] else "🔗" for link in play["links"][1:]) + "❌" * len(play["misses"])
