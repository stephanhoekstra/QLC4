"""PIX shapes (column 4) and runs (column 5): Sequences on the head dimmers only, so they mask the colors.

Speeds (fixed, follow the Shift tap): shapes 1 beat, runs half a beat per step.
Usage: python build/30_shapes_runs.py [Hidden-Workspace.qxw]
"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show
from pix import pix_dimmers, ALL

ONE_BEAT, HALF_BEAT = 6, 5   # speed dial multiplier index
SHAPE_LED, RUN_LED = 6, 6    # white pads: shapes and runs have no color of their own

A = list(range(8)); B = list(range(8, 16))
OUT_IN = [[0, 7, 8, 15], [1, 6, 9, 14], [2, 5, 10, 13], [3, 4, 11, 12]]


def sparkle_steps():
    rnd = random.Random(1612)   # fixed seed: the same sparkle every load
    return [rnd.sample(range(16), 3) for _ in range(8)]


def comet(path):
    """Bounce path with a 2-pixel trail at 50% and 20% behind the head."""
    steps = []
    for i, p in enumerate(path):
        lv = {}
        for back, val in ((2, 51), (1, 128)):
            if i - back >= 0:
                lv[path[i - back]] = val
        lv[p] = 255
        steps.append(lv)
    return steps


BOUNCE = list(range(16)) + list(range(14, 0, -1))   # 30 steps, no double hit at the ends

SHAPES = [  # row, pattern, steps (pixel lists), speed index
    (1, "Half swap", [A[:4] + B[:4], A[4:] + B[4:]], ONE_BEAT),
    (2, "Bar swap", [A, B], ONE_BEAT),
    (3, "Outside-in", OUT_IN, ONE_BEAT),
    (4, "Build-up", [sum(OUT_IN[:k], []) for k in range(1, 5)], ONE_BEAT),
    (5, "Odd-even", [list(range(0, 16, 2)), list(range(1, 16, 2))], ONE_BEAT),
    (6, "Full flash", [range(16), []], HALF_BEAT),       # on/off: one flash per beat
    (7, "Sparkle", sparkle_steps(), ONE_BEAT),
]
RUNS = [
    (1, "Each bar rightward", [[i, 8 + i] for i in range(8)]),
    (2, "Each bar leftward", [[7 - i, 15 - i] for i in range(8)]),
    (3, "A to B", [[i] for i in range(16)]),
    (4, "B to A", [[15 - i] for i in range(16)]),
    (5, "Mirror in", [[i, 15 - i] for i in range(8)]),      # A runs toward B, B toward A
    (6, "Mirror out", [[7 - i, 8 + i] for i in range(8)]),
    (7, "Bounce", [[p] for p in BOUNCE]),
    (8, "Comet bounce", comet(BOUNCE)),
]


def main(path):
    show = Show(path)
    for row, pattern, steps, speed in SHAPES:
        name = f"PIX Shape {pattern} 1 beat"
        fid = show.add_sequence(name, ALL, [pix_dimmers(s) for s in steps], path="PIX/Shapes")
        show.assign_pad(4, row, fid, SHAPE_LED)
        show.follow_bpm(fid, speed)
    for row, pattern, steps in RUNS:
        name = f"PIX Run {pattern} Half beat"
        fid = show.add_sequence(name, ALL, [pix_dimmers(s) for s in steps], path="PIX/Runs")
        show.assign_pad(5, row, fid, RUN_LED)
        show.follow_bpm(fid, HALF_BEAT)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
