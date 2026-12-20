import pytest
from qlcws import NS, load, script_lines, pad_channel
from test_shapes_runs import _by_name

PAN, SEND = "229", "230"   # bottom row buttons 2 and 3, labelled Pan and Send on the APC mini mk2
MONO, COMP = "Palette Mono Random 6 min", "Palette Complementary Random 6 min"
COMPLEMENT = {0: 4, 1: 5, 2: 6, 3: 7, 4: 0, 5: 1, 6: 2, 7: 3}   # red-cyan, orange-blue, yellow-purple, green-magenta


def _root(built):
    return load(built).getroot()


def test_loopback_universe(built):
    iom = _root(built).find(f"{NS}Engine/{NS}InputOutputMap")
    u = [u for u in iom.findall(NS + "Universe") if u.get("ID") == "1"][0]
    assert u.find(NS + "Input").get("Plugin") == u.find(NS + "Output").get("Plugin") == "Loopback"


def test_driver_fixture_is_ltp(built):
    eng = _root(built).find(NS + "Engine")
    fx = [f for f in eng.findall(NS + "Fixture") if f.findtext(NS + "Name") == "Palette driver"][0]
    assert fx.findtext(NS + "Universe") == "1" and fx.findtext(NS + "Channels") == "32"
    assert fx.findtext(NS + "ForcedLTP") == ",".join(str(c) for c in range(32))


def _sequence(built, name):
    """[(primary color, secondary color)] per step, from the driver channels each step changes."""
    root = _root(built)
    named = _by_name(root)
    funcs = {f.get("ID"): f for f in named.values()}
    out, last = [], {}
    for st in named[name].findall(NS + "Step"):
        fv = funcs[st.text].findall(NS + "FixtureVal")
        assert len(fv) == 1
        v = fv[0].text.split(",")
        pairs = {int(c): int(x) for c, x in zip(v[::2], v[1::2])}
        assert len(pairs) == 2
        for c, x in pairs.items():
            assert x > 0 and last.get(c) != x     # every step really changes its channels
            last[c] = x
        out.append(tuple(sorted(pairs)))
    return out


def _values_unique_per_channel(built, name):
    root = _root(built)
    named = _by_name(root)
    funcs = {f.get("ID"): f for f in named.values()}
    seen = {}
    for st in named[name].findall(NS + "Step"):
        v = funcs[st.text].find(NS + "FixtureVal").text.split(",")
        for c, x in zip(v[::2], v[1::2]):
            assert x not in seen.setdefault(c, set()), "a restart could land on the same value and not fire"
            seen[c].add(x)


def test_mono_sequence(built):
    seq = _sequence(built, MONO)
    assert len(seq) >= 90
    prims = []
    for a, b in seq:
        assert 0 <= a < 8 and b == a + 8      # Color1 k and Color2 k
        prims.append(a)
    assert all(x != y for x, y in zip(prims, prims[1:] + prims[:1]))
    _values_unique_per_channel(built, MONO)


def test_complementary_sequence(built):
    seq = _sequence(built, COMP)
    assert len(seq) >= 90
    prims = []
    for a, b in seq:
        assert 16 <= a < 24 and b == 24 + COMPLEMENT[a - 16]
        prims.append(a)
    assert all(x != y for x, y in zip(prims, prims[1:] + prims[:1]))
    _values_unique_per_channel(built, COMP)


def test_matrix_driver_presets(built):
    """Driver channels mirror the pad columns a widget follows: C2 -> ch 0-7 and 16-23, C3 -> ch 8-15 and 24-31,
    with the same color slot and the same colors as the pads."""
    c2 = {str(pad_channel(2, r)) for r in range(1, 9)}
    for m in _root(built).iter(NS + "Matrix"):
        ctl = [(c.find(NS + "Input"), c.findtext(NS + "Type"), c.findtext(NS + "Color")) for c in m.findall(NS + "Control")]
        pad_type = {(2 if i.get("Channel") in c2 else 3): t for i, t, _ in ctl if i.get("Universe") == "0"}
        drv = {int(i.get("Channel")): (t, col) for i, t, col in ctl if i.get("Universe") == "1"}
        want = {}
        for col, t in pad_type.items():
            off = 0 if col == 2 else 8
            want.update({off + k: t for k in range(8)}); want.update({16 + off + k: t for k in range(8)})
        assert {ch: t for ch, (t, _) in drv.items()} == want, m.get("Caption")
        for k in range(8):
            for off in (0, 8):
                if off + k in drv:
                    assert drv[off + k][1] == drv[16 + off + k][1]


@pytest.mark.parametrize("button,chaser,other", [(PAN, MONO, SEND), (SEND, COMP, PAN)])
def test_buttons_exclusive_and_blink(built, button, chaser, other):
    root = _root(built)
    named = _by_name(root)
    funcs = {f.get("ID"): f for f in named.values()}
    btn = {b.find(NS + "Input").get("Channel"): b for b in root.iter(NS + "Button") if b.find(NS + "Input") is not None}
    coll = funcs[btn[button].find(NS + "Function").get("ID")]
    other_coll = btn[other].find(NS + "Function").get("ID")
    assert coll.get("Type") == "Collection"
    members = [funcs[s.text] for s in coll.findall(NS + "Step")]
    assert named[chaser] in members
    stopper = [m for m in members if m.get("Type") == "Script"][0]
    assert f"stopfunction:{other_coll}" in script_lines(stopper)
    inp = btn[button].find(NS + "Input")
    assert (inp.get("LowerValue"), inp.get("UpperValue"), inp.get("MonitorValue")) == ("0", "5", "5")
    dial = {f.text.strip(): f.get("Duration") for d in root.iter(NS + "SpeedDial") for f in d.findall(NS + "Function")}
    assert named[chaser].get("ID") not in dial                         # fixed time, not the tap tempo
    assert named[chaser].find(NS + "Speed").get("Duration") == str(6 * 60 * 1000)   # Stephan 2026-12-18


def test_bpm_functions_start_at_120_bpm(built):
    """The speed dial only pushes its time when you tap, so each function's own duration must already match
    its multiplier at 120 BPM (500 ms per beat). Seen on hardware: Pan ran one color per beat before a tap."""
    root = _root(built)
    funcs = {f.get("ID"): f for f in root.find(NS + "Engine").findall(NS + "Function")}
    factor = {4: 0.25, 5: 0.5, 6: 1, 7: 2, 8: 4, 9: 8, 10: 16}
    for d in root.iter(NS + "SpeedDial"):
        for e in d.findall(NS + "Function"):
            fn = funcs[e.text.strip()]
            m = int(e.get("Duration"))
            if fn.get("Name") == "Metronome Lights" or m not in factor:
                continue
            assert fn.find(NS + "Speed").get("Duration") == str(int(500 * factor[m])), fn.get("Name")
