"""Jake's Slice: visitors have been at today's bakes. How much of each one is left?

There are five bakes a day, with one guess each, and they get trickier. The bot makes up the
shapes, so nothing has to be written by hand and no two days are the same.

A bake is a "whole" shape with "cuts" taken out of it, on a square that goes from -110 to 110
both ways. shapes.py has the shapes, and works out how much is left.

To add a bake:
  1. Write a function like pie() below. It returns the whole shape, its hole (or None), and a
     function that gives the cuts for any size from 0 (nothing missing) to 1 (nothing left).
     bake() finds the size that leaves just the right amount.
  2. Add it to BAKES, easier ones first.
  3. Draw its toppings in page.js, in ART.
To add a visitor, just add a line to VISITORS.
"""

import random
from math import cos, pi, sin

from games.daily.slice.shapes import circle, corners, percent_left, spot
from games.daily_game import DailyGame

# ---- Settings: change these to taste -------------------------------------
PIECES = [2, 2, 3, 4, 5]  # how many pieces are missing from each bake of the day
LEAST, MOST = 18, 88  # how much can be left, in percent. The answer is always a whole number
POINTS = 20  # for a perfect guess
FREE = 1  # this far off still counts as perfect
WORTHLESS = 25  # this far off gets nothing

# How far off the guess can be, the emoji for it, and what to say
VERDICTS = [
    (FREE, "🎯", "Spot on!"),
    (5, "😋", "So close!"),
    (10, "🙂", "Not bad!"),
    (18, "😕", "A bit off."),
    (100, "🙈", "Way off!"),
]

VISITORS = [
    ("🦝", "A raccoon got to this one."),
    ("🦆", "The ducks were here first."),
    ("🐿️", "A squirrel made a few trips."),
    ("🐭", "The mice had a party."),
    ("🐕", "Someone left the dog alone with it."),
    ("🐈", "The cat says it was like this already."),
    ("🐻", "A bear dropped by. Nobody argued."),
    ("🦊", "A fox asked for a free sample."),
    ("🐰", "The rabbits said they'd only have one bite."),
    ("🐸", "A frog hopped in for a snack."),
    ("🐷", "A pig wanted to check the recipe."),
    ("🦉", "An owl was up all night with this."),
    ("🧑‍🍳", "Jake was only testing it."),
    ("👵", "Grandma took some for later."),
]
# ---------------------------------------------------------------------------


# ---- the bakes ---------------------------------------------------------------
# Each one returns (whole, hole or None, cuts), where cuts(size) lists what's missing.


def uneven(rng: random.Random, count: int) -> list[float]:
    """Split 1 into this many parts of different sizes."""
    parts = [rng.uniform(1, 2.5) for _ in range(count)]
    return [part / sum(parts) for part in parts]


def pieces_along(rng: random.Random, count: int):
    """Missing pieces along a line from 0 to 1. Gives a function from their total size to (start, length) pairs."""
    gone, kept = uneven(rng, count), uneven(rng, count + 1)

    def places(size: float) -> list[tuple[float, float]]:
        found, at = [], 0
        for missing, left in zip(gone, kept):
            at += left * (1 - size)
            found.append((at, missing * size))
            at += missing * size
        return found

    return places


def spread_out(rng: random.Random, count: int) -> list[float]:
    """Directions in degrees, all around but not evenly."""
    turn = rng.uniform(0, 360)
    return [turn + 360 * (i + rng.uniform(-0.28, 0.28)) / count for i in range(count)]


def wedges(rng: random.Random, count: int, x: float, y: float):
    """Slices with their tips at (x, y). They reach far past the edge of the bake, which is fine."""
    places, turn = pieces_along(rng, count), rng.uniform(0, 360)

    def cuts(size: float) -> list[dict]:
        return [
            corners([(x, y)] + [spot(x, y, turn + 360 * (start + length * i / 8), 300) for i in range(9)])
            for start, length in places(size)
        ]

    return cuts


def pie(rng: random.Random, count: int):
    return circle(0, 0, 90), None, wedges(rng, count, 0, 0)


def sheet_cake(rng: random.Random, count: int):
    whole = corners([(-94, -64), (94, -64), (94, 64), (-94, 64)])
    # Pieces are cut from the corners and sides.
    spots = [(-94, -64), (94, -64), (94, 64), (-94, 64), (rng.uniform(-40, 40), -64), (rng.uniform(-40, 40), 64)]
    pieces = [
        (x, y, wide, rng.uniform(0.6, 1.1), [rng.uniform(0.8, 1.2) for _ in range(8)])
        for (x, y), wide in zip(rng.sample(spots, count), [rng.uniform(0.7, 1.3) for _ in range(count)])
    ]

    def cuts(size: float) -> list[dict]:
        found = []
        for x, y, wide, high, wonky in pieces:
            box = [(-wide, -high), (wide, -high), (wide, high), (-wide, high)]
            found.append(corners([
                (x + a * wonky[2 * i] * size * 400, y + b * wonky[2 * i + 1] * size * 400) for i, (a, b) in enumerate(box)
            ]))
        return found

    return whole, None, cuts


def donut(rng: random.Random, count: int):
    # The slices don't meet in the middle, so there's more to it than the angles.
    x, y = spot(0, 0, rng.uniform(0, 360), rng.uniform(8, 20))
    return circle(0, 0, 90), circle(0, 0, rng.randint(28, 36)), wedges(rng, count, x, y)


def pizza(rng: random.Random, count: int):
    # Each mouthful is two or three bites that overlap.
    bites = [
        (*spot(0, 0, angle + 13 * i, rng.uniform(86, 96)), rng.uniform(0.7, 1.2))
        for angle in spread_out(rng, count)
        for i in range(rng.randint(2, 3))
    ]
    return circle(0, 0, 90), None, lambda size: [circle(x, y, share * size * 300) for x, y, share in bites]


def brownies(rng: random.Random, count: int):
    grid = [(x, y) for x in (-56, 0, 56) for y in (-56, 0, 56)]
    pieces = []
    for x, y in rng.sample(grid, count):
        sides, turn = rng.randint(4, 6), rng.uniform(0, 360)
        points = [(turn + 360 * (i + rng.uniform(-0.2, 0.2)) / sides, rng.uniform(0.7, 1.3)) for i in range(sides)]
        pieces.append((x + rng.uniform(-14, 14), y + rng.uniform(-14, 14), points))

    def cuts(size: float) -> list[dict]:
        return [corners([spot(x, y, angle, far * size * 900) for angle, far in points]) for x, y, points in pieces]

    return corners([(-84, -84), (84, -84), (84, 84), (-84, 84)]), None, cuts


def loaf(rng: random.Random, count: int):
    whole = corners([(98 * cos(2 * pi * i / 72), 60 * sin(2 * pi * i / 72)) for i in range(72)])
    places, slant = pieces_along(rng, count), rng.uniform(-35, 35)  # the knife isn't quite straight

    def cuts(size: float) -> list[dict]:
        found = []
        for start, length in places(size):
            left, right = -125 + 250 * start, -125 + 250 * (start + length)
            found.append(corners([(left - slant, -70), (right - slant, -70), (right + slant, 70), (left + slant, 70)]))
        return found

    return whole, None, cuts


def heart(rng: random.Random, count: int):
    points = []
    for i in range(60):
        t = 2 * pi * i / 60
        points.append((5.6 * 16 * sin(t) ** 3, -5.6 * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)) - 8))
    # Chunks are snapped off the outside, along jagged lines that move in as the size goes up.
    snaps = [
        (angle, 1 if i == 0 else rng.uniform(0.75, 1), [rng.uniform(-6, 6) for _ in range(17)])
        for i, angle in enumerate(spread_out(rng, min(count, 4)))
    ]

    def cuts(size: float) -> list[dict]:
        found = []
        for angle, share, jagged in snaps:
            line = 110 - 230 * size * share
            edge = [spot(*spot(0, 0, angle, line + jag), angle + 90, 20 * (i - 8)) for i, jag in enumerate(jagged)]
            far = [spot(*spot(0, 0, angle, 300), angle + 90, side) for side in (165, -165)]
            found.append(corners(edge + far))
        return found

    return corners(points), None, cuts


def star(rng: random.Random, count: int):
    turn = rng.uniform(0, 72)
    whole = corners([spot(0, 0, turn + 36 * i, 98 if i % 2 == 0 else 56) for i in range(10)])
    bites = [
        (*spot(0, 0, angle, rng.uniform(45, 95)), rng.uniform(0.7, 1.3)) for angle in spread_out(rng, count)
    ]
    return whole, None, lambda size: [circle(x, y, share * size * 300) for x, y, share in bites]


# The ID page.js knows it by -> (what to call it, how to make it). Easier ones first.
BAKES = {
    "pie": ("Berry pie", pie),
    "sheet": ("Sprinkle sheet cake", sheet_cake),
    "donut": ("Giant donut", donut),
    "pizza": ("Pepperoni pizza", pizza),
    "loaf": ("Poppy seed loaf", loaf),
    "brownies": ("Tray of brownies", brownies),
    "heart": ("Heart cookie", heart),
    "star": ("Star cookie", star),
}


def bake(rng: random.Random, kind: str, count: int, percent: int) -> dict:
    """Make a bake with this many pieces missing and exactly this much left."""
    whole, hole, cuts = BAKES[kind][1](rng, count)
    low, high = 0.0, 1.0
    for _ in range(20):  # close in on the right size, halving what's left to search each time
        size = (low + high) / 2
        if percent_left(whole, hole, cuts(size)) > percent:
            low = size
        else:
            high = size
    return {
        "kind": kind,
        "visitor": list(rng.choice(VISITORS)),
        "whole": whole,
        "hole": hole,
        "cuts": cuts(size),
        "look": rng.randrange(1_000_000),  # decides where page.js puts the toppings
        "percent": percent,
    }


def longest_ago(rng: random.Random, choices: list, key: str, past: list[dict]) -> list:
    """The choices in random order, but with the ones used longest ago (or never) first."""
    last = {old[key]: day for day, puzzle in enumerate(past) for old in puzzle["bakes"]}
    return sorted(rng.sample(choices, len(choices)), key=lambda choice: last.get(choice, -1))


# ---- the game ----------------------------------------------------------------


def points_for(guess: int, percent: int) -> int:
    off = abs(guess - percent)
    share = (WORTHLESS - off) / (WORTHLESS - FREE)
    return round(POINTS * min(1, max(0, share)))


def verdict(guess: int, percent: int) -> tuple[str, str]:
    """An emoji and a few words for how close a guess was."""
    return next((emoji, words) for most, emoji, words in VERDICTS if abs(guess - percent) <= most)


class Game(DailyGame):
    id = "slice"
    name = "Jake's Slice"
    blurb = "How much of the cake is left?"
    icon = "🍰"

    def new_puzzle(self, rng: random.Random, past: list[dict]) -> dict:
        kinds = longest_ago(rng, list(BAKES), "kind", past)[: len(PIECES)]
        kinds.sort(key=list(BAKES).index)  # easier ones first
        percents = longest_ago(rng, list(range(LEAST, MOST + 1)), "percent", past)
        return {"bakes": [bake(rng, *each) for each in zip(kinds, PIECES, percents)]}

    def new_play(self, puzzle: dict) -> dict:
        return {"guesses": []}

    def move(self, puzzle: dict, play: dict, move: dict) -> str | None:
        number, percent = move.get("round"), move.get("percent")
        if type(number) is not int or number != len(play["guesses"]) + 1:
            return "You can only guess the bake you're on. Reopen the game to see it."
        if type(percent) is not int or not 1 <= percent <= 99:
            return "Pick a number from 1 to 99."
        play["guesses"].append(percent)
        return None

    def is_over(self, puzzle: dict, play: dict) -> bool:
        return len(play["guesses"]) >= len(puzzle["bakes"])

    def view(self, puzzle: dict, play: dict) -> dict:
        """The bakes up to the one they're on, with the answers to those they've guessed.

        The page needs a bake's shapes to draw it, so a determined player could work the answer
        out from those. That's fine for this game, but the percentage itself is only sent once
        they've guessed.
        """
        bakes = []
        for i, bake in enumerate(puzzle["bakes"][: len(play["guesses"]) + 1]):
            shown = {key: bake[key] for key in ("kind", "visitor", "whole", "hole", "cuts", "look")}
            shown["name"] = BAKES[bake["kind"]][0]
            if i < len(play["guesses"]):
                guess, percent = play["guesses"][i], bake["percent"]
                emoji, words = verdict(guess, percent)
                shown |= {"guess": guess, "percent": percent, "points": points_for(guess, percent)}
                shown |= {"emoji": emoji, "words": words}
            bakes.append(shown)
        return {"bakes": bakes, "total": len(puzzle["bakes"]), "most": POINTS}

    def score(self, puzzle: dict, play: dict) -> int:
        return sum(points_for(guess, bake["percent"]) for guess, bake in zip(play["guesses"], puzzle["bakes"]))

    def max_score(self, puzzle: dict) -> int:
        return POINTS * len(puzzle["bakes"])

    def marks(self, puzzle: dict, play: dict) -> str:
        return " ".join(verdict(guess, bake["percent"])[0] for guess, bake in zip(play["guesses"], puzzle["bakes"]))
