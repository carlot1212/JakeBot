"""Jake's Shelf: nine objects belong on a 3x3 shelf, and written clues say where they go.

Players arrange the whole shelf on the page, then check it. They get a few checks.
A failed check says how many objects are in the right spot and which clues are broken.

To add an object, add a line to OBJECTS. Use an emoji from 2019 or earlier: newer ones
(the teapot, the potted plant) are empty boxes on Windows 10. Keep names to 12 letters
or so, and singular, since they're used like "The candle is on the top shelf."

To add a kind of clue, add a line to CLUES. New puzzles start using it by themselves.
Puzzles are saved with the names on the left, so don't rename or remove one that
today's puzzle uses.
"""

import random
from itertools import combinations, permutations

from games.daily_game import DailyGame

# ---- Settings: change these to taste -------------------------------------
POINTS = [5, 3, 2]  # for getting it on the first check, the second, and so on. This also sets how many checks they get
CLOSE = 5  # losing is still worth 1 point if a check had this many objects in the right spot
FEWEST_CLUES, MOST_CLUES = 7, 9
KINDS = 6  # a puzzle has at least this many different kinds of clue
FEWEST_EASY, MOST_EASY = 1, 3  # clues about one object by itself, which are the best place to start
QUICKEST, SLOWEST = 2, 5  # how many times you have to go through the clues to work it all out
DAYS_OFF = 2  # an object that was on the shelf stays away this many days

OBJECTS = [
    ("⏰", "alarm clock"),
    ("🍎", "apple"),
    ("🎈", "balloon"),
    ("⚾", "baseball"),
    ("🧺", "basket"),
    ("🔔", "bell"),
    ("📕", "book"),
    ("📦", "box"),
    ("🌵", "cactus"),
    ("📷", "camera"),
    ("🕯️", "candle"),
    ("🧭", "compass"),
    ("🍪", "cookie"),
    ("☕", "cup"),
    ("🥁", "drum"),
    ("🔦", "flashlight"),
    ("🎁", "gift"),
    ("🌍", "globe"),
    ("🔨", "hammer"),
    ("🍯", "honey pot"),
    ("⏳", "hourglass"),
    ("🔑", "key"),
    ("🏮", "lantern"),
    ("🧲", "magnet"),
    ("🔬", "microscope"),
    ("🔒", "padlock"),
    ("🖼️", "picture"),
    ("🧩", "puzzle piece"),
    ("📻", "radio"),
    ("🧂", "salt shaker"),
    ("🐚", "seashell"),
    ("🌻", "sunflower"),
    ("🧸", "teddy bear"),
    ("☎️", "telephone"),
    ("🔭", "telescope"),
    ("🎩", "top hat"),
    ("⛵", "toy boat"),
    ("🚗", "toy car"),
    ("🦕", "toy dinosaur"),
    ("🤖", "toy robot"),
    ("🚀", "toy rocket"),
    ("🏆", "trophy"),
    ("🎺", "trumpet"),
    ("🌂", "umbrella"),
    ("🏺", "vase"),
    ("🧶", "yarn ball"),
    ("🪀", "yo-yo"),
]


# Spots go from 0 (top left) to 8 (bottom right), like reading a page.
def shelf(spot: int) -> int:
    return spot // 3  # 0 is the top shelf


def column(spot: int) -> int:
    return spot % 3  # 0 is the left column


# kind: (how it reads, most times in one puzzle, whether it's true when the objects are in these spots)
CLUES = {
    "top": ("The {} is on the top shelf.", 1, lambda a: shelf(a) == 0),
    "middle": ("The {} is on the middle shelf.", 1, lambda a: shelf(a) == 1),
    "bottom": ("The {} is on the bottom shelf.", 1, lambda a: shelf(a) == 2),
    "left": ("The {} is in the left column.", 1, lambda a: column(a) == 0),
    "center": ("The {} is in the middle column.", 1, lambda a: column(a) == 1),
    "right": ("The {} is in the right column.", 1, lambda a: column(a) == 2),
    "corner": ("The {} is in a corner.", 1, lambda a: a in (0, 2, 6, 8)),
    "not corner": ("The {} isn't in a corner.", 1, lambda a: a not in (0, 2, 6, 8)),
    "not top": ("The {} isn't on the top shelf.", 1, lambda a: shelf(a) != 0),
    "not bottom": ("The {} isn't on the bottom shelf.", 1, lambda a: shelf(a) != 2),
    "above": ("The {} is directly above the {}.", 2, lambda a, b: a + 3 == b),
    "left of": ("The {} is directly left of the {}.", 1, lambda a, b: a + 1 == b and shelf(a) == shelf(b)),
    "neighbors": ("The {} and the {} are side by side.", 1, lambda a, b: abs(a - b) == 1 and shelf(a) == shelf(b)),
    "higher": ("The {} is on a higher shelf than the {}.", 2, lambda a, b: shelf(a) < shelf(b)),
    "lefter": ("The {} is in a column left of the {}.", 2, lambda a, b: column(a) < column(b)),
    "same shelf": ("The {} and the {} are on the same shelf.", 1, lambda a, b: shelf(a) == shelf(b)),
    "same column": ("The {} and the {} are in the same column.", 1, lambda a, b: column(a) == column(b)),
    "other shelf": ("The {} and the {} are on different shelves.", 1, lambda a, b: shelf(a) != shelf(b)),
    "opposite": ("The {} and the {} are in opposite corners.", 1, lambda a, b: {a, b} in ({0, 8}, {2, 6})),
    "between": (
        "The {} is between the {} and the {}, all on one shelf.",
        1,
        lambda a, b, c: shelf(a) == shelf(b) == shelf(c) and column(a) == 1,
    ),
}
# ---------------------------------------------------------------------------

ALL = 0b111_111_111  # a set of spots is a number with one bit for each spot
# For each kind of clue, every way to make it true: 9 bits for each object in the clue, with its spot's bit set.
FITS = {
    kind: [sum(1 << 9 * i + spot for i, spot in enumerate(spots))
           for spots in permutations(range(9), text.count("{}")) if test(*spots)]
    for kind, (text, _, test) in CLUES.items()
}
GROUPS = [group for size in (1, 2, 3) for group in combinations(range(9), size)]


def is_true(clue: list, where: list[int]) -> bool:
    """Whether a clue like ["above", 4, 0] holds. where has each object's spot."""
    kind, *who = clue
    return CLUES[kind][2](*(where[thing] for thing in who))


def spots_of(placed: list[int]) -> list[int]:
    """Turns the object in each spot into the spot of each object."""
    return [placed.index(thing) for thing in range(9)]


# ---- making a puzzle ----------------------------------------------------------


def solve(clues: list[list]) -> int:
    """Solve a puzzle like a careful person: rule out spots, one clue at a time, and never guess.

    Returns how many times it had to go through the clues, or 0 if they don't settle everything.
    It only rules out what's impossible, so if one spot is left for each object, that's the only answer.
    """
    can = [ALL] * 9  # the spots each object can still be in
    rounds = 0
    while True:
        before = can[:]
        rounds += 1
        for kind, *who in clues:
            now = sum(can[thing] << 9 * i for i, thing in enumerate(who))
            left = 0
            for fit in FITS[kind]:
                if now & fit == fit:
                    left |= fit
            for i, thing in enumerate(who):
                can[thing] = left >> 9 * i & ALL
        # If two objects only have the same two spots left, nothing else can go there. Same for one and three.
        for group in GROUPS:
            spots = 0
            for thing in group:
                spots |= can[thing]
            if spots.bit_count() == len(group):
                for thing in range(9):
                    if thing not in group:
                        can[thing] &= ~spots
        # If a spot has only one object left that can go there, that's where it goes.
        for spot in range(9):
            fits = [thing for thing in range(9) if can[thing] >> spot & 1]
            if len(fits) == 1:
                can[fits[0]] = 1 << spot
        if all(spots.bit_count() == 1 for spots in can):
            return rounds
        if can == before:
            return 0


def easy(clues: list[list]) -> int:
    """How many of the clues are about one object by itself."""
    return sum(len(clue) == 2 for clue in clues)


def is_good(clues: list[list]) -> bool:
    return (
        FEWEST_CLUES <= len(clues) <= MOST_CLUES
        and len({clue[0] for clue in clues}) >= KINDS
        and FEWEST_EASY <= easy(clues) <= MOST_EASY
        and QUICKEST <= solve(clues) <= SLOWEST
    )


def pick_clues(rng: random.Random, where: list[int]) -> list[list]:
    """Clues that settle where everything goes, with none to spare. Empty if it didn't work out."""
    choices = []
    for kind, (text, most, _) in CLUES.items():
        true = [[kind, *who] for who in permutations(range(9), text.count("{}")) if is_true([kind, *who], where)]
        choices += rng.sample(true, min(most, len(true)))
    rng.shuffle(choices)

    clues = []
    for clue in choices:
        if easy([clue]) and easy(clues) == MOST_EASY:
            continue
        clues.append(clue)
        if len(clues) >= FEWEST_CLUES and solve(clues):
            break
    else:
        return []
    for clue in clues[:]:
        fewer = [c for c in clues if c != clue]
        if solve(fewer):
            clues = fewer
    return clues


class Game(DailyGame):
    id = "shelf"
    name = "Jake's Shelf"
    blurb = "Read the clues, tidy the shelf"
    icon = "🧸"

    def new_puzzle(self, rng: random.Random, past: list[dict]) -> dict:
        recent = {name for puzzle in past[-DAYS_OFF:] for _, name in puzzle["objects"]}
        fresh = [thing for thing in OBJECTS if thing[1] not in recent]
        objects = rng.sample(fresh if len(fresh) >= 9 else OBJECTS, 9)
        for attempt in range(1000):
            answer = rng.sample(range(9), 9)  # the object in each spot
            clues = pick_clues(rng, spots_of(answer))
            if is_good(clues) or (clues and attempt >= 100):  # after that many, take any that can be solved
                return {"objects": [list(thing) for thing in objects], "answer": answer, "clues": clues}
        raise RuntimeError("Couldn't make a puzzle. Are there enough kinds of clue in CLUES?")

    def new_play(self, puzzle: dict) -> dict:
        return {"checks": []}  # the object in each spot, for every check

    def move(self, puzzle: dict, play: dict, move: dict) -> str | None:
        placed = move.get("placed")
        if type(placed) is not list or len(placed) != 9 or any(type(thing) is not int for thing in placed):
            return "Fill all nine spots first."
        if sorted(placed) != list(range(9)):
            return "Each object goes on the shelf once."
        if placed in play["checks"]:
            return "You already checked that one. Move something first."
        play["checks"].append(placed)
        return None

    def right(self, puzzle: dict, placed: list[int]) -> int:
        return sum(mine == real for mine, real in zip(placed, puzzle["answer"]))

    def won(self, puzzle: dict, play: dict) -> bool:
        return puzzle["answer"] in play["checks"]

    def is_over(self, puzzle: dict, play: dict) -> bool:
        return self.won(puzzle, play) or len(play["checks"]) >= len(POINTS)

    def view(self, puzzle: dict, play: dict) -> dict:
        names = [name for _, name in puzzle["objects"]]
        tries = []
        for placed in play["checks"]:
            where = spots_of(placed)
            tries.append({
                "placed": placed,
                "right": self.right(puzzle, placed),
                "broken": [i for i, clue in enumerate(puzzle["clues"]) if not is_true(clue, where)],
            })
        return {
            "objects": [{"icon": icon, "name": name} for icon, name in puzzle["objects"]],
            "clues": [
                {"text": CLUES[kind][0].format(*(names[thing] for thing in who)), "who": who}
                for kind, *who in puzzle["clues"]
            ],
            "tries": tries,
            "checks": len(POINTS),
            "answer": puzzle["answer"] if self.is_over(puzzle, play) else None,
        }

    def score(self, puzzle: dict, play: dict) -> int:
        if self.won(puzzle, play):
            return POINTS[len(play["checks"]) - 1]
        if self.is_over(puzzle, play) and max(self.right(puzzle, placed) for placed in play["checks"]) >= CLOSE:
            return 1
        return 0

    def max_score(self, puzzle: dict) -> int:
        return POINTS[0]

    def marks(self, puzzle: dict, play: dict) -> str:
        """Like 🧸 4/9 ➡️ 6/9 ➡️ ✅: how many were in the right spot at each check."""
        counts = [self.right(puzzle, placed) for placed in play["checks"]]
        marks = " ➡️ ".join("✅" if count == 9 else f"{count}/9" for count in counts)
        return f"🧸 {marks}" + ("" if self.won(puzzle, play) else " ❌")
