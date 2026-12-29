"""Rules for Jake's Postcard: guess which city Jake wrote from.

Jake smudged most of his postcard. You start with one line of it. Every wrong guess
clears up another line, and tells you how far away Jake is and which way to go.

What Jake wrote is in postcards.py, and the cities you can guess are in cities.py.
Both files say how to add more.
"""

import re
import unicodedata
from math import asin, atan2, cos, degrees, radians, sin, sqrt

from games.daily.postcard.cities import ALSO, CITIES
from games.daily.postcard.postcards import POSTCARDS
from games.daily_game import DailyGame

# ---- Settings: change these to taste -------------------------------------
MAX_GUESSES = 6  # guessing right the first time is worth this many points, and each wrong guess costs one

# How close a guess was: (up to this many km away, emoji, in words)
CLOSENESS = [
    (500, "🔥", "So close"),
    (2000, "☀️", "Close"),
    (5000, "⛅", "Not too far"),
    (10000, "☁️", "Far"),
    (99999, "❄️", "Very far"),
]
RIGHT = "🎯"
# ---------------------------------------------------------------------------

WAYS = ["north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"]
EARTH = 6371  # the Earth's radius in km
KM_PER_MILE = 1.609344
LONGEST = 60  # no city's name is longer than this


def plain(text: str) -> str:
    """"São Paulo" -> "sao paulo", so capitals, accents and punctuation don't matter. page.js does the same."""
    text = unicodedata.normalize("NFD", text.lower().replace("ł", "l").replace("ø", "o"))
    return " ".join(re.sub(r"[^a-z0-9 ]", "", text.replace("-", " ")).split())


PLACES = {name: (country, lat, lon) for name, country, lat, lon in CITIES}
# Everything that can be typed for each city -> its name
TYPED = {
    plain(typed): name
    for name, (country, _, _) in PLACES.items()
    for typed in [name, f"{name}, {country}", *ALSO.get(name, [])]
}


def distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """The shortest way over the Earth's surface in km (the haversine formula)."""
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH * asin(min(1, sqrt(a)))


def direction(lat1: float, lon1: float, lat2: float, lon2: float) -> int:
    """Which way to set off for the shortest trip, as a spot in WAYS."""
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    east = sin(lon2 - lon1) * cos(lat2)
    north = cos(lat1) * sin(lat2) - sin(lat1) * cos(lat2) * cos(lon2 - lon1)
    return round(degrees(atan2(east, north)) / 45) % 8


def rounded(length: float) -> str:
    """To the nearest 100, or the nearest 10 for short trips: 3412 -> "3,400"."""
    step = 100 if length >= 1000 else 10
    return f"{max(step, round(length / step) * step):,}"


class Game(DailyGame):
    id = "postcard"
    name = "Jake's Postcard"
    blurb = "Which city did Jake write from?"
    icon = "📮"

    def new_puzzle(self, rng, past):
        # Go for a city that hasn't been used for the longest time.
        last_used = {puzzle["city"]: i for i, puzzle in enumerate(past)}
        cities = rng.sample(sorted(POSTCARDS), len(POSTCARDS))
        city = min(cities, key=lambda city: last_used.get(city, -1))
        country, lat, lon = PLACES[city]
        return {"city": city, "country": country, "lat": lat, "lon": lon, "lines": POSTCARDS[city]}

    def new_play(self, puzzle):
        return {"guesses": []}

    def move(self, puzzle, play, move):
        typed = move.get("city")
        if type(typed) is not str or len(typed) > LONGEST:
            return "Pick a city from the list."
        city = TYPED.get(plain(typed))
        if city is None:
            return "Jake doesn't know that one. Pick a city from the list."
        if any(guess["city"] == city for guess in play["guesses"]):
            return f"You already guessed {city}."
        country, lat, lon = PLACES[city]
        trip = (lat, lon, puzzle["lat"], puzzle["lon"])
        play["guesses"].append({"city": city, "country": country, "km": distance(*trip), "way": direction(*trip)})
        return None

    def is_won(self, puzzle, play):
        return any(guess["city"] == puzzle["city"] for guess in play["guesses"])

    def is_over(self, puzzle, play):
        return self.is_won(puzzle, play) or len(play["guesses"]) >= MAX_GUESSES

    def view(self, puzzle, play):
        over, tries, lines = self.is_over(puzzle, play), len(play["guesses"]), puzzle["lines"]
        clear = len(lines) if over else min(1 + tries, len(lines))
        view = {
            "lines": lines[:clear],
            "smudged": len(lines) - clear,
            # Once every line is clear, the next wrong guess clears up the city's first letter.
            "letter": puzzle["city"][0] if over or tries >= len(lines) else "",
            "guesses": [self.describe(puzzle, guess) for guess in play["guesses"]],
            "max": MAX_GUESSES,
            "won": self.is_won(puzzle, play),
            "answer": [puzzle["city"], puzzle["country"]] if over else None,
        }
        if not over:
            view["cities"] = [[name, PLACES[name][0], *ALSO.get(name, [])] for name in sorted(PLACES, key=plain)]
        return view

    def describe(self, puzzle, guess):
        """A guess for the page: how far off it was, and which way to go."""
        if guess["city"] == puzzle["city"]:
            return {"city": guess["city"], "country": guess["country"], "right": True, "mark": RIGHT}
        _, mark, words = closeness(guess["km"])
        return {
            "city": guess["city"],
            "country": guess["country"],
            "right": False,
            "mark": mark,
            "words": words,
            "km": rounded(guess["km"]),
            "miles": rounded(guess["km"] / KM_PER_MILE),
            "way": WAYS[guess["way"]],
            "turn": guess["way"] * 45,  # how far to turn an arrow that points up
        }

    def score(self, puzzle, play):
        return MAX_GUESSES + 1 - len(play["guesses"]) if self.is_won(puzzle, play) else 0

    def max_score(self, puzzle):
        return MAX_GUESSES

    def marks(self, puzzle, play):
        return "".join(self.describe(puzzle, guess)["mark"] for guess in play["guesses"])


def closeness(km: float) -> tuple[int, str, str]:
    return next(level for level in CLOSENESS if km <= level[0])
