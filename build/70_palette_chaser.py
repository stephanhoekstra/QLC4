"""Pan button (bottom row 2): steps the primary color up through the 8 colors, one per bar of the tapped tempo.

QLC+ functions can't press palette presets directly, so a chaser drives a loopback universe whose input is
mapped to extra Color1 presets in every palette widget. Each step flips exactly one LTP channel (255 on the
first lap, 0 on the second), because the loopback input fires only on a change and a released channel
would press its preset again.
Usage: python build/70_palette_chaser.py [Hidden-Workspace.qxw]
"""
import sys, os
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
    steps = []
    for lap, val in ((1, 255), (2, 0)):
        for k in range(8):
            steps.append(show.add_scene(f"Palette driver primary {k + 1} lap {lap}", {DRIVER: {k: val}},
                                        "Palette/Driver"))
    ch = show.add_chaser("Palette Primary Step up 1 bar", steps, path="Palette")
    show.follow_bpm(ch, ONE_BAR)
    show.assign_button(PAN, ch)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
