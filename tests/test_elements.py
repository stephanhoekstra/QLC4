import pytest
from qlcws import NS, load
from test_shapes_runs import _pads


def _matrix(root, fid):
    for m in root.find(NS + "VirtualConsole").iter(NS + "Matrix"):
        if m.find(NS + "Function").get("ID") == fid:
            return m


def test_pix_wash_split(built):
    """C4R1: steady wash, bar A primary (C2), bar B secondary (C3); pad named after the element.
    Plain matrices only: QLC+ 4.14.1 renders two-color RGB scripts black."""
    root = load(built).getroot()
    pads, funcs = _pads(root)
    f = pads[(4, 1)]
    assert f.get("Name") == "PIX Wash Split" and f.get("Type") == "Collection"
    parts = [funcs[s.text] for s in f.findall(NS + "Step")]
    assert [p.get("Name") for p in parts][:2] == ["PIX Wash Split A", "PIX Wash Split B"]
    half = parts.pop()      # Stephan 2026-12-18: a quarter of the peak brightness of Fade and Heartbeat
    assert half.get("Type") == "Scene"
    for fv in half.findall(NS + "FixtureVal"):
        vals = fv.text.split(",")
        assert vals[0::2] == [str(h * 6) for h in range(8)] and set(vals[1::2]) == {"64"}
    groups = {g.get("ID"): g for g in root.find(NS + "Engine").findall(NS + "FixtureGroup")}
    for part, fx, pad_col in zip(parts, ("3", "6"), (2, 3)):
        assert part.find(NS + "Algorithm").get("Type") == "Plain"
        assert part.find(NS + "Speed").get("Duration") == "4294967294"
        heads = groups[part.findtext(NS + "FixtureGroup")].findall(NS + "Head")
        assert len(heads) == 8 and {h.get("Fixture") for h in heads} == {fx}
        m = _matrix(root, part.get("ID"))
        pads_ch = {int(c.find(NS + "Input").get("Channel")) for c in m.findall(NS + "Control")
                   if c.find(NS + "Input").get("Universe") == "0"}
        assert pads_ch == {128 + (r - 1) * 8 + pad_col - 1 for r in range(1, 9)}
        assert {c.findtext(NS + "Type") for c in m.findall(NS + "Control")} == {"Color1"}
    vc = root.find(NS + "VirtualConsole")
    assert not [m for m in vc.iter(NS + "Matrix") if m.get("Caption") == "PIX Wash Split"]
    btn = next(b for b in vc.iter(NS + "Button")
               if b.find(NS + "Input") is not None and b.find(NS + "Input").get("Channel") == str(128 + 3))
    assert btn.get("Caption") == "PIX Wash Split"
    assert btn.find(NS + "Input").get("UpperParams") == "14"   # active pad blinks


def test_pix_wash_split_fade(built):
    """C4R2: same split wash; each bar fades up 2 bars, down 2 bars, black 4 bars; bar B 4 bars behind A."""
    root = load(built).getroot()
    pads, funcs = _pads(root)
    f = pads[(4, 2)]
    assert f.get("Type") == "Collection"
    parts = {funcs[s.text].get("Name"): funcs[s.text] for s in f.findall(NS + "Step")}
    assert {"PIX Wash Split A", "PIX Wash Split B"} <= set(parts)
    fade = next(p for p in parts.values() if p.get("Type") == "Chaser")
    sp = fade.find(NS + "Speed")
    assert sp.get("Duration") == sp.get("FadeIn") == "4000"      # 8 beats at 120 BPM
    dial = root.find(".//" + NS + "SpeedDial")
    entry = next(e for e in dial.findall(NS + "Function") if e.text.strip() == fade.get("ID"))
    assert entry.get("Duration") == entry.get("FadeIn") == "9"
    # 4 steps: A up, A down, B up, B down -> each bar black while the other one beats
    levels = []
    for st in fade.findall(NS + "Step"):
        lv = {}
        for fv in funcs[st.text].findall(NS + "FixtureVal"):
            vals = fv.text.split(",")
            assert vals[0::2] == [str(h * 6) for h in range(8)]
            assert len(set(vals[1::2])) == 1
            lv[fv.get("ID")] = vals[1]
        levels.append((lv["3"], lv["6"]))
    assert levels == [("255", "0"), ("0", "0"), ("0", "255"), ("0", "0")]
    btn = next(b for b in root.find(NS + "VirtualConsole").iter(NS + "Button")
               if b.find(NS + "Input") is not None and b.find(NS + "Input").get("Channel") == str(128 + 8 + 3))
    assert btn.get("Caption") == f.get("Name")


def test_pix_wash_split_heartbeat(built):
    """C4R3: bar A bursts and fades twice in bar 1 (2 beats per pulse), bar B the same in bar 2."""
    from test_shapes_runs import _step_channels
    root = load(built).getroot()
    pads, funcs = _pads(root)
    f = pads[(4, 3)]
    assert f.get("Name") == "PIX Wash Split Heartbeat" and f.get("Type") == "Collection"
    parts = {funcs[s.text].get("Name"): funcs[s.text] for s in f.findall(NS + "Step")}
    assert {"PIX Wash Split A", "PIX Wash Split B"} <= set(parts)
    seq = next(p for p in parts.values() if p.get("Type") == "Sequence")
    sp = seq.find(NS + "Speed")
    assert sp.get("Duration") == sp.get("FadeIn") == "125"       # quarter beat at 120 BPM
    steps = [_step_channels(st) for st in seq.findall(NS + "Step")]
    assert len(steps) == 32                                         # 2 bars of quarter beats
    a = [st[("3", 0)] for st in steps]
    b = [st[("6", 0)] for st in steps]
    pulse = a[:8]
    assert pulse[0] == 255 and pulse[-1] == 0 and pulse == sorted(pulse, reverse=True)
    assert a == pulse * 2 + [0] * 16 and b == [0] * 16 + pulse * 2
    for st in steps:                                                # all heads of a bar move together
        for fx in ("3", "6"):
            assert len({st[(fx, h * 6)] for h in range(8)}) == 1


def test_pix_run_primary(built):
    """C5R1: one primary-color pixel with a tail runs left to right over A then B, 2 bars per pass."""
    from test_shapes_runs import _step_channels
    root = load(built).getroot()
    pads, funcs = _pads(root)
    f = pads[(5, 1)]
    assert f.get("Name") == "PIX Run Primary" and f.get("Type") == "Collection"
    parts = [funcs[s.text] for s in f.findall(NS + "Step")]
    color = next(p for p in parts if p.get("Type") == "RGBMatrix")
    assert color.find(NS + "Algorithm").get("Type") == "Plain"
    m = _matrix(root, color.get("ID"))
    pad_ch = {int(c.find(NS + "Input").get("Channel")) for c in m.findall(NS + "Control")
              if c.find(NS + "Input").get("Universe") == "0"}
    assert pad_ch == {128 + (r - 1) * 8 + 1 for r in range(1, 9)}          # C2 only
    seq = next(p for p in parts if p.get("Type") == "Sequence")
    assert seq.find(NS + "Speed").get("Duration") == "250"                 # half beat at 120 BPM
    steps = [_step_channels(st) for st in seq.findall(NS + "Step")]
    assert len(steps) == 16
    for pos, st in enumerate(steps):
        lv = [st[("3" if p < 8 else "6", (p % 8) * 6)] for p in range(16)]
        assert lv[pos] == 255 and max(lv[:pos] + lv[pos + 1:]) < 255
        assert lv[(pos - 1) % 16] > lv[(pos - 2) % 16] > 0                  # tail behind, to the left
        assert sum(1 for v in lv if v) == 3


def _run_levels(root, col, row):
    from test_shapes_runs import _step_channels
    pads, funcs = _pads(root)
    f = pads[(col, row)]
    seq = next(funcs[s.text] for s in f.findall(NS + "Step") if funcs[s.text].get("Type") == "Sequence")
    assert seq.find(NS + "Speed").get("Duration") == "250"
    out = []
    for st in seq.findall(NS + "Step"):
        ch = _step_channels(st)
        out.append([ch[("3" if p < 8 else "6", (p % 8) * 6)] for p in range(16)])
    return f, out


def test_pix_run_primary_reverse(built):
    root = load(built).getroot()
    f, steps = _run_levels(root, 5, 2)
    assert f.get("Name") == "PIX Run Primary Reverse"
    heads = [lv.index(255) for lv in steps]
    assert heads == list(range(15, -1, -1))
    for pos, lv in zip(heads, steps):
        assert lv[(pos + 1) % 16] > lv[(pos + 2) % 16] > 0 and sum(1 for v in lv if v) == 3   # tail to the right


def test_pix_run_primary_per_bar(built):
    root = load(built).getroot()
    f, steps = _run_levels(root, 5, 3)
    assert f.get("Name") == "PIX Run Primary Per Bar"
    assert len(steps) == 8
    for pos, lv in enumerate(steps):
        for bar in (lv[:8], lv[8:]):
            assert bar[pos] == 255 and bar[(pos - 1) % 8] > bar[(pos - 2) % 8] > 0
            assert sum(1 for v in bar if v) == 3


def test_pix_wash_split_full(built):
    root = load(built).getroot()
    pads, funcs = _pads(root)
    f = pads[(4, 4)]
    assert f.get("Name") == "PIX Wash Split Full" and f.get("Type") == "Collection"
    parts = [funcs[s.text] for s in f.findall(NS + "Step")]
    assert [p.get("Name") for p in parts][:2] == ["PIX Wash Split A", "PIX Wash Split B"]
    for fv in parts[2].findall(NS + "FixtureVal"):
        assert set(fv.text.split(",")[1::2]) == {"255"}


@pytest.mark.parametrize("row,bars", [(1, 16), (2, 8), (3, 4)])
def test_pix_flash_white(built, row, bars):
    """C6R1-3: white flash (RGB 255, no palette) with a fade-out tail, once every 16 / 8 / 4 bars."""
    root = load(built).getroot()
    pads, funcs = _pads(root)
    f = pads[(6, row)]
    assert f.get("Name") == f"PIX Flash White {bars} bars"
    ch = funcs[f.find(NS + "Step").text]
    steps = ch.findall(NS + "Step")
    assert len(steps) == bars * 4 and len({s.text for s in steps[1:]}) == 1
    assert ch.find(NS + "SpeedModes").get("FadeOut") == "PerStep" and int(steps[0].get("FadeOut")) > 0
    assert ch.find(NS + "Speed").get("Duration") == "500"
    white, rest = funcs[steps[0].text], funcs[steps[1].text]
    for scene, v in ((white, "255"), (rest, "0")):
        for fv in scene.findall(NS + "FixtureVal"):
            vals = fv.text.split(",")
            assert sorted(int(c) for c in vals[0::2]) == sorted(h * 6 + o for h in range(8) for o in (2, 3, 4))
            assert set(vals[1::2]) == {v}
    assert not [m for m in root.iter(NS + "Matrix") if m.find(NS + "Function").get("ID") in (white.get("ID"), ch.get("ID"))]


@pytest.mark.parametrize("row,bars", [(1, 16), (2, 8), (3, 4)])
def test_pix_streak_white(built, row, bars):
    """C7R1-3: fast white pixel sweep (RGB only, fixed clock) fired once every 16 / 8 / 4 bars by a tapped chaser."""
    from test_shapes_runs import _step_channels
    root = load(built).getroot()
    pads, funcs = _pads(root)
    f = pads[(7, row)]
    assert f.get("Name") == f"PIX Streak White {bars} bars"
    ch = funcs[f.find(NS + "Step").text]
    steps = ch.findall(NS + "Step")
    assert len(steps) == bars * 4 and ch.find(NS + "Speed").get("Duration") == "500"
    sweep = funcs[steps[0].text]
    assert sweep.get("Type") == "Sequence" and sweep.findtext(NS + "RunOrder") == "SingleShot"
    assert int(sweep.find(NS + "Speed").get("Duration")) * len(sweep.findall(NS + "Step")) < 500
    heads = []
    for st in sweep.findall(NS + "Step"):
        c = _step_channels(st)
        lv = [c[("3" if p < 8 else "6", (p % 8) * 6 + 2)] for p in range(16)]
        for p in range(16):                                       # white: R = G = B, dimmers untouched
            fx = "3" if p < 8 else "6"
            assert c[(fx, (p % 8) * 6 + 3)] == c[(fx, (p % 8) * 6 + 4)] == lv[p]
            assert (fx, (p % 8) * 6) not in c
        heads.append(lv.index(255) if 255 in lv else None)
    assert heads[:16] == list(range(16)) and set(heads[16:]) == {None}


@pytest.mark.parametrize("row,which,col", [(4, "Primary", 2), (5, "Secondary", 3)])
def test_pix_flash_buildup(built, row, which, col):
    """C6R4: primary-color flashes with shrinking gaps 16, 12, 8, 6, 4, 3, 2, 1, 1/2 bars, then over."""
    root = load(built).getroot()
    pads, funcs = _pads(root)
    f = pads[(6, row)]
    assert f.get("Name") == f"PIX Flash {which} Build-up"
    ch = funcs[f.find(NS + "Step").text]
    assert ch.find(NS + "Speed").get("Duration") == "500"                 # one beat per step
    steps = ch.findall(NS + "Step")
    color = funcs[steps[0].text]
    assert color.get("Type") == "RGBMatrix" and color.find(NS + "Algorithm").get("Type") == "Plain"
    flashes = [i for i, st in enumerate(steps) if st.text == color.get("ID")]
    gaps = [b - a for a, b in zip(flashes, flashes[1:])]
    assert gaps == [64, 48, 32, 24, 16, 12, 8, 4] and len(steps) - flashes[-1] == 2   # half bar, then loop
    assert all(int(steps[i].get("FadeOut")) > 0 for i in flashes)
    m = _matrix(root, color.get("ID"))
    assert {int(c.find(NS + "Input").get("Channel")) for c in m.findall(NS + "Control")
            if c.find(NS + "Input").get("Universe") == "0"} == {128 + (r - 1) * 8 + col - 1 for r in range(1, 9)}


def test_pix_random_pixels(built):
    """C5R4: every beat one random pixel turns primary, secondary or off, as long as it runs (custom API-2 script)."""
    import os
    root = load(built).getroot()
    pads, funcs = _pads(root)
    f = pads[(5, 4)]
    assert f.get("Name") == "PIX Random Pixels"
    m = funcs[f.find(NS + "Step").text]
    assert m.find(NS + "Algorithm").text == "APC Random pixels"
    assert m.find(NS + "Speed").get("Duration") == "500"
    w = _matrix(root, m.get("ID"))
    types = {(int(c.find(NS + "Input").get("Channel")) - 128) % 8 + 1: c.findtext(NS + "Type")
             for c in w.findall(NS + "Control") if c.find(NS + "Input").get("Universe") == "0"}
    assert types == {2: "Color1", 3: "Color2"}
    js = open(os.path.join(os.path.dirname(__file__), "..", "_RGBScripts", "apcrandompixels.js")).read()
    assert 'algo.name = "APC Random pixels"' in js and "algo.apiVersion = 2" in js and "rgbMapSetColors" not in js.split("*/", 1)[1]
    names = {x.get("Name") for x in funcs.values()}
    assert not any(n.startswith("PIX Fill Random") for n in names)


@pytest.mark.parametrize("i,name,chan", [(0, "White", 4), (1, "Red", 1), (2, "Green", 2), (3, "Blue", 3)])
@pytest.mark.parametrize("strobe", [False, True])
def test_discospot(built, i, name, chan, strobe):
    """C8R1-4 steady, C8R5-8 strobe; starting one stops the PIX washes and all of C5, not flashes or streaks."""
    from qlcws import script_lines
    root = load(built).getroot()
    pads, funcs = _pads(root)
    f = pads[(8, (5 if strobe else 1) + i)]
    assert f.get("Name") == f"Discospot {name}" + (" Strobe" if strobe else "")
    parts = [funcs[s.text] for s in f.findall(NS + "Step")]
    scene = next(p for p in parts if p.get("Type") == "Scene")
    fv = scene.find(NS + "FixtureVal")
    assert fv.get("ID") == "0"
    vals = dict(zip(*[iter(int(v) for v in fv.text.split(","))] * 2))
    assert vals[0] == 255 and vals[chan] == 255 and (vals[5] >= 16) == strobe
    assert not any(vals.get(c) for c in (1, 2, 3, 4) if c != chan)
    script = next(p for p in parts if p.get("Type") == "Script")
    stopped = {funcs[l.split(":")[1]].get("Name") for l in script_lines(script) if l.startswith("stopfunction")}
    spots = {f"Discospot {c}" + s for c in ("White", "Red", "Green", "Blue") for s in ("", " Strobe")}
    assert stopped & spots == spots - {f.get("Name")}                       # one spot pad at a time
    stopped -= spots
    assert stopped == {"PIX Wash Split", "PIX Wash Split Fade", "PIX Wash Split Heartbeat", "PIX Wash Split Full",
                       "PIX Wash Primary 20%", "PIX Wash Secondary 20%",
                       "PIX Random Pixels", "PIX Run Primary", "PIX Run Primary Reverse", "PIX Run Primary Per Bar",
                       "PIX Rainbow"}


def test_other_pads_still_clear(built):
    pads, _ = _pads(load(built).getroot())
    for col in (1, 4, 5, 6, 7, 8):
        for row in range(1, 9):
            if col not in (1, 8) and (col, row) not in ((4, 1), (4, 2), (4, 3), (4, 4), (4, 5), (4, 6), (5, 1), (5, 2), (5, 3), (5, 4), (5, 5), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5), (7, 1), (7, 2), (7, 3)):
                assert pads[(col, row)].get("Path") == "APC grid/Empty pads", (col, row)


def test_palette_widgets_visible(built):
    """Every Animation widget sits inside the Palette engine frame, none on top of another."""
    root = load(built).getroot()
    fr = next(f for f in root.find(NS + "VirtualConsole").iter(NS + "Frame") if f.get("Caption") == "Palette engine")
    h = int(fr.find(NS + "WindowState").get("Height"))
    spots = set()
    for m in fr.findall(NS + "Matrix"):
        ws = m.find(NS + "WindowState")
        x, y = int(ws.get("X")), int(ws.get("Y"))
        assert y + int(ws.get("Height")) <= h, m.get("Caption")
        assert (x, y) not in spots, m.get("Caption")
        spots.add((x, y))


@pytest.mark.parametrize("row,which,slot", [(5, "Primary", 0), (6, "Secondary", 1)])
def test_pix_wash_20(built, row, which, slot):
    """C4R5/R6: both bars at 20% in the primary / secondary palette color."""
    root = load(built).getroot()
    pads, funcs = _pads(root)
    f = pads[(4, row)]
    assert f.get("Name") == f"PIX Wash {which} 20%" and f.get("Type") == "Collection"
    mx, dim = [funcs[s.text] for s in f.findall(NS + "Step")]
    assert mx.get("Type") == "RGBMatrix" and dim.get("Type") == "Scene"
    for fv in dim.findall(NS + "FixtureVal"):
        assert set(fv.text.split(",")[1::2]) == {"51"}


def test_pix_rainbow(built):
    """C5R5: stock Gradient script, Rainbow preset, a quarter beat per step, no palette widget."""
    root = load(built).getroot()
    pads, funcs = _pads(root)
    f = pads[(5, 5)]
    assert f.get("Name") == "PIX Rainbow"
    m = funcs[f.find(NS + "Step").text]
    assert m.find(NS + "Algorithm").text == "Gradient" and not m.findall(NS + "Color")
    props = {p.get("Name"): p.get("Value") for p in m.findall(NS + "Property")}
    assert props["presetIndex"] == "Rainbow" and props["orientation"] == "Horizontal"
    dial = {x.text.strip(): x.get("Duration") for x in root.iter(NS + "SpeedDial") for x in x.findall(NS + "Function")}
    assert dial[m.get("ID")] == "4"
    assert _matrix(root, m.get("ID")) is None
