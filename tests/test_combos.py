import pytest
from qlcws import NS, load, script_lines
from test_shapes_runs import _pads


def _funcs(root):
    return {f.get("ID"): f for f in root.find(NS + "Engine").findall(NS + "Function")}


def test_combo_1_calm(built):
    """C1R1: 16-bar steps Wash Split, Split Fade, Wash Split, Split Fade; repeats."""
    root = load(built).getroot()
    pads, funcs = _pads(root)
    c = pads[(1, 1)]
    assert c.get("Name") == "Combo 1 Calm" and c.get("Type") == "Script"
    lines = script_lines(c)
    starts = [funcs[l.split(":")[1]] for l in lines if l.startswith("startfunction")]
    looks = [f for f in starts if f.get("Type") == "Collection"]
    timers = [f for f in starts if f.get("Type") == "Chaser"]
    assert [[funcs[s.text].get("Name") for s in l.findall(NS + "Step")] for l in looks] == [
        ["PIX Wash Split"], ["PIX Wash Split Fade"], ["PIX Wash Split"],
        ["PIX Wash Split Fade"]]
    assert {t.get("Name") for t in timers} == {"Combo timer 16 bars"}
    t = timers[0]
    assert len(t.findall(NS + "Step")) == 4 and t.findtext(NS + "RunOrder") == "SingleShot"
    dial = {f.text.strip(): f.get("Duration") for f in root.iter(NS + "SpeedDial") for f in f.findall(NS + "Function")}
    assert dial[t.get("ID")] == "10"                                       # 16 beats per tick
    assert lines[-1] == "jump:loop" and "label:loop" in lines


def test_combos_exclusive_and_volume(built):
    root = load(built).getroot()
    funcs = _funcs(root)
    combos = [f for f in funcs.values() if f.get("Type") == "Script" and f.get("Path") == "Combos"]
    for c in combos:
        stops = {l.split(":")[1] for l in script_lines(c) if l.startswith("stopfunction")}
        assert {o.get("ID") for o in combos if o is not c} <= stops
    btn = next(b for b in root.iter(NS + "Button")
               if b.find(NS + "Input") is not None and b.find(NS + "Input").get("Channel") == "228")
    vol = funcs[btn.find(NS + "Function").get("ID")]
    assert vol.get("Type") == "Chaser" and vol.findtext(NS + "RunOrder") == "Random"
    assert vol.find(NS + "Speed").get("Duration") == str(5 * 60 * 1000)
    assert {s.text for s in vol.findall(NS + "Step")} == {c.get("ID") for c in combos}


def test_combo_steps_frame(built):
    """Virtual Console frame with one button per combo step, so the running step is visible."""
    root = load(built).getroot()
    funcs = _funcs(root)
    fr = next(f for f in root.iter(NS + "Frame") if f.get("Caption") == "Combo steps")
    shown = {b.find(NS + "Function").get("ID") for b in fr.findall(NS + "Button")}
    steps = {f.get("ID") for f in funcs.values() if f.get("Path", "").startswith("Combos/Combo ")
             and f.get("Type") == "Collection"}
    assert steps and steps <= shown


def test_no_streak_with_wash(built):
    """Stephan 2026-12-18: PIX Streak White does not combine well with washes."""
    root = load(built).getroot()
    funcs = _funcs(root)
    for f in funcs.values():
        if f.get("Path", "").startswith("Combos/Combo ") and f.get("Type") == "Collection":
            names = [funcs[s.text].get("Name") for s in f.findall(NS + "Step")]
            assert not (any("Streak" in n for n in names) and any("Wash" in n for n in names)), f.get("Name")


def test_combo_2_warm(built):
    """C1R2: Split Fade, Split Heartbeat, Run Primary, solo Discospot white; 16 bars each, repeats."""
    root = load(built).getroot()
    pads, funcs = _pads(root)
    c = pads[(1, 2)]
    assert c.get("Name") == "Combo 2 Warm" and c.get("Type") == "Script"
    lines = script_lines(c)
    starts = [funcs[l.split(":")[1]] for l in lines if l.startswith("startfunction")]
    looks = [f for f in starts if f.get("Type") == "Collection"]
    assert [[funcs[s.text].get("Name") for s in l.findall(NS + "Step")] for l in looks] == [
        ["PIX Wash Split Fade"], ["PIX Wash Split Heartbeat"], ["PIX Run Primary"],
        ["Discospot White Scene"]]
    assert {f.get("Name") for f in starts if f.get("Type") == "Chaser"} == {"Combo timer 16 bars"}
    assert lines[-1] == "jump:loop"


def test_no_discospot_with_wash(built):
    """Stephan 2026-12-18: never combine a Discospot with a wash in a combo step."""
    root = load(built).getroot()
    funcs = _funcs(root)
    for f in funcs.values():
        if f.get("Path", "").startswith("Combos/Combo ") and f.get("Type") == "Collection":
            names = [funcs[s.text].get("Name") for s in f.findall(NS + "Step")]
            assert not (any("Discospot" in n for n in names) and any("Wash" in n for n in names)), f.get("Name")


def test_combo_3(built):
    """C1R3: Split Heartbeat, Random Pixels, Split Heartbeat, Random Pixels; 16 bars each, repeats."""
    root = load(built).getroot()
    pads, funcs = _pads(root)
    c = pads[(1, 3)]
    assert c.get("Name") == "Combo 3 Pulse" and c.get("Type") == "Script"
    lines = script_lines(c)
    starts = [funcs[l.split(":")[1]] for l in lines if l.startswith("startfunction")]
    looks = [f for f in starts if f.get("Type") == "Collection"]
    assert [[funcs[s.text].get("Name") for s in l.findall(NS + "Step")] for l in looks] == [
        ["PIX Wash Split Heartbeat"], ["PIX Random Pixels"], ["PIX Wash Split Heartbeat"], ["PIX Random Pixels"]]
    assert lines[-1] == "jump:loop"


def test_combo_4_discospot(built):
    """C1R4: random color spot, white strobe spot, random color spot, random color spot."""
    root = load(built).getroot()
    pads, funcs = _pads(root)
    c = pads[(1, 4)]
    assert c.get("Name") == "Combo 4 Discospot" and c.get("Type") == "Script"
    lines = script_lines(c)
    starts = [funcs[l.split(":")[1]] for l in lines if l.startswith("startfunction")]
    looks = [f for f in starts if f.get("Type") == "Collection"]
    assert [[funcs[s.text].get("Name") for s in l.findall(NS + "Step")] for l in looks] == [
        ["Discospot Random Color"], ["Discospot White Strobe Scene"],
        ["Discospot Random Color"], ["Discospot Random Color"]]
    rnd = next(f for f in funcs.values() if f.get("Name") == "Discospot Random Color")
    assert rnd.get("Type") == "Chaser" and rnd.findtext(NS + "RunOrder") == "Random"
    assert [funcs[s.text].get("Name") for s in rnd.findall(NS + "Step")] == [
        "Discospot Red Scene", "Discospot Green Scene", "Discospot Blue Scene"]
    dial = {f.text.strip(): f.get("Duration") for f in root.iter(NS + "SpeedDial") for f in f.findall(NS + "Function")}
    assert dial[rnd.get("ID")] == "10"                                     # new color every 4 bars


def test_combo_5_streaks(built):
    """C1R5: wilder streaks (8 and 4 bars), no washes."""
    root = load(built).getroot()
    pads, funcs = _pads(root)
    c = pads[(1, 5)]
    assert c.get("Name") == "Combo 5 Streaks" and c.get("Type") == "Script"
    lines = script_lines(c)
    starts = [funcs[l.split(":")[1]] for l in lines if l.startswith("startfunction")]
    looks = [f for f in starts if f.get("Type") == "Collection"]
    assert [[funcs[s.text].get("Name") for s in l.findall(NS + "Step")] for l in looks] == [
        ["PIX Streak White 8 bars"], ["PIX Random Pixels", "PIX Streak White 8 bars"],
        ["PIX Streak White 4 bars"], ["PIX Random Pixels", "PIX Streak White 4 bars"]]


def test_combo_6_low_wash(built):
    root = load(built).getroot()
    pads, funcs = _pads(root)
    c = pads[(1, 6)]
    assert c.get("Name") == "Combo 6 Low Wash"
    starts = [funcs[l.split(":")[1]] for l in script_lines(c) if l.startswith("startfunction")]
    assert [[funcs[s.text].get("Name") for s in l.findall(NS + "Step")] for l in starts if l.get("Type") == "Collection"] == [
        ["PIX Wash Primary 20%"], ["PIX Wash Secondary 20%"]]


def test_combo_7_spot_colors(built):
    root = load(built).getroot()
    pads, funcs = _pads(root)
    c = pads[(1, 7)]
    assert c.get("Name") == "Combo 7 Spot Colors"
    starts = [funcs[l.split(":")[1]] for l in script_lines(c) if l.startswith("startfunction")]
    assert [[funcs[s.text].get("Name") for s in l.findall(NS + "Step")] for l in starts if l.get("Type") == "Collection"] == [
        ["Discospot Red Scene"], ["Discospot Green Scene"], ["Discospot Blue Scene"], ["Discospot White Scene"]]
    assert {f.get("Name") for f in starts if f.get("Type") == "Chaser"} == {"Combo timer 8 bars"}


def test_combo_8_white_out(built):
    root = load(built).getroot()
    pads, funcs = _pads(root)
    c = pads[(1, 8)]
    assert c.get("Name") == "Combo 8 White Out"
    starts = [funcs[l.split(":")[1]] for l in script_lines(c) if l.startswith("startfunction")]
    assert [[funcs[s.text].get("Name") for s in l.findall(NS + "Step")] for l in starts if l.get("Type") == "Collection"] == [
        ["PIX Flash White 4 bars"], ["Discospot White Strobe Scene"],
        ["PIX Flash White 4 bars", "Discospot White Strobe Scene"],
        ["PIX Flash White 8 bars", "Discospot White Strobe Scene"]]
