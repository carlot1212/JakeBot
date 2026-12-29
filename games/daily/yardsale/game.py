"""Jake's Yard Sale: work out five missing prices from the deals Jake remembers.

Every day there are five things on the tables and five or six deals, like
"lamp + chair = $12". Only one set of prices fits all the deals, and you can work
it out one price at a time. Nobody has to know what anything really costs.

To add something to sell, add a line to THINGS. To add a kind of deal, add a line to DEALS.
"""

import random
from collections import Counter
from itertools import combinations, permutations

from games.daily_game import DailyGame

# ---- Settings: change these to taste -------------------------------------
PER_DAY = 5  # things for sale each day (page.css has five table colors)
TRIES = 3
HIGHEST = 30  # prices go from $1 to this
BIGGEST_TOTAL = 40  # the most a deal can come to, so the sums stay easy
TRICKY_STEPS = [1, 2]  # how many of the prices take two deals at once to work out. One of these is picked each day
FIRST_TRY, LATER_TRY = 2, 1  # points for each right price

# (picture, name, name for two of them, what the sign says). Use each picture and name only once.
THINGS = [
    ("🪑", "chair", "chairs", "Three good legs and one bad attitude."),
    ("💡", "lamp", "lamps", "On, off, and a mystery third setting."),
    ("🎸", "guitar", "guitars", "Only knows one song."),
    ("📕", "book", "books", "The last page is missing. So is the first."),
    ("📻", "radio", "radios", "Gets one station, and it's all weather."),
    ("📞", "phone", "phones", "Keeps ringing. Nobody's ever there."),
    ("⏰", "clock", "clocks", "Right twice a day, and smug about it."),
    ("🧸", "teddy bear", "teddy bears", "Has seen things. Won't say what."),
    ("🪁", "kite", "kites", "Afraid of heights."),
    ("🪕", "banjo", "banjos", "Earplugs for the neighbors not included."),
    ("🎺", "trumpet", "trumpets", "Loud. That's the whole review."),
    ("🥁", "drum", "drums", "The neighbors begged us to sell it."),
    ("🎻", "violin", "violins", "Sounds like a cat with opinions."),
    ("🎹", "keyboard", "keyboards", "Plays everything except the F."),
    ("🌂", "umbrella", "umbrellas", "Works great indoors."),
    ("🧦", "sock", "socks", "Single. Looking for a match."),
    ("👢", "boot", "boots", "Left foot only. The right one moved out."),
    ("🎩", "top hat", "top hats", "A rabbit used to live here."),
    ("👑", "crown", "crowns", "Plastic, but it thinks it's in charge."),
    ("🎒", "backpack", "backpacks", "Comes with one very old banana."),
    ("🧳", "suitcase", "suitcases", "Locked. Something inside rattles."),
    ("🚲", "bike", "bikes", "One pedal. Great for going in circles."),
    ("🛹", "skateboard", "skateboards", "Was cool for one whole summer."),
    ("🛴", "scooter", "scooters", "Squeaks in two languages."),
    ("🛷", "sled", "sleds", "Never used. It's very flat here."),
    ("🎳", "bowling ball", "bowling balls", "Rolled away twice. Came back once."),
    ("⚽", "soccer ball", "soccer balls", "Mostly round."),
    ("🏓", "paddle", "paddles", "Good swing. No table."),
    ("🎣", "fishing rod", "fishing rods", "Biggest catch so far: a hat."),
    ("🧩", "jigsaw", "jigsaws", "999 of the 1,000 pieces."),
    ("🎲", "dice set", "dice sets", "Always rolls under the couch."),
    ("🖼️", "painting", "paintings", "The eyes follow you, but politely."),
    ("🏺", "vase", "vases", "Very ancient. Made last Tuesday."),
    ("🍳", "frying pan", "frying pans", "Everything sticks to it, even advice."),
    ("☕", "mug", "mugs", "Handle sold separately."),
    ("🥄", "spoon", "spoons", "Bent, but not by magic."),
    ("🧂", "salt shaker", "salt shakers", "The pepper left years ago."),
    ("🔦", "flashlight", "flashlights", "Lights up almost to your elbow."),
    ("🔨", "hammer", "hammers", "Has hit more thumbs than nails."),
    ("🧰", "toolbox", "toolboxes", "One wrench and a lot of crumbs."),
    ("🧲", "magnet", "magnets", "Some people find it attractive."),
    ("🔔", "bell", "bells", "Goes dong. Should go ding."),
    ("🧭", "compass", "compasses", "Points north-ish."),
    ("🔭", "telescope", "telescopes", "Somebody drew a moon on the lens."),
    ("🔬", "microscope", "microscopes", "Makes small problems look big."),
    ("🌵", "cactus", "cactuses", "Easy to look after. Hard to hug."),
    ("🧶", "yarn ball", "yarn balls", "The cat says it isn't for sale."),
    ("🧹", "broom", "brooms", "Doesn't fly. We checked."),
    ("🧺", "basket", "baskets", "Full of holes, like most baskets."),
    ("🗑️", "trash can", "trash cans", "Somebody's treasure, supposedly."),
    ("🛏️", "bed", "beds", "Creaks if you think too loud."),
    ("🛋️", "couch", "couches", "Three lost remotes inside."),
    ("🚪", "door", "doors", "Comes with one knock-knock joke."),
    ("🗿", "stone head", "stone heads", "Will judge your lawn."),
    ("⛺", "tent", "tents", "Sleeps four, if three stay home."),
    ("🕯️", "candle", "candles", "Smells like a Tuesday."),
    ("📷", "camera", "cameras", "Everybody in its photos is blinking."),
    ("📺", "TV", "TVs", "Every show is a snowstorm."),
    ("🖨️", "printer", "printers", "Says it's jammed. It's lying."),
    ("🌡️", "thermometer", "thermometers", "Says it's Thursday."),
    ("🤖", "toy robot", "toy robots", "Only beeps when nobody's looking."),
    ("🦆", "wooden duck", "wooden ducks", "Has fooled one duck so far."),
    ("🦩", "lawn flamingo", "lawn flamingos", "Saving its other leg for later."),
    ("🐚", "seashell", "seashells", "You can hear the ocean. It's on hold."),
    ("🏆", "trophy", "trophies", "For second place in a contest of two."),
    ("🚂", "train set", "train sets", "Always runs late. Very realistic."),
    ("⚓", "anchor", "anchors", "For boats, or very windy picnics."),
]

# (how many of each thing, the words). Things with a minus sign get taken away, so
# (1, -2) is the first thing minus two of the second. Deals without a {total} come to $0.
DEALS = [
    ((1, 1), "{0} + {1} = ${total}"),
    ((2, 1), "2 {0}s + {1} = ${total}"),
    ((1, 1, 1), "{0} + {1} + {2} = ${total}"),
    ((1, -1), "The {0} costs ${total} more than the {1}."),
    ((1, -1), "The {0} and the {1} cost the same."),
    ((1, -2), "The {0} costs twice as much as the {1}."),
    ((1, -1, -1), "The {0} costs as much as the {1} and the {2} together."),
]
# ---------------------------------------------------------------------------


def true_deals(prices: list[int]) -> list[dict]:
    """Every deal that's true with these prices."""
    deals = []
    for kind, (counts, words) in enumerate(DEALS):
        for things in permutations(range(PER_DAY), len(counts)):
            total = sum(count * prices[thing] for count, thing in zip(counts, things))
            if 1 <= total <= BIGGEST_TOTAL if "{total}" in words else total == 0:
                # The words keep a number in {} for each thing, and the page puts in its picture and name.
                text = words.format(*(f"{{{thing}}}" for thing in things), total=total)
                row = [0] * PER_DAY  # how many of each thing, for solve()
                for count, thing in zip(counts, things):
                    row[thing] = count
                deals.append({"kind": kind, "things": frozenset(things), "text": text, "row": [*row, total]})
    return deals


def is_mixed(deals: list[dict]) -> bool:
    """Whether there are enough kinds of deals, with nothing said twice."""
    kinds = Counter(deal["kind"] for deal in deals)
    things = Counter(deal["things"] for deal in deals)
    both = Counter((deal["kind"], deal["things"]) for deal in deals)
    return len(kinds) >= 4 and max(kinds.values()) <= 2 and max(things.values()) <= 2 and max(both.values()) == 1


def solve(rows: list[list[int]]) -> list[dict] | None:
    """Work out the prices one at a time, the way a player would. None if that gets stuck.

    Each row is a deal: how many of each thing, then what they come to. Every step
    uses one deal, or two deals added up or compared, that leave just one unknown
    price. So when this works, no other prices fit the deals.
    """
    choices = [([i], row) for i, row in enumerate(rows)]
    for (i, a), (j, b) in combinations(enumerate(rows), 2):
        choices.append(([i, j], [x - y for x, y in zip(a, b)]))
        choices.append(([i, j], [x + y for x, y in zip(a, b)]))

    prices: dict[int, int] = {}
    steps = []
    while len(prices) < PER_DAY:
        for used, (*counts, total) in choices:
            unknown = [thing for thing, count in enumerate(counts) if count and thing not in prices]
            if len(unknown) == 1:
                break
        else:
            return None
        thing = unknown[0]
        rest = sum(count * prices.get(i, 0) for i, count in enumerate(counts))
        prices[thing] = (total - rest) // counts[thing]
        steps.append({"deals": used, "thing": thing, "price": prices[thing]})
    return steps


def pick_deals(rng: random.Random) -> tuple[list[int], list[str], list[dict]]:
    """Prices, deals that give away exactly those prices, and the steps to work them out."""
    tricky = rng.choice(TRICKY_STEPS)
    while True:  # finds one within a few hundredths of a second
        # The lower of two random prices, so most things are cheap and a few aren't.
        prices = [min(rng.randint(1, HIGHEST), rng.randint(1, HIGHEST)) for _ in range(PER_DAY)]
        kinds: dict[int, list[dict]] = {}
        for deal in true_deals(prices):
            kinds.setdefault(deal["kind"], []).append(deal)
        for _ in range(20):
            # Picking the kind first gives the rarer kinds a fair chance.
            deals = [rng.choice(kinds[rng.choice(list(kinds))]) for _ in range(rng.choice([PER_DAY, PER_DAY + 1]))]
            if not is_mixed(deals):
                continue
            steps = solve([deal["row"] for deal in deals])
            if not steps or sum(len(step["deals"]) == 2 for step in steps) != tricky:
                continue
            if {step["thing"]: step["price"] for step in steps} == dict(enumerate(prices)):
                return prices, [deal["text"] for deal in deals], steps


def right_on(puzzle: dict, play: dict) -> list[int | None]:
    """Which try got each price right (0 is the first), or None if none did."""
    return [
        next((number for number, prices in enumerate(play["tries"]) if prices[thing] == price), None)
        for thing, price in enumerate(puzzle["prices"])
    ]


def compare(guess: int, price: int) -> str:
    return "right" if guess == price else "more" if price > guess else "less"


class Game(DailyGame):
    id = "yardsale"
    name = "Jake's Yard Sale"
    blurb = "Work out the missing price tags"
    icon = "🏷️"

    def new_puzzle(self, rng: random.Random, past: list[dict]) -> dict:
        # Pick from the half of the things that haven't been for sale for the longest time.
        last_sold = {thing["name"]: day for day, puzzle in enumerate(past) for thing in puzzle["things"]}
        choices = rng.sample(THINGS, len(THINGS))
        choices.sort(key=lambda thing: last_sold.get(thing[1], -1))
        things = rng.sample(choices[: max(PER_DAY, len(choices) // 2)], PER_DAY)
        prices, deals, steps = pick_deals(rng)
        return {
            "things": [dict(zip(("icon", "name", "plural", "about"), thing)) for thing in things],
            "prices": prices,
            "deals": deals,
            "steps": steps,
        }

    def new_play(self, puzzle: dict) -> dict:
        return {"tries": []}  # each try is a list of prices

    def move(self, puzzle: dict, play: dict, move: dict) -> str | None:
        """{"prices": [4, 12, 7, 1, 9]}, in the same order as the things."""
        prices = move.get("prices")
        if type(prices) is not list or len(prices) != PER_DAY:
            return "Put a price on everything first."
        if any(type(price) is not int or not 1 <= price <= HIGHEST for price in prices):
            return f"Everything needs a whole-dollar price from $1 to ${HIGHEST}."
        found = right_on(puzzle, play)
        prices = [price if got is None else puzzle["prices"][i] for i, (price, got) in enumerate(zip(prices, found))]
        for i, price in enumerate(prices):
            if found[i] is None and any(price == earlier[i] for earlier in play["tries"]):
                return f"You already tried ${price} for the {puzzle['things'][i]['name']}."
        play["tries"].append(prices)

    def is_over(self, puzzle: dict, play: dict) -> bool:
        return len(play["tries"]) >= TRIES or None not in right_on(puzzle, play)

    def view(self, puzzle: dict, play: dict) -> dict:
        over, tries, found = self.is_over(puzzle, play), play["tries"], right_on(puzzle, play)
        return {
            "things": [
                {
                    **thing,
                    "price": price if over or got is not None else None,
                    "rightOn": None if got is None else got + 1,
                }
                for thing, price, got in zip(puzzle["things"], puzzle["prices"], found)
            ],
            "deals": puzzle["deals"],
            "tries": [
                [{"price": guess, "is": compare(guess, price)} for guess, price in zip(prices, puzzle["prices"])]
                for prices in tries
            ],
            "maxTries": TRIES,
            "highest": HIGHEST,
            "steps": puzzle["steps"] if over else None,
        }

    def score(self, puzzle: dict, play: dict) -> int:
        return sum(FIRST_TRY if got == 0 else LATER_TRY for got in right_on(puzzle, play) if got is not None)

    def max_score(self, puzzle: dict) -> int:
        return PER_DAY * FIRST_TRY

    def marks(self, puzzle: dict, play: dict) -> str:
        """🥇 for right on the first try, 🥈 the second, 🥉 the third, and ❌ for never."""
        return "".join("❌" if got is None else "🥇🥈🥉"[min(got, 2)] for got in right_on(puzzle, play))
