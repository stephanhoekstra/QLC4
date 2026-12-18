"""Pan and Send (bottom row buttons 2 and 3): automatic palette changes (Stephan 2026-12-17), every 6 minutes
(2026-12-18, was every bar).
  Pan:  a random new color, primary and secondary the same (monochromatic).
  Send: a random new complementary pair.
  Pressing one turns the other off; both off = the palette stays where it is. A palette pad pressed by hand
  stops both.

QLC+ functions can't press palette presets, so each chaser drives a loopback universe whose input is mapped to
extra presets in every palette widget (mono set: ch 0-15, complementary set: ch 16-31). A loopback input only
fires on a change, so every step writes a value its channel has never had in the sequence (also safe after a
stop and restart). The random order is fixed (96 steps, loops).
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
STEP_MS = 6 * 60 * 1000  # Stephan 2026-12-18: a new palette every 6 minutes (fixed time, not the tap tempo)
BARS = 96
COMPLEMENT = lambda k: (k + 4) % 8    # red-cyan, orange-blue, yellow-purple, green-magenta

OLD = ["Palette Primary Step up 1 bar", "Palette Primary Random 1 bar", "Palette Secondary Random 1 bar",
       "Palette Mono Random 1 bar", "Palette Complementary Random 1 bar"]
OLD += [f"Palette driver {w} {k} {s}" for w in ("primary", "secondary") for k in range(1, 9) for s in ("on", "off")]
OLD += [f"Palette driver primary {k} lap {l}" for k in range(1, 9) for l in (1, 2)]


def random_colors(seed):
    rnd = random.Random(seed)
    seq = [rnd.randrange(8)]
    while len(seq) < BARS:
        seq.append(rnd.choice([c for c in range(8) if c != seq[-1]]))
    while seq[-1] == seq[0]:
        seq[-1] = rnd.choice([c for c in range(8) if c not in (seq[-2], seq[0])])
    return seq


def main(path):
    show = Show(path)
    show.remove_functions([f.get("ID") for f in show._funcs() if f.get("Name") in OLD])
    show.add_loopback_universe(DRIVER_UNIVERSE, "Palette driver (loopback)")
    show.add_fixture(DRIVER, "Palette driver", DRIVER_UNIVERSE, 0, 32)
    show.force_ltp(DRIVER, range(32))

    chasers = {}
    for label, base, secondary in (("Mono", 0, lambda k: k), ("Complementary", 16, COMPLEMENT)):
        count = {}
        steps = []
        for bar, k in enumerate(random_colors(f"{label}-2026")):
            vals = {}
            for ch in (base + k, base + 8 + secondary(k)):
                count[ch] = count.get(ch, 0) + 1      # 1, 2, 3...: never repeats within the sequence
                vals[ch] = count[ch]
            steps.append(show.add_scene(f"Palette driver {label.lower()} bar {bar + 1}", {DRIVER: vals},
                                        "Palette/Driver"))
        chasers[label] = show.add_chaser(f"Palette {label} Random 6 min", steps, duration_ms=STEP_MS, path="Palette")

    # Pan and Send are mutually exclusive: each button plays a collection of its chaser + a script that stops the other
    colls = {}
    for label in ("Mono", "Complementary"):
        colls[label] = show.add_collection(f"Palette {label} (button)", [], "Palette")
    for label, other, button in (("Mono", "Complementary", PAN), ("Complementary", "Mono", SEND)):
        stop = show.add_script(f"Palette stop {other.lower()}", [f"stopfunction:{colls[other]}"], "Palette")
        show.add_collection(f"Palette {label} (button)", [chasers[label], stop], "Palette")
        show.assign_button(button, colls[label])

    # pressing a palette pad by hand stops both
    stop = show.add_script("Stop palette chasers", [f"stopfunction:{colls[l]}" for l in colls]
                           + [f"stopfunction:{chasers[l]}" for l in chasers], "Palette")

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
