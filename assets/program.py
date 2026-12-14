"""Demo. Replace the shot list, names, timing and drawing functions for each commission."""

from scenes import *

cuts = [0, 25, 41, 54, 66, 76, 125]
SHOTS = [
    ("山岚", lambda u: wild(u, 0), 1),
    ("折扇", lambda u: fan(u, 0), 0),
    ("银蝶", lambda u: butterfly(u, 1), 0),
    ("雨声", lambda u: wild(u, 3), 0),
    ("飞瀑", lambda u: wild(u, 2), 0),
    ("灯火", lambda u: village(u, True), 0),
]


def sequence(edition):
    return SHOTS


def draw(edition, i, u):
    name, fn, dark = sequence(edition)[i]
    sec = (cuts[i + 1] - cuts[i]) / 25
    t = 0.5 + (drift(u) - 0.5) * min(1, 0.32 + sec * 0.68)
    fn(t)
    frame = finish(cuts[i] / 25 + u * sec, u, edition)
    last = i == len(SHOTS) - 1
    caption(
        name,
        dark,
        last,
        min(1, 4 * u) if last else 1,
        y=-157 if last or i == 2 else -110,
    )
    return frame
