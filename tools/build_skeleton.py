"""One-shot: turn the old show into the empty APC grid skeleton (spec phase 1).

Usage: python tools/build_skeleton.py Hidden-Workspace.qxw
"""
import sys, os, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lxml import etree
from qlcws import NS, load, save, tag, pad_channel, stop_channel, set_script_lines

KEEP_FUNCS = {"13", "14", "15", "16", "17", "140", "388", "389", "390"}
PAD = 60
GAP = 5
WHITE, RED = "6", "10"         # APC mk2 color table values (QLC+ halves them to MIDI velocity)
DIM, FULL = "1", "6"           # MIDI channel offsets: 25% and 100% brightness


def E(parent, name, text=None, **attrs):
    e = etree.SubElement(parent, NS + name, {k: str(v) for k, v in attrs.items()})
    if text is not None:
        e.text = str(text)
    return e


def appearance(parent, frame_style="None", bg="Default"):
    a = E(parent, "Appearance")
    E(a, "FrameStyle", frame_style); E(a, "ForegroundColor", "Default")
    E(a, "BackgroundColor", bg); E(a, "BackgroundImage", "None"); E(a, "Font", "Default")


def button(parent, wid, caption, x, y, channel, color, func_id=None):
    b = E(parent, "Button", Caption=caption, ID=wid, Icon="")
    E(b, "WindowState", Visible="True", X=x, Y=y, Width=PAD, Height=PAD)
    appearance(b)
    if func_id is not None:
        E(b, "Function", ID=func_id)
    E(b, "Action", "Toggle")
    E(b, "Intensity", "100", Adjust="False")
    E(b, "Input", Universe="0", Channel=channel, LowerValue=color, UpperValue=color,
      MonitorValue=color, LowerParams=DIM, UpperParams=FULL, MonitorParams=FULL)
    return b


def main(path):
    tree = load(path); root = tree.getroot()
    eng = root.find(NS + "Engine")
    # functions
    for f in eng.findall(NS + "Function"):
        if f.get("ID") not in KEEP_FUNCS:
            eng.remove(f)
    for g in eng.findall(NS + "FixtureGroup"):
        if g.findtext(NS + "Name") == "Techno Derbies":
            eng.remove(g)
    next_fid = max(int(f.get("ID")) for f in eng.findall(NS + "Function")) + 1
    anchor = eng.findall(NS + "Function")[-1]
    stop_ids = {}
    for col in range(1, 9):
        f = etree.Element(NS + "Function", ID=str(next_fid), Type="Script", Name=f"Stop column {col}", Path="APC grid")
        E(f, "Speed", FadeIn="0", FadeOut="0", Duration="0")
        E(f, "Direction", "Forward"); E(f, "RunOrder", "SingleShot")
        set_script_lines(f, [f"// Stops every pad function in column {col}. Kept in sync by tools/sync_stop_scripts.py"])
        anchor.addnext(f); anchor = f
        stop_ids[col] = str(next_fid); next_fid += 1
    # virtual console
    vc = root.find(NS + "VirtualConsole")
    top = vc.find(NS + "Frame")
    all_ids = [int(w.get("ID")) for w in vc.iter() if w.get("ID") and tag(w) in
               ("Frame", "SoloFrame", "Button", "Slider", "SpeedDial", "CueList")]
    next_wid = max(all_ids) + 1
    for fr in top.findall(NS + "Frame"):
        if fr.get("Caption") == "AKAI APC":
            for c in list(fr):
                if tag(c) in ("Frame", "SoloFrame", "Button", "Slider", "CueList", "Shortcut") and not (
                        tag(c) == "SoloFrame" and c.get("Caption") == "Metronome"):
                    fr.remove(c)
            mp = fr.find(NS + "Multipage")
            if mp is not None:
                fr.remove(mp)
            pl = fr.find(NS + "PagesLoop")
            if pl is not None:
                fr.remove(pl)
            apc = fr
        elif fr.get("Caption") == "Virtual Buttons":
            for c in list(fr):
                if tag(c) in ("Frame", "SoloFrame", "Button", "Slider", "CueList"):
                    fr.remove(c)
                if tag(c) == "SpeedDial":
                    for fn in c.findall(NS + "Function"):
                        if fn.text.strip() not in KEEP_FUNCS:
                            c.remove(fn)
                    av = c.find(NS + "AbsoluteValue")
                    if av is not None:
                        for i in av.findall(NS + "Input"):
                            av.remove(i)   # fader 9 stays the grand master
    # grid frame
    grid = E(apc, "Frame", Caption="APC grid", ID=next_wid); next_wid += 1
    appearance(grid, "Sunken", "4278190080")
    w = 8 * (PAD + GAP) + GAP; h = 30 + 9 * (PAD + GAP) + GAP
    E(grid, "WindowState", Visible="True", X="10", Y="40", Width=w, Height=h)
    for k, v in (("AllowChildren", "True"), ("AllowResize", "True"), ("ShowHeader", "True"),
                 ("ShowEnableButton", "False"), ("Collapsed", "False"), ("Disabled", "False")):
        E(grid, k, v)
    for row in range(8, 0, -1):
        for col in range(1, 9):
            x = GAP + (col - 1) * (PAD + GAP); y = 30 + (8 - row) * (PAD + GAP)
            button(grid, next_wid, f"C{col}R{row}", x, y, pad_channel(col, row), WHITE); next_wid += 1
    for col in range(1, 9):
        x = GAP + (col - 1) * (PAD + GAP); y = 30 + 8 * (PAD + GAP)
        button(grid, next_wid, f"Stop {col}", x, y, stop_channel(col), RED, stop_ids[col]); next_wid += 1
    # move metronome next to the grid
    for sf in apc.findall(NS + "SoloFrame"):
        if sf.get("Caption") == "Metronome":
            ws = sf.find(NS + "WindowState"); ws.set("X", str(10 + w + 10)); ws.set("Y", "40")
    etree.indent(grid, space=" ", level=3)
    grid.tail = "\n   "
    for f in eng.findall(NS + "Function"):
        if f.get("Type") == "Script":
            etree.indent(f, space=" ", level=2); f.tail = "\n  "
    save(tree, path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
