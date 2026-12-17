from qlcws import NS, load
from test_shapes_runs import _by_name

PAN, SEND = "229", "230"   # bottom row buttons 2 and 3, labelled Pan and Send on the APC mini mk2


def test_loopback_universe(built):
    iom = load(built).getroot().find(f"{NS}Engine/{NS}InputOutputMap")
    u = [u for u in iom.findall(NS + "Universe") if u.get("ID") == "1"][0]
    assert u.find(NS + "Input").get("Plugin") == u.find(NS + "Output").get("Plugin") == "Loopback"
    assert u.find(NS + "Input").get("Line") == u.find(NS + "Output").get("Line")


def test_driver_fixture_is_ltp(built):
    eng = load(built).getroot().find(NS + "Engine")
    fx = [f for f in eng.findall(NS + "Fixture") if f.findtext(NS + "Name") == "Palette driver"][0]
    assert fx.findtext(NS + "Universe") == "1" and fx.findtext(NS + "Channels") == "16"
    assert fx.findtext(NS + "ForcedLTP") == ",".join(str(c) for c in range(16))


import pytest


@pytest.mark.parametrize("name,base", [("Palette Primary Random 1 bar", 0), ("Palette Secondary Random 1 bar", 8)])
def test_chaser_changes_one_channel_per_step(built, name, base):
    """LTP channels hold their value, and a loopback input only fires on change: each step flips exactly one
    channel, so exactly one primary preset is clicked per bar (no stray clicks from released channels)."""
    root = load(built).getroot()
    named = _by_name(root)
    funcs = {f.get("ID"): f for f in named.values()}
    ch = named[name]
    steps = [funcs[s.text] for s in ch.findall(NS + "Step")]
    assert len(steps) >= 128
    state = [0] * 8
    order = []
    for lap in range(2):                     # looping must keep working: flips stay valid on the 2nd lap
        for sc in steps:
            fv = sc.findall(NS + "FixtureVal")
            assert len(fv) == 1
            c, v = map(int, fv[0].text.split(","))
            c -= base
            assert 0 <= c < 8
            assert state[c] != v
            state[c] = v
            order.append(c)
    assert all(a != b for a, b in zip(order, order[1:])), "same color twice in a row"
    assert set(order) == set(range(8))
    assert order[:16] != [k % 8 for k in range(16)], "should not be ascending"
    dial = {f.text.strip(): f.get("Duration") for f in root.iter(NS + "SpeedDial") for f in f.findall(NS + "Function")}
    assert dial[ch.get("ID")] == "8"   # 4 beats = 1 bar per step


def test_every_palette_matrix_listens_to_driver(built):
    root = load(built).getroot()
    for m in root.iter(NS + "Matrix"):
        drv = {int(c.find(NS + "Input").get("Channel")): c.findtext(NS + "Type") for c in m.findall(NS + "Control")
               if c.find(NS + "Input").get("Universe") == "1"}
        has2 = any(c.findtext(NS + "Type") == "Color2" for c in m.findall(NS + "Control")
                   if c.find(NS + "Input").get("Universe") == "0")
        want = {k: "Color1" for k in range(8)}
        if has2:
            want.update({8 + k: "Color2" for k in range(8)})
        assert drv == want, m.get("Caption")


@pytest.mark.parametrize("button,name", [(PAN, "Palette Primary Random 1 bar"),
                                         (SEND, "Palette Secondary Random 1 bar")])
def test_button_starts_chaser_and_blinks(built, button, name):
    root = load(built).getroot()
    named = _by_name(root)
    b = [b for b in root.iter(NS + "Button")
         if b.find(NS + "Input") is not None and b.find(NS + "Input").get("Channel") == button][0]
    assert b.find(NS + "Function").get("ID") == named[name].get("ID")
    inp = b.find(NS + "Input")
    assert (inp.get("LowerValue"), inp.get("UpperValue"), inp.get("MonitorValue")) == ("0", "5", "5")


def test_bpm_functions_start_at_120_bpm(built):
    """The speed dial only pushes its time when you tap, so each function's own duration must already match
    its multiplier at 120 BPM (500 ms per beat). Seen on hardware: Pan ran one color per beat before a tap."""
    root = load(built).getroot()
    funcs = {f.get("ID"): f for f in root.find(NS + "Engine").findall(NS + "Function")}
    factor = {4: 0.25, 5: 0.5, 6: 1, 7: 2, 8: 4, 9: 8, 10: 16}
    for f in root.iter(NS + "SpeedDial"):
        for e in f.findall(NS + "Function"):
            fn = funcs[e.text.strip()]
            m = int(e.get("Duration"))
            if fn.get("Name") == "Metronome Lights" or m not in factor:
                continue
            assert fn.find(NS + "Speed").get("Duration") == str(int(500 * factor[m])), fn.get("Name")
