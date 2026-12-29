"""Jake's Tune: Jake hums a short tune he just made up, and you play it back by ear.

You fill a row of slots by tapping six colored bars, then check it. Each slot
says whether your note is right, too high or too low, and right notes stay put.

There's no list of tunes to add to: new_puzzle() makes them up, and sounds_nice()
decides which ones are good enough. To change how they sound, add a scale or a
rhythm below. page.js draws the game and makes the sounds.
"""

import random

from games.daily_game import DailyGame

# ---- Settings: change these to taste -------------------------------------
CHECKS = 5  # getting it on the first check is worth this many points

# Six bars, lowest first, in semitones above the lowest bar, and which bars are home
# (counting from 0). Tunes end on a home bar, which makes them sound finished.
SCALES = [
    ((0, 2, 4, 7, 9, 12), (0, 5)),  # bright, home at both ends
    ((0, 2, 5, 7, 9, 12), (2,)),  # bright, home in the middle
    ((0, 3, 5, 7, 10, 12), (0, 5)),  # wistful, home at both ends
    ((0, 3, 5, 8, 10, 12), (2,)),  # wistful, home in the middle
]
LOWEST = (60, 67)  # the lowest bar is somewhere between these MIDI notes (60 is middle C)

# How long each note lasts: 1 is short, 2 is long. They all end on a long one.
# Each can have 6, 7 or 8 notes.
RHYTHMS = [
    "112112", "211112", "111122", "222112",
    "1111112", "1121122", "2211112", "1122112", "2112112",
    "11211112", "21111112", "11112112", "11221122", "22112112",
]
SPEEDS = (0.38, 0.42, 0.46)  # seconds a short note lasts

# How many bars up or down to the next note, and how often. Mostly small steps.
MOVES = {-3: 1, -2: 3, -1: 6, 0: 1, 1: 6, 2: 3, 3: 1}
# ---------------------------------------------------------------------------


def make_up(rng: random.Random, length: int, bars: int) -> list[int]:
    """Wander up and down the bars. It might not sound any good."""
    notes = [rng.randrange(bars)]
    while len(notes) < length:
        note = notes[-1] + rng.choices(list(MOVES), list(MOVES.values()))[0]
        if 0 <= note < bars:
            notes.append(note)
    return notes


def sounds_nice(notes: list[int], home: tuple[int, ...]) -> bool:
    """The rules a tune has to follow."""
    moves = [b - a for a, b in zip(notes, notes[1:])]
    ups_and_downs = [move > 0 for move in moves if move]
    turns = sum(a != b for a, b in zip(ups_and_downs, ups_and_downs[1:]))
    jumps = [i for i, move in enumerate(moves) if abs(move) > 2]
    return (
        notes[-1] in home
        and 1 <= abs(moves[-1]) <= 2  # it settles onto the last note
        and len(set(notes)) >= 4
        and max(map(notes.count, notes)) <= 3
        and moves.count(0) <= 1  # the same note twice in a row
        and sum(abs(move) <= 1 for move in moves) > len(moves) / 2  # mostly small steps
        and len(jumps) <= 1
        and all(moves[i] * moves[i + 1] < 0 for i in jumps)  # after a big jump, come back a little
        and 1 <= turns <= len(notes) / 2  # neither a plain run nor a zigzag
        and not any(notes[i:i + 2] == notes[i + 2:i + 4] for i in range(len(notes) - 3))  # no A B A B
    )


def compare(notes: list[int], tune: list[int]) -> list[str]:
    return ["right" if a == b else "high" if a > b else "low" for a, b in zip(notes, tune)]


class Game(DailyGame):
    id = "tune"
    name = "Jake's Tune"
    blurb = "Play back the tune Jake hums"
    icon = "🎶"

    def new_puzzle(self, rng: random.Random, past: list[dict]) -> dict:
        used = [puzzle["tune"] for puzzle in past]
        scale, home = rng.choice(SCALES)
        rhythm = rng.choice(RHYTHMS)
        # There are thousands of tunes, so a new one turns up right away. The limit is just to be safe.
        for _ in range(100):
            tune = make_up(rng, len(rhythm), len(scale))
            while not sounds_nice(tune, home):
                tune = make_up(rng, len(rhythm), len(scale))
            if tune not in used:
                break
        lowest = rng.randint(*LOWEST)
        return {
            "bars": [lowest + step for step in scale],  # each bar's MIDI note
            "tune": tune,  # which bar each note is, from 0
            "beats": [int(beat) for beat in rhythm],
            "speed": rng.choice(SPEEDS),
        }

    def new_play(self, puzzle: dict) -> dict:
        return {"tries": []}  # each try is a list of bars, like the tune

    def move(self, puzzle: dict, play: dict, move: dict) -> str | None:
        notes, tune = move.get("notes"), puzzle["tune"]
        if not isinstance(notes, list) or len(notes) != len(tune):
            return f"Fill all {len(tune)} slots first."
        if not all(type(note) is int and 0 <= note < len(puzzle["bars"]) for note in notes):
            return "Pick your notes from the bars."
        if notes in play["tries"]:
            return "You already tried that one. Change a note first."
        if any(old == note != new for old, note, new in zip(self.last(play), tune, notes)):
            return "Keep the notes you already got right."
        play["tries"].append(notes)

    def last(self, play: dict) -> list[int]:
        return play["tries"][-1] if play["tries"] else []

    def is_solved(self, puzzle: dict, play: dict) -> bool:
        return self.last(play) == puzzle["tune"]

    def is_over(self, puzzle: dict, play: dict) -> bool:
        return self.is_solved(puzzle, play) or len(play["tries"]) >= CHECKS

    def view(self, puzzle: dict, play: dict) -> dict:
        # The page has to play the tune, so unlike in the other games the answer is in what it gets
        # from the start. Someone who goes digging can find it. The page doesn't show it before the end.
        return {
            "bars": puzzle["bars"],
            "tune": puzzle["tune"],
            "beats": puzzle["beats"],
            "speed": puzzle["speed"],
            "tries": [{"notes": notes, "marks": compare(notes, puzzle["tune"])} for notes in play["tries"]],
            "left": CHECKS - len(play["tries"]),
            "solved": self.is_solved(puzzle, play),
        }

    def score(self, puzzle: dict, play: dict) -> int:
        return CHECKS + 1 - len(play["tries"]) if self.is_solved(puzzle, play) else 0

    def max_score(self, puzzle: dict) -> int:
        return CHECKS

    def marks(self, puzzle: dict, play: dict) -> str:
        """How many notes were right at each check, like "🎵 3 → 5 → 7 of 7 ✅"."""
        counts = [str(compare(notes, puzzle["tune"]).count("right")) for notes in play["tries"]]
        return f"🎵 {' → '.join(counts)} of {len(puzzle['tune'])} {'✅' if self.is_solved(puzzle, play) else '❌'}"
