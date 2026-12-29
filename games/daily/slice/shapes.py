"""Shapes for Jake's Slice, and the sums that work out exactly how much of a bake is left.

Shapes are plain numbers, so they can be saved and sent to the page. There are only two sorts:
  {"circle": [x, y, radius]}
  {"corners": [[x, y], [x, y], ...]}    its sides can't cross each other
"""

from math import acos, atan2, cos, hypot, pi, radians, sin, sqrt


def circle(x: float, y: float, radius: float) -> dict:
    return {"circle": [round(x, 3), round(y, 3), round(radius, 3)]}


def corners(points: list) -> dict:
    return {"corners": [[round(x, 3), round(y, 3)] for x, y in points]}


def spot(x: float, y: float, angle: float, distance: float) -> tuple[float, float]:
    """The point this far from (x, y) in some direction, in degrees."""
    return x + distance * cos(radians(angle)), y + distance * sin(radians(angle))


def percent_left(whole: dict, hole: dict | None, cuts: list[dict]) -> float:
    """How much of a bake is left once the cuts are gone. The hole was never part of it."""
    holes = [hole] if hole else []
    return 100 * area(whole, holes + cuts) / area(whole, holes)


def area(whole: dict, gone: list[dict]) -> float:
    """The size of a shape with others taken out of it. They can overlap, or stick out past its edge.

    This walks around the outline of what's left. That's made of the parts of the whole's outline
    that haven't been cut away, and the parts of each cut that are inside the whole and not inside
    another cut. Every step sweeps out a sliver of area as seen from (0, 0), and the slivers add up
    to the whole area. The cuts are walked the other way around, so theirs are taken off.
    """
    total = 0
    for shape in [whole, *gone]:
        others = [other for other in [whole, *gone] if other is not shape]
        for x, y, sliver in steps(shape, others):
            if all(inside(other, x, y) == (other is whole) for other in others):
                total += sliver if shape is whole else -sliver
    return total


def steps(shape: dict, others: list[dict]) -> list[tuple[float, float, float]]:
    """A shape's outline, split up wherever another one crosses it: each part's middle and its sliver of area."""
    found = []
    if "circle" in shape:
        cx, cy, r = shape["circle"]
        turns = sorted(atan2(y - cy, x - cx) for other in others for x, y in crossings(shape, other)) or [0]
        for a, b in zip(turns, turns[1:] + [turns[0] + 2 * pi]):
            middle = (a + b) / 2
            sliver = r * (r * (b - a) + cx * (sin(b) - sin(a)) - cy * (cos(b) - cos(a))) / 2
            found.append((cx + r * cos(middle), cy + r * sin(middle), sliver))
        return found
    for start, end in sides(shape):
        points = [point for other in others for point in crossings_on(start, end, other)]
        points.sort(key=lambda point: hypot(point[0] - start[0], point[1] - start[1]))
        for (x1, y1), (x2, y2) in zip([start, *points], [*points, end]):
            found.append(((x1 + x2) / 2, (y1 + y2) / 2, (x1 * y2 - x2 * y1) / 2))
    # Corners can be listed in either direction. Going the wrong way around makes the area negative.
    way = 1 if sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in sides(shape)) > 0 else -1
    return [(x, y, way * sliver) for x, y, sliver in found]


def sides(shape: dict) -> list[tuple]:
    points = shape["corners"]
    return list(zip(points, points[1:] + points[:1]))


def inside(shape: dict, x: float, y: float) -> bool:
    if "circle" in shape:
        cx, cy, r = shape["circle"]
        return hypot(x - cx, y - cy) < r
    # A line going right from a point inside crosses the sides an odd number of times.
    odd = False
    for (x1, y1), (x2, y2) in sides(shape):
        if (y1 <= y) != (y2 <= y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            odd = not odd
    return odd


def crossings(round_one: dict, other: dict) -> list[tuple[float, float]]:
    """Where a circle crosses another shape's outline."""
    if "corners" in other:
        return [point for start, end in sides(other) for point in crossings_on(start, end, round_one)]
    (x1, y1, r1), (x2, y2, r2) = round_one["circle"], other["circle"]
    apart = hypot(x2 - x1, y2 - y1)
    if not abs(r1 - r2) < apart < r1 + r2:
        return []
    toward, off = atan2(y2 - y1, x2 - x1), acos((apart**2 + r1**2 - r2**2) / (2 * apart * r1))
    return [(x1 + r1 * cos(turn), y1 + r1 * sin(turn)) for turn in (toward - off, toward + off)]


def crossings_on(start: list, end: list, other: dict) -> list[tuple[float, float]]:
    """Where the straight line from start to end crosses a shape's outline."""
    (x, y), dx, dy = start, end[0] - start[0], end[1] - start[1]
    along = []  # how far along the line each crossing is, from 0 to 1
    if "circle" in other:
        cx, cy, r = other["circle"]
        a, b, c = dx * dx + dy * dy, dx * (x - cx) + dy * (y - cy), (x - cx) ** 2 + (y - cy) ** 2 - r * r
        if a and b * b > a * c:
            root = sqrt(b * b - a * c)
            along = [(-b - root) / a, (-b + root) / a]
    else:
        for (x1, y1), (x2, y2) in sides(other):
            slant = dx * (y2 - y1) - dy * (x2 - x1)
            if slant and 0 <= ((x1 - x) * dy - (y1 - y) * dx) / slant <= 1:
                along.append(((x1 - x) * (y2 - y1) - (y1 - y) * (x2 - x1)) / slant)
    return [(x + t * dx, y + t * dy) for t in along if 0 < t < 1]
