"""Column 1: 8 combos from calm (row 1) to wild (row 8). Columns 4-8 are unmapped; their functions stay as
building blocks.

A combo is a Script that plays a pre-shuffled list of looks and loops. A look is a Collection of building
blocks (color or wash + optional shape/run + optional discospot part). Each look lasts 4 to 64 bars (calm combos long, wild ones short),
counted by a "timer" chaser on the speed dial (16 beats per step), so lengths follow the Shift tap.
Design approved by Stephan 2026-12-16 (thread "Build 8 combos for the APC grid").
Usage: python build/50_combos.py [Hidden-Workspace.qxw]
"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show
from pix import pix_dimmers

SIXTEEN_BEATS, ONE_BAR = 10, 8      # speed dial multiplier index (16x, 4x one beat)
SPOT = 0

# building blocks (names of existing functions)
WASH = {"T": "PIX Wash Together", "I": "PIX Wash Independent", "PF": "PIX Wash Pair fade 4 beats",
        "B": "PIX Wash Breathing 4 beats"}
COLOR = {"M": "PIX Color Mono", "H": "PIX Color Halves 2 beats", "A": "PIX Color Alternating",
         "P": "PIX Color Per bar 2 beats", "R": "PIX Color Roll 1 beat", "S": "PIX Color Swap 2 beats",
         "W": "PIX Color White accent 1 beat"}
SHAPE = {"half": "PIX Shape Half swap 1 beat", "bar": "PIX Shape Bar swap 1 beat",
         "outin": "PIX Shape Outside-in 1 beat", "build": "PIX Shape Build-up 1 beat",
         "oddeven": "PIX Shape Odd-even 1 beat", "flash": "PIX Shape Full flash 1 beat",
         "sparkle": "PIX Shape Sparkle 1 beat",
         "right": "PIX Run Each bar rightward Half beat", "left": "PIX Run Each bar leftward Half beat",
         "atob": "PIX Run A to B Half beat", "btoa": "PIX Run B to A Half beat",
         "mirin": "PIX Run Mirror in Half beat", "mirout": "PIX Run Mirror out Half beat",
         "bounce": "PIX Run Bounce Half beat", "comet": "PIX Run Comet bounce Half beat"}
DISCO = {"on": "Discospot On Palette color", "white": "Discospot On White",
         "fw": "Discospot Flash White Half beat", "fp": "Discospot Flash Palette color Half beat",
         "fwp": "Discospot Flash White-palette Half beat", "burst": "Discospot Strobe burst White 1 bar in 4"}
DARK = "PIX Dark"
BLOCKS = {**WASH, **COLOR, **SHAPE, **{"d" + k: v for k, v in DISCO.items()}, "dark": DARK}

# name, pad LED, look recipes (block keys), look lengths in bars to draw from
COMBOS = [
    ("Combo 1 Washes", 6,
     ["T", "I", "PF", "B", "T don", "I dwhite", "B don", "PF dwhite"], [64, 64, 32]),
    ("Combo 2 Calm colors", 6,
     ["T", "M", "A", "I don", "A dwhite", "PF", "M don", "B"], [64, 32, 32]),
    ("Combo 3 Slow shapes", 6,
     ["H half", "P bar", "A half", "M bar", "H", "P", "B don"], [32, 32, 16]),
    ("Combo 4 Runs", 6,
     ["M right", "A left", "H atob", "P btoa", "M don", "A right dwhite"], [32, 16, 16]),
    ("Combo 5 Shapes and mirrors", 6,
     ["A oddeven", "H outin", "M build", "P mirin", "A mirout", "R don"], [16, 16, 8]),
    ("Combo 6 Fast runs", 6,
     ["S bounce", "R comet", "S build dfp", "H bounce dfw", "P oddeven", "R mirout dfwp"], [16, 8, 8]),
    ("Combo 7 Flashes", 6,
     ["M flash", "A sparkle", "S comet", "W", "dark dfw", "H flash dfp", "dark", "P sparkle"], [8, 8, 4]),
    ("Combo 8 Contrast", 6,
     ["M flash dfw", "dark", "S oddeven", "W flash", "dark dburst", "A comet dfwp", "H sparkle dfp"], [8, 4, 4]),
]
LOOKS_PER_COMBO = 24


def shuffled(looks, n, rnd):
    """n picks from looks, every look about equally often, never the same look twice in a row (also across the loop)."""
    out = []
    while len(out) < n:
        batch = looks[:]
        rnd.shuffle(batch)
        if out and batch[0] == out[-1]:
            batch.append(batch.pop(0))
        out += batch
    out = out[:n]
    if out[0] == out[-1]:
        out[-1], out[-2] = out[-2], out[-1]
    return out


def main(path):
    show = Show(path)
    fid = lambda name: show.func_by_name(name).get("ID")

    # extra building blocks
    show.add_scene(DARK, pix_dimmers([]), "PIX")
    burst = {SPOT: {0: 255, 4: 255, 5: 200}}
    b = show.add_sequence(DISCO["burst"], burst, [burst, {SPOT: {}}, {SPOT: {}}, {SPOT: {}}], path="Discospot")
    show.follow_bpm(b, ONE_BAR)

    tick = show.add_scene("Combo timer tick", {5: {0: 0}}, "Combos/Timers")
    timers = {}
    for bars in (4, 8, 16, 32, 64):
        t = show.add_chaser(f"Combo timer {bars} bars", [tick] * (bars // 4), path="Combos/Timers", run_order="SingleShot")
        show.follow_bpm(t, SIXTEEN_BEATS)
        timers[bars] = t

    combo_ids = {}
    for name, led, recipes, lengths in COMBOS:   # create all scripts first so each can stop the others
        combo_ids[name] = show.add_script(name, [], "Combos")

    for row, (name, led, recipes, lengths) in enumerate(COMBOS, 1):
        rnd = random.Random(f"{name}-2026")
        looks = {}
        for i, r in enumerate(recipes, 1):
            looks[r] = show.add_collection(f"{name} Look {i}", [fid(BLOCKS[k]) for k in r.split()], f"Combos/{name}")
        lines = ["// " + name + ": pre-shuffled looks, each 4-64 bars by the tapped tempo"]
        lines = [f"stopfunction:{combo_ids[o]}" for o in combo_ids if o != name] + lines + ["label:loop"]
        for r in shuffled(recipes, LOOKS_PER_COMBO, rnd):
            t = timers[rnd.choice(lengths)]
            lines += [f"startfunction:{looks[r]}", f"startfunction:{t}", f"waitfunctionstart:{t}",
                      f"waitfunctionstop:{t}", f"stopfunction:{looks[r]}"]
        lines.append("jump:loop")
        show.add_script(name, lines, "Combos")
        show.assign_pad(1, row, combo_ids[name], led)

    for col in range(4, 9):
        for row in range(1, 9):
            show.clear_pad(col, row)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
