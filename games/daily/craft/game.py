"""Rules for Jake's Craft: guess the secret Minecraft item from its crafting recipe.

You name an item and Jake lays out its recipe on the crafting table. Each square then
shows how close it is to the secret item's recipe. After a few misses you get hints.

The items and their recipes are in recipes.txt. The top of that file says how to add more.
"""

import re
from pathlib import Path

from games.daily_game import DailyGame

# ---- Settings: change these to taste -------------------------------------
MAX_GUESSES = 6  # guessing right the first time is worth this many points, and each wrong guess costs one
GROUP_AFTER = 2  # wrong guesses before you're told the secret item's group, like "Armor"
LETTER_AFTER = 4  # wrong guesses before you're told its first letter

# There are lots of these, in every material. When picking the secret item, everything with
# the same one of these words in its name counts as one item, or it would nearly always be a tool.
LOOKALIKES = """Pickaxe Axe Shovel Hoe Sword Spear Helmet Chestplate Leggings Boots Minecart Rail Torch Lantern
Stairs Slab Wall Button Plate Door Trapdoor Bars Chain Block Bricks""".split()

# The line for the channel has one of these for each guess.
SOLVED, WARM, MILD, COLD = "💎", "🟩", "🟨", "⬛"
# ---------------------------------------------------------------------------

# How a square of a guess compares with the same square of the secret recipe
RIGHT = "right"  # the same ingredient
NEAR = "near"  # an ingredient the secret recipe has in other squares, but not here
WRONG = "wrong"  # an ingredient the secret recipe doesn't have
EMPTY = "empty"  # both are empty
FILLED = "filled"  # empty here, but not in the secret recipe


def lay_out(recipe: str) -> list[str]:
    """The nine squares of the crafting table, from the top left. "" is an empty square."""
    if "+" in recipe or recipe[0].isdigit():  # any order, so fill the squares one by one
        squares = []
        for part in recipe.split("+"):
            amount, name = re.fullmatch(r"(\d*) *(.+)", part.strip()).groups()
            squares += [name] * int(amount or 1)
        return squares + [""] * (9 - len(squares))
    rows = [["" if name.strip() == "-" else name.strip() for name in row.split(",")] for row in recipe.split("/")]
    if any(len(row) != len(rows[0]) or len(row) > 3 for row in rows):
        return []  # not a rectangle that fits
    # Where a small recipe goes doesn't matter in Minecraft, but it does here. A single column
    # goes in the middle, a single row too, and anything else starts at the top left.
    down, right = int(len(rows) == 1), int(len(rows[0]) == 1)
    squares = [""] * 9
    for y, row in enumerate(rows):
        for x, name in enumerate(row):
            squares[(y + down) * 3 + x + right] = name
    return squares


def load_items(file: Path) -> dict[str, dict]:
    """Everything in recipes.txt, by name."""
    items = {}
    group = ""
    for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("=="):
            group = line.strip("= ")
            continue
        try:
            left, recipe = line.split(" = ")
            name, also, makes = re.fullmatch(r"(.+?)(?: \((.+)\))?(?: x(\d+))?", left).groups()
            squares = lay_out(recipe)
        except (ValueError, AttributeError, IndexError):
            squares = []
        if len(squares) != 9 or name in items or not group:
            raise ValueError(f"Something's wrong with line {number} of {file.name}: {line}")
        items[name] = {
            "item": name,
            "also": also or "",
            "group": group,
            "makes": int(makes or 1),
            "any": "+" in recipe,  # the ingredients can go in any order
            "squares": squares,
        }
    return items


ITEMS = load_items(Path(__file__).with_name("recipes.txt"))
GROUPS = list(dict.fromkeys(item["group"] for item in ITEMS.values()))
INGREDIENTS = sorted({name for item in ITEMS.values() for name in item["squares"]})  # the first one is ""


def kind(name: str) -> str:
    return next((word for word in LOOKALIKES if word in name.split()), name)


def compare(guess: dict, secret: dict) -> list[str]:
    """How each square of a guess did."""
    marks = []
    for mine, theirs in zip(guess["squares"], secret["squares"]):
        if mine == theirs:
            marks.append(RIGHT if mine else EMPTY)
        elif not mine:
            marks.append(FILLED)
        else:
            marks.append(NEAR if mine in secret["squares"] else WRONG)
    return marks


class Game(DailyGame):
    id = "craft"
    name = "Jake's Craft"
    blurb = "Guess the Minecraft item"
    icon = "⛏️"

    def new_puzzle(self, rng, past):
        # Go for a kind of item that hasn't been used for the longest time, then the same for the item.
        kinds, items = {}, {}
        for i, puzzle in enumerate(past):
            kinds[kind(puzzle["item"])] = items[puzzle["item"]] = i
        names = rng.sample(sorted(ITEMS), len(ITEMS))
        # Shuffled kinds too, so a kind with lots of items isn't more likely to come up.
        turn = {name: rng.random() for name in sorted(set(map(kind, names)))}
        return ITEMS[min(names, key=lambda name: (kinds.get(kind(name), -1), turn[kind(name)], items.get(name, -1)))]

    def new_play(self, puzzle):
        return {"guesses": []}

    def move(self, puzzle, play, move):
        name = move.get("item")
        if type(name) is not str or name not in ITEMS:
            return "Pick an item from the list."
        if any(guess["item"] == name for guess in play["guesses"]):
            return f"You already guessed {name}."
        # The whole recipe, so changing recipes.txt doesn't change a game that's under way.
        play["guesses"].append(ITEMS[name])
        return None

    def is_won(self, puzzle, play):
        return any(guess["item"] == puzzle["item"] for guess in play["guesses"])

    def is_over(self, puzzle, play):
        return self.is_won(puzzle, play) or len(play["guesses"]) >= MAX_GUESSES

    def view(self, puzzle, play):
        over, tries = self.is_over(puzzle, play), len(play["guesses"])
        view = {
            "guesses": [self.describe(puzzle, guess) for guess in play["guesses"]],
            "max": MAX_GUESSES,
            "won": self.is_won(puzzle, play),
            "group": puzzle["group"] if over or tries >= GROUP_AFTER else "",
            "letter": puzzle["item"][0] if over or tries >= LETTER_AFTER else "",
            "groupIn": max(0, GROUP_AFTER - tries),  # wrong guesses to go before each hint
            "letterIn": max(0, LETTER_AFTER - tries),
            "answer": puzzle if over else None,
        }
        if not over:
            # Everything you can guess. Numbers instead of names keep it small.
            spot = {name: i for i, name in enumerate(INGREDIENTS)}
            view["groups"] = GROUPS
            view["ingredients"] = INGREDIENTS
            view["items"] = [
                [item["item"], item["also"], GROUPS.index(item["group"]), item["makes"], [spot[name] for name in item["squares"]]]
                for item in ITEMS.values()
            ]
        return view

    def describe(self, puzzle, guess):
        """A guess for the page, with how close it was."""
        return {
            "item": guess["item"],
            "squares": guess["squares"],
            "any": guess["any"],
            "makes": guess["makes"],
            "marks": compare(guess, puzzle),
            "secretMakes": (puzzle["makes"] > guess["makes"]) - (puzzle["makes"] < guess["makes"]),  # 1 more, 0 same, -1 fewer
            "right": guess["item"] == puzzle["item"],
        }

    def score(self, puzzle, play):
        return MAX_GUESSES + 1 - len(play["guesses"]) if self.is_won(puzzle, play) else 0

    def max_score(self, puzzle):
        return MAX_GUESSES

    def marks(self, puzzle, play):
        line = ""
        for guess in play["guesses"]:
            marks = compare(guess, puzzle)
            if guess["item"] == puzzle["item"]:
                line += SOLVED
            else:
                line += WARM if RIGHT in marks else MILD if NEAR in marks else COLD
        return line
