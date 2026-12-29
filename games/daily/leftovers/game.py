"""Jake's Leftovers, the daily "what goes with what?" game.

Jake is packing his fridge. There are fourteen words on the shelves: three lunchboxes
of four words that belong together, and two leftovers that don't fit in any of them.
Pack the boxes without making too many mistakes, then work out what links the leftovers.

The puzzles are in puzzles.py, which also says how to add one and checks them.
"""

import random

from games.daily.leftovers.puzzles import PUZZLES
from games.daily_game import DailyGame

# ---- Settings: change these to taste -------------------------------------
MISTAKES = 4  # this many ends the game
BOX_POINTS = 3  # for each box packed. Every mistake takes one point off
LINK_POINTS = 3  # for working out what links the leftovers
# ---------------------------------------------------------------------------

MARKS = {4: "🍱", 3: "🟡", 2: "🟠", 1: "🔴"}  # by how many of the four belonged together


def together(puzzle: dict, four: list[str]) -> int:
    """The most words out of these four that go in the same box."""
    return max(len(set(four) & set(box["words"])) for box in puzzle["boxes"])


class Game(DailyGame):
    id = "leftovers"
    name = "Jake's Leftovers"
    blurb = "Pack three lunchboxes. What's left?"
    icon = "🍱"

    def new_puzzle(self, rng: random.Random, past: list[dict]) -> dict:
        # Go for one that's never been used, or else the one from the longest time ago.
        last_used = {" ".join(puzzle["leftovers"]): day for day, puzzle in enumerate(past)}
        choices = rng.sample(PUZZLES, len(PUZZLES))
        chosen = min(choices, key=lambda puzzle: last_used.get(puzzle["leftovers"], -1))

        boxes = [{"label": label, "words": words.split()} for label, words in chosen["boxes"].items()]
        leftovers = chosen["leftovers"].split()
        words = [word for box in boxes for word in box["words"]] + leftovers
        links = [chosen["link"], *chosen["wrong"]]
        return {
            "words": rng.sample(words, len(words)),
            "boxes": boxes,
            "leftovers": leftovers,
            "link": chosen["link"],
            "choices": rng.sample(links, len(links)),
        }

    def new_play(self, puzzle: dict) -> dict:
        # tries has every four they tried to pack; link is which choice they made at the end.
        return {"tries": [], "link": None}

    # ---- playing ------------------------------------------------------------

    def move(self, puzzle: dict, play: dict, move: dict) -> str | None:
        """{"pack": [four words]} packs a box, and {"link": 0 to 3} answers the last question."""
        packed = self.packed(puzzle, play)
        if len(packed) == len(puzzle["boxes"]):
            choice = move.get("link")
            if type(choice) is not int or not 0 <= choice < len(puzzle["choices"]):
                return "Pick one of the answers."
            play["link"] = choice
            return None

        four = move.get("pack")
        if type(four) is not list or len(four) != 4 or any(type(word) is not str for word in four):
            return "Pick four words to pack."
        four = sorted(set(four))  # in order, so the same four always look the same
        if len(four) != 4:
            return "Pick four different words."
        if not set(four) <= set(self.shelf(puzzle, play)):
            return "Those aren't all on the shelf."
        if four in play["tries"]:
            return "You already tried those four, so that one's free. Swap something!"
        play["tries"].append(four)
        return None

    def packed(self, puzzle: dict, play: dict) -> list[dict]:
        """The boxes they've packed, in the order they packed them."""
        return [box for four in play["tries"] for box in puzzle["boxes"] if set(four) == set(box["words"])]

    def shelf(self, puzzle: dict, play: dict) -> list[str]:
        """The words that aren't in a box yet."""
        gone = {word for box in self.packed(puzzle, play) for word in box["words"]}
        return [word for word in puzzle["words"] if word not in gone]

    def mistakes(self, puzzle: dict, play: dict) -> int:
        return len(play["tries"]) - len(self.packed(puzzle, play))

    def is_over(self, puzzle: dict, play: dict) -> bool:
        return play["link"] is not None or self.mistakes(puzzle, play) >= MISTAKES

    # ---- what the page may know -------------------------------------------------

    def view(self, puzzle: dict, play: dict) -> dict:
        packed = self.packed(puzzle, play)
        all_packed = len(packed) == len(puzzle["boxes"])
        view = {
            "shelf": self.shelf(puzzle, play),
            "packed": packed,
            "wrong": [
                {"words": four, "together": together(puzzle, four)}
                for four in play["tries"]
                if together(puzzle, four) < 4
            ],
            "mistakes": MISTAKES,
            "choices": puzzle["choices"] if all_packed else [],
            "choice": play["link"],
        }
        if self.is_over(puzzle, play):
            view["answers"] = {
                "missed": [box for box in puzzle["boxes"] if box not in packed],
                "leftovers": puzzle["leftovers"],
                "link": puzzle["link"],
            }
        return view

    # ---- scores -------------------------------------------------------------

    def right_link(self, puzzle: dict, play: dict) -> bool:
        return play["link"] is not None and puzzle["choices"][play["link"]] == puzzle["link"]

    def score(self, puzzle: dict, play: dict) -> int:
        boxes = BOX_POINTS * len(self.packed(puzzle, play)) - self.mistakes(puzzle, play)
        return max(0, boxes) + LINK_POINTS * self.right_link(puzzle, play)

    def max_score(self, puzzle: dict) -> int:
        return BOX_POINTS * len(puzzle["boxes"]) + LINK_POINTS

    def marks(self, puzzle: dict, play: dict) -> str:
        """Like "🍱🟡🍱🍱 ⭐": a mark for each try, then a star or a cross for the leftovers."""
        tries = "".join(MARKS[together(puzzle, four)] for four in play["tries"])
        if play["link"] is None:
            return tries
        return f"{tries} {'⭐' if self.right_link(puzzle, play) else '❌'}"
