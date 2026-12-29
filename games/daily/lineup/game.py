"""Rules and scores for Jake's Line-Up: put eight things in the right order for a group photo.

The cards start shuffled. A photo checks the line: cards in exactly the right
place stay there for good, and the player can move the others around for the next
photo. The earlier a card is right, the more points it's worth.

To add a line-up, see the top of lineups.py in this folder. The page is page.js
and page.css, and everything the daily games share is in games/daily_game.py.
"""

import random

from games.daily_game import DailyGame

from .lineups import LINEUPS

# ---- Settings: change these to taste -------------------------------------
PHOTOS = 3  # tries at the line. A card that's right on the first one is worth this many points, then one less each time
CARDS = 8  # things in a line
HEAD_START = 2  # at most this many cards are already in the right place at the start
# ---------------------------------------------------------------------------


class Game(DailyGame):
    id = "lineup"
    name = "Jake's Line-Up"
    blurb = "Put eight things in the right order"
    icon = "📸"

    # A card is a number from 0 to 7: its place in the shuffled line everyone starts with.
    # puzzle: {"title", "first", "last", "cards": [{"picture", "name"}], "values": [text for each card], "answer": [cards]}
    # play: {"photos": [[cards, in the player's order], ...]}

    def new_puzzle(self, rng: random.Random, past: list[dict]) -> dict:
        # Go for one that hasn't been used for the longest time.
        last_used = {puzzle.get("title"): i for i, puzzle in enumerate(past)}
        choices = rng.sample(LINEUPS, len(LINEUPS))
        title, first, last, show, things = min(choices, key=lambda lineup: last_used.get(lineup[0], -1))

        right = sorted(rng.sample(things, CARDS), key=lambda thing: thing[2])
        line = rng.sample(right, CARDS)
        while sum(a is b for a, b in zip(line, right)) > HEAD_START:
            line = rng.sample(right, CARDS)
        return {
            "title": title,
            "first": first,
            "last": last,
            "cards": [{"picture": thing[0], "name": thing[1]} for thing in line],
            "values": [value_text(thing, show) for thing in line],
            "answer": [line.index(thing) for thing in right],
        }

    def new_play(self, puzzle: dict) -> dict:
        return {"photos": []}

    def in_place(self, puzzle: dict, photo: list[int]) -> list[int]:
        """The cards that are in the right place in a photo."""
        return [card for card, right in zip(photo, puzzle["answer"]) if card == right]

    def move(self, puzzle: dict, play: dict, move: dict) -> str | None:
        """Take a photo. The move is {"order": [all the cards, first to last]}."""
        order = move.get("order")
        if type(order) is not list or len(order) != CARDS or any(type(card) is not int for card in order):
            return "That line-up didn't come through. Try again."
        if sorted(order) != list(range(CARDS)):
            return "Every card has to be in the line once."
        if play["photos"]:
            before = play["photos"][-1]
            locked = self.in_place(puzzle, before)
            if any(order.index(card) != before.index(card) for card in locked):
                return "Cards with a check mark have to stay where they are."
            if order == before:
                return "That's the same line as in your last photo. Move a card first."
        play["photos"].append(order)
        return None

    def is_over(self, puzzle: dict, play: dict) -> bool:
        return len(play["photos"]) >= PHOTOS or puzzle["answer"] in play["photos"]

    def view(self, puzzle: dict, play: dict) -> dict:
        view = {
            "title": puzzle["title"],
            "first": puzzle["first"],
            "last": puzzle["last"],
            "cards": puzzle["cards"],
            "max": PHOTOS,
            "photos": [{"order": photo, "right": self.in_place(puzzle, photo)} for photo in play["photos"]],
            "answer": None,
        }
        if self.is_over(puzzle, play):
            view["answer"] = [{"card": card, "value": puzzle["values"][card]} for card in puzzle["answer"]]
        return view

    def first_right(self, puzzle: dict, play: dict) -> list[int | None]:
        """For each place in the line, the photo that got it right (0 is the first), or None."""
        return [
            next((i for i, photo in enumerate(play["photos"]) if photo[place] == card), None)
            for place, card in enumerate(puzzle["answer"])
        ]

    def score(self, puzzle: dict, play: dict) -> int:
        return sum(PHOTOS - photo for photo in self.first_right(puzzle, play) if photo is not None)

    def max_score(self, puzzle: dict) -> int:
        return PHOTOS * CARDS

    def marks(self, puzzle: dict, play: dict) -> str:
        # The number of the photo that got each card right, like 1️⃣1️⃣3️⃣❌
        return "".join("❌" if photo is None else f"{photo + 1}\ufe0f\u20e3" for photo in self.first_right(puzzle, play))


def value_text(thing: tuple, show) -> str:
    """What to show at the end, like "8,849 m"."""
    if len(thing) > 3:
        return thing[3]
    return show(thing[2]) if callable(show) else show.format(thing[2])
