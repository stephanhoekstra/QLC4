"""Pan button (bottom row 2): a random new primary color every bar of the tapped tempo; Send (bottom row 3) does
the same for the secondary color (Stephan 2026-12-17).

QLC+ functions can't press palette presets directly, so a chaser drives a loopback universe whose input is
mapped to extra Color1 presets in every palette widget. Each step flips exactly one LTP channel, because the
loopback input fires only on a change and a released channel would press its preset again. The random order is
fixed (96 bars, played twice so every channel is flipped an even number of times and the loop stays valid).
Usage: python build/70_palette_chaser.py [Hidden-Workspace.qxw]
"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show, DRIVER_UNIVERSE, NS
from palettes import PALETTES
from qlcws import grid_frame, pad_channel
from lxml import etree

DRIVER = 8              # fixture ID
PAN, SEND = 229, 230    # bottom row buttons 2 and 3
ONE_BAR = 8             # speed dial multiplier index: 4 beats


def main(path):
    show = Show(path)
    show.add_loopback_universe(DRIVER_UNIVERSE, "Palette driver (loopback)")
    show.add_fixture(DRIVER, "Palette driver", DRIVER_UNIVERSE, 0, 16)
    show.force_ltp(DRIVER, range(16))
    old = show.func_by_name("Palette Primary Step up 1 bar")
    if old is not None:
        show.remove_functions([old.get("ID")])
    for k in range(8):
        for lap in (1, 2):
            f = show.func_by_name(f"Palette driver primary {k + 1} lap {lap}")
            if f is not None:
                show.remove_functions([f.get("ID")])
    for slot, label, button in ((1, "Primary", PAN), (2, "Secondary", SEND)):
        base = (slot - 1) * 8
        scene = {(k, v): show.add_scene(f"Palette driver {label.lower()} {k + 1} {'on' if v else 'off'}",
                                        {DRIVER: {base + k: v}}, "Palette/Driver")
                 for k in range(8) for v in (255, 0)}
        rnd = random.Random(f"{label.lower()}-2026")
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
        ch = show.add_chaser(f"Palette {label} Random 1 bar", steps, path="Palette")
        show.follow_bpm(ch, ONE_BAR)
        show.assign_button(button, ch)
    # pressing a palette pad by hand stops both chasers (Stephan 2026-12-17)
    ids = [show.func_by_name(f"Palette {l} Random 1 bar").get("ID") for l in ("Primary", "Secondary")]
    stop = show.add_script("Stop palette chasers", [f"stopfunction:{i}" for i in ids], "Palette")
    def at(b):   # grid button position -> (col, row); pads are 65 px apart, row 8 on top
        ws = b.find(NS + "WindowState")
        return (int(ws.get("X")) - 5) // 65 + 1, 8 - (int(ws.get("Y")) - 30) // 65
    by_pos = {at(b): b for b in grid_frame(show.root).findall(NS + "Button")}
    for p in PALETTES:
        b = by_pos[(p["col"], p["row"])]
        b.set("Caption", ("Primary " if p["slot"] == 1 else "Secondary ") + p["name"])
        old_inp = b.find(NS + "Input")
        if old_inp is not None:
            b.remove(old_inp)
        b.find(NS + "Function").set("ID", stop)
        led = str(p["led"])   # pressed pad = selected color: bright
        b.append(etree.Element(NS + "Input", Universe="0", Channel=str(pad_channel(p["col"], p["row"])),
                               LowerValue=led, UpperValue=led, MonitorValue=led,
                               LowerParams="6", UpperParams="6", MonitorParams="6"))
        etree.indent(b, space=" ", level=4)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
