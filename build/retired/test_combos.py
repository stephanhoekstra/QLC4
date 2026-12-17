from qlcws import NS, load, script_lines
from test_shapes_runs import _pads, _by_name

COMBOS = ["Combo 1 Washes", "Combo 2 Calm colors", "Combo 3 Slow shapes", "Combo 4 Runs",
          "Combo 5 Shapes and mirrors", "Combo 6 Fast runs", "Combo 7 Flashes", "Combo 8 Contrast"]
TIMERS = {f"Combo timer {b} bars": b // 4 for b in (4, 8, 16, 32, 64)}
FLASHY_DISCO = {"Discospot Flash White Half beat", "Discospot Flash Palette color Half beat",
                "Discospot Flash White-palette Half beat", "Discospot Hardware strobe White",
                "Discospot Strobe burst White 1 bar in 4"}


def _members(f, funcs):
    """All functions inside a collection, recursively."""
    out = []
    for s in f.findall(NS + "Step"):
        m = funcs[s.text]
        out.append(m)
        if m.get("Type") == "Collection":
            out += _members(m, funcs)
    return out


def _looks(script, funcs):
    """[(look collection, timer name)] in play order."""
    lines = script_lines(script)
    out = []
    for i, ln in enumerate(lines):
        if ln.startswith("startfunction:") and funcs[ln.split(":")[1]].get("Name", "").startswith("Combo timer"):
            look = funcs[lines[i - 1].split(":")[1]]
            out.append((look, funcs[ln.split(":")[1]].get("Name")))
    return out


def test_combo_pads(built):
    root = load(built).getroot()
    pads, _ = _pads(root)
    for row, name in enumerate(COMBOS, 1):
        assert pads[(1, row)].get("Name") == name and pads[(1, row)].get("Type") == "Script"
    for col in range(4, 9):
        for row in range(1, 9):
            assert pads[(col, row)].get("Path") == "APC grid/Empty pads", (col, row)


def test_timers_follow_tap_at_4_bars_per_step(built):
    root = load(built).getroot()
    named = _by_name(root)
    dial = {fn.text.strip(): fn.get("Duration") for fn in root.iter(NS + "SpeedDial") for fn in fn.findall(NS + "Function")}
    for name, steps in TIMERS.items():
        t = named[name]
        assert t.get("Type") == "Chaser" and t.findtext(NS + "RunOrder") == "SingleShot"
        assert len(t.findall(NS + "Step")) == steps
        assert dial[t.get("ID")] == "10"          # 16 beats per step


def test_combo_scripts_shape(built):
    root = load(built).getroot()
    named = _by_name(root)
    funcs = {f.get("ID"): f for f in named.values()}
    ids = {named[n].get("ID") for n in COMBOS}
    for name in COMBOS:
        lines = script_lines(named[name])
        others = ids - {named[name].get("ID")}
        assert {ln.split(":")[1] for ln in lines[:7]} == others and all(l.startswith("stopfunction:") for l in lines[:7])
        assert lines[-1] == "jump:loop" and "label:loop" in lines
        looks = _looks(named[name], funcs)
        assert len(looks) >= 20, name
        for a, b in zip(looks, looks[1:]):
            assert a[0] is not b[0], f"{name}: same look twice in a row"
        for i, ln in enumerate(lines):
            if ln.startswith("startfunction:") and funcs[ln.split(":")[1]].get("Name", "").startswith("Combo timer"):
                tid = ln.split(":")[1]
                assert lines[i + 1:i + 4] == [f"waitfunctionstart:{tid}", f"waitfunctionstop:{tid}",
                                              f"stopfunction:{lines[i - 1].split(':')[1]}"]


def test_palette_and_discospot_rules(built):
    root = load(built).getroot()
    named = _by_name(root)
    funcs = {f.get("ID"): f for f in named.values()}
    for i, name in enumerate(COMBOS, 1):
        for look, _ in _looks(named[name], funcs):
            members = {m.get("Name") for m in _members(look, funcs)}
            assert "PIX Wash Journey Free" not in members        # combos always respect the palette
            if i <= 5:
                assert not members & FLASHY_DISCO, f"{name}: discospot flashes in a calm combo"
    strobe_combos = [n for n in COMBOS
                     if any("Discospot Strobe burst White 1 bar in 4" in {m.get("Name") for m in _members(l, funcs)}
                            for l, _ in _looks(named[n], funcs))]
    assert strobe_combos == ["Combo 8 Contrast"]


def test_wilder_changes_faster(built):
    root = load(built).getroot()
    named = _by_name(root)
    funcs = {f.get("ID"): f for f in named.values()}
    bars = {f"Combo timer {b} bars": b for b in (4, 8, 16, 32, 64)}
    avg = []
    for name in COMBOS:
        looks = _looks(named[name], funcs)
        avg.append(sum(bars[t] for _, t in looks) / len(looks))
    assert avg[0] > avg[3] > avg[7]
    assert avg[0] >= 48          # calm looks run for minutes (Stephan: "fine if a pattern runs a few minutes")
    assert avg[7] >= 4


def test_dark_look_is_all_dimmers_zero(built):
    f = _by_name(load(built).getroot())["PIX Dark"]
    for fv in f.findall(NS + "FixtureVal"):
        v = fv.text.split(",")
        assert set(v[1::2]) == {"0"} and len(v) == 16


def test_combo_pads_white(built):
    pads, _ = _pads(load(built).getroot())
    root = load(built).getroot()
    for b in root.find(NS + "VirtualConsole").iter(NS + "Button"):
        inp = b.find(NS + "Input")
        if inp is not None and 128 <= int(inp.get("Channel")) < 192 and (int(inp.get("Channel")) - 128) % 8 == 0:
            assert inp.get("UpperValue") == "6", b.get("Caption")
