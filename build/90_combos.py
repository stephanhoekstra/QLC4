"""Combos (Stephan 2026-12-18): 8 combos in column 1, calm (row 1) to wild (row 8), pitched and built one at a time.

A combo plays Collections of elements one after another, each for a number of bars of the tapped tempo, and
repeats at the end. Only one combo runs at a time. The Volume button (bottom row 1) runs a chaser that switches
to a random combo every 5 minutes.

Why a Script and not a Chaser: a chaser step on the speed dial lasts at most 16 beats (4 bars), and repeating a
step restarts its elements. So the script starts a step's Collection plus a "timer" chaser on the dial
(4 bars per tick) and waits for the timer to finish. This was hardware-tested with the first combos (2026-12-16).
The "Combo steps" frame on the Virtual Console shows one button per step; the running step lights up.
Usage: python build/90_combos.py [Hidden-Workspace.qxw]
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from lxml import etree
from jam import Show, NS

SIXTEEN_BEATS = 10          # speed dial multiplier index: one timer tick = 16 beats = 4 bars
VOLUME = 228                # bottom row button 1
SWITCH_MS = 5 * 60 * 1000   # Volume: a random combo every 5 minutes
WHITE_PAD = 6

# combo name, steps: (bars, [element names])
# Rules (Stephan 2026-12-18): never combine PIX Streak White with a wash in a combo step,
# and never combine a Discospot with a wash in a combo step.
COMBOS = [
    ("Combo 1 Calm", [
        (16, ["PIX Wash Split"]),
        (16, ["PIX Wash Split Fade"]),
        (16, ["PIX Wash Split"]),
        (16, ["PIX Wash Split Fade"]),
    ]),
    ("Combo 2 Warm", [
        (16, ["PIX Wash Split Fade"]),
        (16, ["PIX Wash Split Heartbeat"]),
        (16, ["PIX Run Primary"]),
        (16, ["Discospot White Scene"]),     # solo spot moment
    ]),
    ("Combo 3 Pulse", [
        (16, ["PIX Wash Split Heartbeat"]),
        (16, ["PIX Random Pixels"]),
        (16, ["PIX Wash Split Heartbeat"]),
        (16, ["PIX Random Pixels"]),
    ]),
    ("Combo 4 Discospot", [
        (16, ["Discospot Random Color"]),
        (16, ["Discospot White Strobe Scene"]),
        (16, ["Discospot Random Color"]),
        (16, ["Discospot Random Color"]),
    ]),
    ("Combo 5 Streaks", [       # streaks only push RGB: base dimmers or Random Pixels, never a run or wash
        (16, ["PIX Streak White 8 bars"]),
        (16, ["PIX Random Pixels", "PIX Streak White 8 bars"]),
        (16, ["PIX Streak White 4 bars"]),
        (16, ["PIX Random Pixels", "PIX Streak White 4 bars"]),
    ]),
    ("Combo 6 Low Wash", [
        (16, ["PIX Wash Primary 20%"]),
        (16, ["PIX Wash Secondary 20%"]),
    ]),
    ("Combo 7 Spot Colors", [(8, [f"Discospot {c} Scene"]) for c in ("Red", "Green", "Blue", "White")]),
    ("Combo 8 White Out", [
        (8, ["PIX Flash White 4 bars"]),
        (8, ["Discospot White Strobe Scene"]),
        (8, ["PIX Flash White 4 bars", "Discospot White Strobe Scene"]),
        (8, ["PIX Flash White 8 bars", "Discospot White Strobe Scene"]),
    ]),
]


def vc_frame(show, caption, x, y, w, h):
    vc = show.root.find(NS + "VirtualConsole")
    top = vc.find(NS + "Frame")
    for fr in top.findall(NS + "Frame"):
        if fr.get("Caption") == caption:
            top.remove(fr)
    fr = etree.SubElement(top, NS + "Frame", Caption=caption, ID=str(show._vc_next_id()))
    ap = etree.SubElement(fr, NS + "Appearance")
    for k, v in (("FrameStyle", "Sunken"), ("ForegroundColor", "Default"), ("BackgroundColor", "Default"),
                 ("BackgroundImage", "None"), ("Font", "Default")):
        etree.SubElement(ap, NS + k).text = v
    etree.SubElement(fr, NS + "WindowState", Visible="True", X=str(x), Y=str(y), Width=str(w), Height=str(h))
    for k, v in (("AllowChildren", "True"), ("AllowResize", "True"), ("ShowHeader", "True"),
                 ("ShowEnableButton", "False"), ("Collapsed", "False"), ("Disabled", "False")):
        etree.SubElement(fr, NS + k).text = v
    return fr


def vc_button(show, parent, caption, fid, x, y, w=170, h=55):
    b = etree.SubElement(parent, NS + "Button", Caption=caption, ID=str(show._vc_next_id()), Icon="")
    etree.SubElement(b, NS + "WindowState", Visible="True", X=str(x), Y=str(y), Width=str(w), Height=str(h))
    ap = etree.SubElement(b, NS + "Appearance")
    for k, v in (("FrameStyle", "None"), ("ForegroundColor", "Default"), ("BackgroundColor", "Default"),
                 ("BackgroundImage", "None"), ("Font", "Default")):
        etree.SubElement(ap, NS + k).text = v
    etree.SubElement(b, NS + "Function", ID=str(fid))
    etree.SubElement(b, NS + "Action").text = "Toggle"
    etree.SubElement(b, NS + "Intensity", Adjust="False").text = "100"
    return b


def main(path):
    show = Show(path)
    fid = lambda name: show.func_by_name(name).get("ID")

    # drop the retired 2026-12-16 combos (build/retired/50_combos.py) and their looks / unused timers
    ours = {n for n, _ in COMBOS}
    used_timers = {f"Combo timer {b} bars" for _, st in COMBOS for b, _ in st}
    old = [f.get("ID") for f in show._funcs()
           if (f.get("Path") == "Combos" and f.get("Type") == "Script" and f.get("Name") not in ours)
           or (f.get("Path", "").startswith("Combos/Combo ") and f.get("Path")[len("Combos/"):] not in ours)
           or (f.get("Path") == "Combos/Timers" and f.get("Name").startswith("Combo timer ")
               and f.get("Name") not in used_timers)]
    show.remove_functions(old)

    # Discospot Random Color: red / green / blue Scenes in random order, a new color every 4 bars
    rnd = show.add_chaser("Discospot Random Color", [fid(f"Discospot {c} Scene") for c in ("Red", "Green", "Blue")],
                          path="Elements/Discospot/Parts", run_order="Random")
    show.follow_bpm(rnd, SIXTEEN_BEATS)

    tick = show.add_scene("Combo timer tick", {5: {0: 0}}, "Combos/Timers")    # NOOP fixture: a step that lasts
    timers = {}
    for bars in sorted({b for _, steps in COMBOS for b, _ in steps}):
        t = show.add_chaser(f"Combo timer {bars} bars", [tick] * (bars // 4), path="Combos/Timers",
                            run_order="SingleShot")
        show.follow_bpm(t, SIXTEEN_BEATS)
        timers[bars] = t

    combo_ids = {name: show.add_script(name, [], "Combos") for name, _ in COMBOS}   # IDs first: each stops the others
    rows = []
    for row, (name, steps) in enumerate(COMBOS, 1):
        looks = []
        lines = [f"stopfunction:{combo_ids[o]}" for o in combo_ids if o != name]
        lines += [f"// {name}: each step a Collection of elements for N bars of the tapped tempo; repeats", "label:loop"]
        for i, (bars, elements) in enumerate(steps, 1):
            look = show.add_collection(f"{name} Step {i}", [fid(e) for e in elements], f"Combos/{name}")
            looks.append((f"{i}. {bars} bars: " + " + ".join(e.replace("PIX ", "") for e in elements), look))
            t = timers[bars]
            lines += [f"startfunction:{look}", f"startfunction:{t}", f"waitfunctionstart:{t}",
                      f"waitfunctionstop:{t}", f"stopfunction:{look}"]
        lines.append("jump:loop")
        show.add_script(name, lines, "Combos")
        show.assign_pad(1, row, combo_ids[name], WHITE_PAD)
        pad = next(b for b in show.root.iter(NS + "Button")
                   if b.find(NS + "Function") is not None and b.find(NS + "Function").get("ID") == combo_ids[name]
                   and b.find(NS + "Input") is not None)
        pad.set("Caption", name)
        rows.append((name, looks))

    # Volume: a random combo every 5 minutes (chaser steps start the combo scripts; Random order)
    vol = show.add_chaser("Combos Random 5 min", list(combo_ids.values()), duration_ms=SWITCH_MS, path="Combos",
                          run_order="Loop")
    show.func_by_name("Combos Random 5 min").find(NS + "RunOrder").text = "Random"
    b = show.assign_button(VOLUME, vol)
    b.set("Caption", "Volume: random combo")

    # Virtual Console: one row per combo, one button per step (lit while that step runs)
    fr = vc_frame(show, "Combo steps", 10, 1100, 1400, 40 + 65 * len(rows))
    for r, (name, looks) in enumerate(rows):
        vc_button(show, fr, name, combo_ids[name], 10, 30 + 65 * r, w=150)
        for i, (caption, look) in enumerate(looks):
            vc_button(show, fr, caption, look, 170 + 200 * i, 30 + 65 * r, w=190)
    etree.indent(fr, space=" ", level=3)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
