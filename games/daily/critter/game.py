"""Jake's Critter: one of 20 animals is hiding in Jake's bushes. Ask yes-or-no questions to find it.

Each day has 20 animals and 10 questions. Asking one rules out every animal with the other answer.
The fewer questions it takes to name the right animal, the more points.

The animals, questions and fun facts are in animals.py, along with how to add more.
"""

import random

from games.daily_game import DailyGame

from .animals import ALIKE, ANIMALS, FACTS, QUESTIONS

# ---- Settings: change these to taste -------------------------------------
SHOWN = 20  # animals a day
ASKABLE = 10  # questions a day to pick from
POINTS = 10  # for a perfect game
FREE = 4  # questions that don't cost anything. Each one after that costs a point
WRONG_COST = 2  # points lost for a wrong guess
WRONG_ALLOWED = 2  # wrong guesses that don't end the game
REST = 25  # days before the same animal can hide again
ENOUGH = 5  # good questions that must be enough to find any of the animals
# ---------------------------------------------------------------------------


class Game(DailyGame):
    id = "critter"
    name = "Jake's Critter"
    blurb = "What's hiding in the bushes?"
    icon = "🐾"

    # ---- making the puzzle -----------------------------------------------------

    def new_puzzle(self, rng: random.Random, past: list[dict]) -> dict:
        hid = {puzzle["animals"][puzzle["critter"]]["name"] for puzzle in past[-REST:]}
        rested = [name for name in ANIMALS if name not in hid]
        shown = {animal["name"]: day for day, puzzle in enumerate(past) for animal in puzzle["animals"]}
        asked = {question: day for day, puzzle in enumerate(past) for question in puzzle["questions"]}

        # Most tries fail, because there can't be a single "unsure" among the 200 answers. Each takes under a
        # millisecond, though. If it won't work with all of today's wishes, ask for less.
        wishes = ((500, rested, 3, ENOUGH), (1000, rested, 0, ENOUGH), (3000, list(ANIMALS), 0, ASKABLE))
        for tries, pool, guests, enough in wishes:
            for _ in range(tries):
                if picked := pick(rng, pool, shown, asked, guests, enough):
                    names, keys = picked
                    # Any of the 20 is as likely as another, so knowing how they were picked is no help.
                    critter = rng.randrange(len(names))
                    return {
                        "animals": [{"name": name, "icon": ANIMALS[name][0]} for name in names],
                        "questions": [QUESTIONS[key] for key in keys],
                        "answers": [[FACTS[name][key] for key in keys] for name in names],
                        "critter": critter,
                        "facts": list(ANIMALS[names[critter]][2:]),
                    }
        if past:
            return past[0]  # better an old one than none
        raise ValueError("animals.py needs more animals, or fewer that are \"unsure\"")

    # ---- playing ---------------------------------------------------------------

    def new_play(self, puzzle: dict) -> dict:
        return {"turns": []}  # in order, like {"ask": 3} or {"guess": 12}

    def move(self, puzzle: dict, play: dict, move: dict) -> str | None:
        """{"ask": question number} or {"guess": animal number}. The first of each is 0."""
        asks = "ask" in move
        if asks == ("guess" in move):
            return "Ask a question or pick an animal."
        number = move["ask" if asks else "guess"]
        if type(number) is not int or not 0 <= number < len(puzzle["questions" if asks else "animals"]):
            return "That's not one of today's choices."
        left = still_in(puzzle, play["turns"])
        if asks:
            if {"ask": number} in play["turns"]:
                return "You already asked that one."
            if len(left) == 1:
                return "There's only one animal left. Go ahead and name it!"
            play["turns"].append({"ask": number})
        else:
            if number not in left:
                return "That one's already ruled out."
            play["turns"].append({"guess": number})
        return None

    def found(self, puzzle: dict, play: dict) -> bool:
        return {"guess": puzzle["critter"]} in play["turns"]

    def is_over(self, puzzle: dict, play: dict) -> bool:
        return self.found(puzzle, play) or misses(puzzle, play) > WRONG_ALLOWED

    def view(self, puzzle: dict, play: dict) -> dict:
        turns, over = play["turns"], self.is_over(puzzle, play)
        left = still_in(puzzle, turns)
        history = []
        for i, turn in enumerate(turns):
            before, after = still_in(puzzle, turns[:i]), still_in(puzzle, turns[: i + 1])
            step = {**turn, "out": len(before) - len(after)}  # how many it ruled out
            if "ask" in turn:
                step["yes"] = puzzle["answers"][puzzle["critter"]][turn["ask"]]
            else:
                step["right"] = turn["guess"] == puzzle["critter"]
            history.append(step)
        return {
            "animals": [{**animal, "out": i not in left} for i, animal in enumerate(puzzle["animals"])],
            "questions": puzzle["questions"],
            "turns": history,
            "points": self.worth(puzzle, play),  # for getting it right now
            "free": max(0, FREE - questions_asked(play)),
            "points_if_wrong": max(1, self.worth(puzzle, play) - WRONG_COST),
            "wrong_left": max(0, WRONG_ALLOWED - misses(puzzle, play)),  # at 0, the next one ends the game
            "found": self.found(puzzle, play),
            "critter": {"number": puzzle["critter"], "facts": puzzle["facts"]} if over else None,
        }

    # ---- points ----------------------------------------------------------------

    def worth(self, puzzle: dict, play: dict) -> int:
        """The points for naming the right animal with these questions and wrong guesses."""
        extra = max(0, questions_asked(play) - FREE)
        return max(1, POINTS - extra - WRONG_COST * misses(puzzle, play))

    def score(self, puzzle: dict, play: dict) -> int:
        return self.worth(puzzle, play) if self.found(puzzle, play) else 0

    def max_score(self, puzzle: dict) -> int:
        return POINTS

    def marks(self, puzzle: dict, play: dict) -> str:
        return "".join(
            "❓" if "ask" in turn else "✅" if turn["guess"] == puzzle["critter"] else "❌" for turn in play["turns"]
        )


def questions_asked(play: dict) -> int:
    return sum("ask" in turn for turn in play["turns"])


def misses(puzzle: dict, play: dict) -> int:
    return sum("guess" in turn and turn["guess"] != puzzle["critter"] for turn in play["turns"])


def still_in(puzzle: dict, turns: list[dict]) -> list[int]:
    """The animals that fit all the answers and haven't been wrongly guessed."""
    answers, critter = puzzle["answers"], puzzle["critter"]
    asked = [turn["ask"] for turn in turns if "ask" in turn]
    wrong = [turn["guess"] for turn in turns if "guess" in turn and turn["guess"] != critter]
    return [
        i for i, animal in enumerate(answers) if i not in wrong and all(animal[q] == answers[critter][q] for q in asked)
    ]


# ---- picking a day's animals and questions --------------------------------------


def pick(
    rng: random.Random, pool: list[str], shown: dict[str, int], asked: dict[str, int], guests: int, enough: int
) -> tuple[list[str], list[str]] | None:
    """Try to pick a day's animals and questions. Returns None if they don't work together.

    shown and asked say when each one last came up. guests is how many animals to bring back
    after a long time, and enough is how many good questions must be enough to find any animal.
    """
    # Start with animals and a question that haven't been seen for a while.
    oldest = sorted(rng.sample(pool, len(pool)), key=lambda name: shown.get(name, -1))
    must = rng.sample(oldest[:SHOWN], guests)
    questions = sorted(rng.sample(list(QUESTIONS), len(QUESTIONS)), key=lambda key: asked.get(key, -1))
    first = rng.choice(questions[:ASKABLE])
    rng.shuffle(questions)
    questions.sort(key=lambda key: key != first)

    keys: list[str] = []
    fits = pool  # the animals with a sure answer to every question so far
    for key in questions:
        if any(key in group and group & set(keys) for group in ALIKE):
            continue
        sure = [name for name in fits if FACTS[name][key] is not None]
        yes = sum(FACTS[name][key] for name in sure)
        if len(sure) < SHOWN * 1.5 or min(yes, len(sure) - yes) < 3 or not set(must) <= set(sure):
            continue
        keys.append(key)
        fits = sure
        if len(keys) == ASKABLE:
            break
    else:
        return None

    # No two animals may have all the same answers, or nobody could tell them apart.
    different = {}
    for name in must + rng.sample(fits, len(fits)):
        different.setdefault(tuple(FACTS[name][key] for key in keys), name)
    others = [name for name in different.values() if name not in must]
    if len(different) < SHOWN or len(others) + guests != len(different):
        return None
    names = must + rng.sample(others, SHOWN - guests)
    rng.shuffle(names)

    # Every question has to be worth asking, and no two may split the animals the same way.
    splits = {frozenset(name for name in names if FACTS[name][key]) for key in keys}
    splits |= {frozenset(names) - split for split in splits}
    if len(splits) < ASKABLE * 2 or min(map(len, splits)) < 2:
        return None
    if questions_needed(names, keys) > enough:
        return None
    return names, keys


def questions_needed(names: list[str], keys: list[str]) -> int:
    """How many questions it takes, at worst, for someone who always asks the one that splits the animals best."""
    if len(names) < 2:
        return 0
    halves = []
    for key in keys:
        yes = [name for name in names if FACTS[name][key]]
        no = [name for name in names if not FACTS[name][key]]
        halves.append((yes, no))
    yes, no = min(halves, key=lambda half: abs(len(half[0]) - len(half[1])))
    return 1 + max(questions_needed(yes, keys), questions_needed(no, keys))
