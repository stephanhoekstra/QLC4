"""Pan button (bottom row 2): picks a random new primary color every bar of the tapped tempo (Stephan 2026-12-17).

QLC+ functions can't press palette presets directly, so a chaser drives a loopback universe whose input is
mapped to extra Color1 presets in every palette widget. Each step flips exactly one LTP channel, because the
loopback input fires only on a change and a released channel would press its preset again. The random order is
fixed (96 bars, played twice so every channel is flipped an even number of times and the loop stays valid).
Usage: python build/70_palette_chaser.py [Hidden-Workspace.qxw]
"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show, DRIVER_UNIVERSE

DRIVER = 8              # fixture ID
PAN = 229               # bottom row button 2
ONE_BAR = 8             # speed dial multiplier index: 4 beats


def main(path):
    show = Show(path)
    show.add_loopback_universe(DRIVER_UNIVERSE, "Palette driver (loopback)")
    show.add_fixture(DRIVER, "Palette driver", DRIVER_UNIVERSE, 0, 8)
    show.force_ltp(DRIVER, range(8))
    old = show.func_by_name("Palette Primary Step up 1 bar")
    if old is not None:
        show.remove_functions([old.get("ID")])
    scene = {(k, v): show.add_scene(f"Palette driver primary {k + 1} {'on' if v else 'off'}", {DRIVER: {k: v}},
                                    "Palette/Driver") for k in range(8) for v in (255, 0)}
    for k in range(8):
        for lap in (1, 2):
            f = show.func_by_name(f"Palette driver primary {k + 1} lap {lap}")
            if f is not None:
                show.remove_functions([f.get("ID")])
    rnd = random.Random("primary-2026")
    seq = [rnd.randrange(8)]
    while len(seq) < 96 or seq[-1] == seq[0]:
        seq.append(rnd.choice([c for c in range(8) if c != seq[-1]]))
        if len(seq) > 96:
            seq = seq[:96]
            seq[-1] = rnd.choice([c for c in range(8) if c not in (seq[-2], seq[0])])
    state, steps = [0] * 8, []
    for c in seq * 2:
        state[c] = 0 if state[c] else 255
        steps.append(scene[(c, state[c])])
    ch = show.add_chaser("Palette Primary Random 1 bar", steps, path="Palette")
    show.follow_bpm(ch, ONE_BAR)
    show.assign_button(PAN, ch)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
