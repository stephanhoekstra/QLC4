from qlcws import NS, load, pad_channel

PIX_DIMMERS = {("3", h * 6) for h in range(8)} | {("6", h * 6) for h in range(8)}

EXPECTED = {  # (col,row): (name, steps)
    (4, 1): ("PIX Shape Half swap 1 beat", 2), (4, 2): ("PIX Shape Bar swap 1 beat", 2),
    (4, 3): ("PIX Shape Outside-in 1 beat", 4), (4, 4): ("PIX Shape Build-up 1 beat", 4),
    (4, 5): ("PIX Shape Odd-even 1 beat", 2), (4, 6): ("PIX Shape Full flash 1 beat", 2),
    (4, 7): ("PIX Shape Sparkle 1 beat", 8),
    (5, 1): ("PIX Run Each bar rightward Half beat", 8), (5, 2): ("PIX Run Each bar leftward Half beat", 8),
    (5, 3): ("PIX Run A to B Half beat", 16), (5, 4): ("PIX Run B to A Half beat", 16),
    (5, 5): ("PIX Run Mirror in Half beat", 8), (5, 6): ("PIX Run Mirror out Half beat", 8),
    (5, 7): ("PIX Run Bounce Half beat", 30), (5, 8): ("PIX Run Comet bounce Half beat", 30),
}


def _pads(root):
    funcs = {f.get("ID"): f for f in root.find(NS + "Engine").findall(NS + "Function")}
    out = {}
    for b in root.find(NS + "VirtualConsole").iter(NS + "Button"):
        inp = b.find(NS + "Input")
        if inp is not None and 128 <= int(inp.get("Channel")) < 192:
            ch = int(inp.get("Channel")) - 128
            out[(ch % 8 + 1, ch // 8 + 1)] = funcs.get(b.find(NS + "Function").get("ID"))
    return out, funcs


def _step_channels(step):
    out = {}
    parts = (step.text or "").split(":")
    for fx, vals in zip(parts[::2], parts[1::2]):
        v = vals.split(",")
        for c, val in zip(v[::2], v[1::2]):
            out[(fx, int(c))] = int(val)
    return out


def _by_name(root):
    return {f.get("Name"): f for f in root.find(NS + "Engine").findall(NS + "Function")}


def test_shape_and_run_functions(built):
    named = _by_name(load(built).getroot())
    for pos, (name, n) in EXPECTED.items():
        f = named.get(name)
        assert f is not None and f.get("Name") == name, pos
        assert f.get("Type") == "Sequence"
        steps = f.findall(NS + "Step")
        assert len(steps) == n, name
        for s in steps:
            assert set(_step_channels(s)) <= PIX_DIMMERS, name


def test_runs_light_one_pixel_per_bar_or_rig(built):
    named = _by_name(load(built).getroot())
    for pos in [(5, r) for r in range(1, 8)]:
        f = named[EXPECTED[pos][0]]
        for s in f.findall(NS + "Step"):
            lit = [k for k, v in _step_channels(s).items() if v == 255]
            assert len(lit) in (1, 2), f.get("Name")


def test_comet_has_trail(built):
    named = _by_name(load(built).getroot())
    vals = set()
    for s in named[EXPECTED[(5, 8)][0]].findall(NS + "Step"):
        vals |= set(_step_channels(s).values())
    assert {255, 128, 51} <= vals


def test_build_up_fills(built):
    named = _by_name(load(built).getroot())
    counts = [sum(1 for v in _step_channels(s).values() if v) for s in named[EXPECTED[(4, 4)][0]].findall(NS + "Step")]
    assert counts == [4, 8, 12, 16]


def test_every_step_sets_every_channel(built):
    """QLC+ only applies the values a Sequence step lists; a left-out channel keeps the previous
    step's value. So 'off' must be written as 0 (seen on hardware: Full flash never went dark)."""
    root = load(built).getroot()
    funcs = {f.get("ID"): f for f in root.find(NS + "Engine").findall(NS + "Function")}
    for f in funcs.values():
        if f.get("Type") != "Sequence":
            continue
        bound = funcs[f.get("BoundScene")]
        want = {(fv.get("ID"), int(c)) for fv in bound.findall(NS + "FixtureVal")
                for c in fv.text.split(",")[::2]}
        for st in f.findall(NS + "Step"):
            assert set(_step_channels(st)) == want, f.get("Name")
