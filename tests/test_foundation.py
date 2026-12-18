from qlcws import NS, load, script_lines, pad_channel
import check_workspace
from palettes import PALETTES

DIMMERS = [str(h * 6) for h in range(8)]


def _root(p):
    return load(p).getroot()


def _funcs(root):
    return {f.get("ID"): f for f in root.find(NS + "Engine").findall(NS + "Function")}


def test_startup_runs_metronome_and_base(built):
    root = _root(built)
    eng = root.find(NS + "Engine")
    f = _funcs(root)[eng.get("Autostart")]
    steps = {f2.get("Name") for f2 in (_funcs(root)[s.text] for s in f.findall(NS + "Step"))}
    assert steps == {"Metronome Lights", "PIX Base Dimmers Full"}


def test_pix_dimmers_forced_ltp(built):
    eng = _root(built).find(NS + "Engine")
    for fx in eng.findall(NS + "Fixture"):
        if fx.findtext(NS + "ID") in ("3", "6"):
            assert fx.findtext(NS + "ForcedLTP").split(",") == DIMMERS


def test_grand_master_all_channels(built):
    gm = _root(built).find(f"{NS}VirtualConsole/{NS}Properties/{NS}GrandMaster")
    assert gm.get("ChannelMode") == "All"


def test_pix_group_order(built):
    eng = _root(built).find(NS + "Engine")
    g = next(g for g in eng.findall(NS + "FixtureGroup") if g.findtext(NS + "Name") == "PIX bars")
    heads = [(h.get("Fixture"), h.text, h.get("X")) for h in g.findall(NS + "Head")]
    assert heads == [("3", str(i), str(i)) for i in range(8)] + [("6", str(i), str(i + 8)) for i in range(8)]


def test_stop_scripts_skip_base(built):
    root = _root(built)
    funcs = _funcs(root)
    base = next(i for i, f in funcs.items() if f.get("Name") == "PIX Base Dimmers Full")
    for f in funcs.values():
        if f.get("Type") == "Script":
            assert f"stopfunction:{base}" not in script_lines(f)
            assert "stopfunction:17" not in script_lines(f)


def test_palette_feedback_identical(built):
    """Every control on one palette note sends the same feedback, so the pad LED never flickers."""
    vc = _root(built).find(NS + "VirtualConsole")
    fb = {}
    for c in vc.iter(NS + "Control"):
        inp = c.find(NS + "Input")
        if inp.get("Universe") != "0":      # loopback palette driver presets have no pad light
            continue
        if inp is None:
            continue
        key = inp.get("Channel")
        vals = tuple(inp.get(k) for k in ("LowerValue", "UpperValue", "LowerParams", "UpperParams"))
        fb.setdefault(key, set()).add(vals)
    assert fb, "no palette controls found"
    assert all(len(v) == 1 for v in fb.values())


def test_palette_colors_unique_per_column():
    """QLC+ marks a preset active by exact color match: within one column no two pads may share a color."""
    for slot in (1, 2):
        colors = [p["color"] for p in PALETTES if p["slot"] == slot]
        assert len(set(colors)) == len(colors) == 8


def test_palette_pads_stop_palette_chasers(built):
    """Stephan 2026-12-17: pressing any palette pad by hand stops the Pan/Send color chasers. The pad's grid
    button runs a stop script; its light is the bright color, because the pressed pad is the selected one
    (the button's feedback arrives after the presets')."""
    from qlcws import script_lines
    root = _root(built)
    funcs = _funcs(root)
    named = {f.get("Name"): f for f in funcs.values()}
    stop = named["Stop palette chasers"]
    assert set(script_lines(stop)) >= {f"stopfunction:{named['Palette Mono Random 1 bar'].get('ID')}",
                                       f"stopfunction:{named['Palette Complementary Random 1 bar'].get('ID')}"}
    for p in PALETTES:
        ch = str(pad_channel(p["col"], p["row"]))
        b = [b for b in root.find(NS + "VirtualConsole").iter(NS + "Button")
             if b.find(NS + "Input") is not None and b.find(NS + "Input").get("Channel") == ch]
        assert len(b) == 1, ch
        assert b[0].find(NS + "Function").get("ID") == stop.get("ID")
        inp = b[0].find(NS + "Input")
        assert inp.get("LowerValue") == inp.get("UpperValue") == str(p["led"])

def test_workspace_checks_clean(built):
    assert check_workspace.check(built) == []


def test_palette_idle_dim_selected_bright(built):
    """Stephan 2026-12-17: palette pads dim when off, bright and steady when selected. QLC+ sends preset
    feedback with the Upper params in both states, so 'dim' is the darkest table shade (+4) at full brightness."""
    vc = _root(built).find(NS + "VirtualConsole")
    for c in vc.iter(NS + "Control"):
        inp = c.find(NS + "Input")
        if inp.get("Universe") != "0":      # loopback palette driver presets have no pad light
            continue
        assert int(inp.get("LowerValue")) == int(inp.get("UpperValue")) + 4
        assert inp.get("UpperParams") == "6"


def test_active_pads_blink(built):
    from test_shapes_runs import _pads
    root = _root(built)
    for b in root.find(NS + "VirtualConsole").iter(NS + "Button"):
        inp = b.find(NS + "Input")
        palette = (int(inp.get("Channel")) - 128) % 8 in (1, 2) if inp is not None else False
        if inp is not None and 128 <= int(inp.get("Channel")) < 192 and inp.get("UpperValue") != "0" and not palette:
            assert inp.get("UpperParams") == inp.get("MonitorParams") == "14", b.get("Caption")


def test_no_preset_uses_control_id_0(built):
    """Control ID 0 shares input slot 0 with the widget's own intensity slider: pressing that preset's pad
    would start the matrix (seen on C2R1)."""
    vc = _root(built).find(NS + "VirtualConsole")
    for m in vc.iter(NS + "Matrix"):
        assert all(c.get("ID") != "0" for c in m.findall(NS + "Control"))


def test_primary_on_c2_secondary_on_c3_same_order():
    """Stephan 2026-12-17: C2 picks the primary color, C3 the secondary, same 8 colors in the same order."""
    assert {(p["col"], p["row"]) for p in PALETTES} == {(c, r) for c in (2, 3) for r in range(1, 9)}
    for r in range(1, 9):
        a = next(p for p in PALETTES if (p["col"], p["row"]) == (2, r))
        b = next(p for p in PALETTES if (p["col"], p["row"]) == (3, r))
        assert (a["slot"], b["slot"]) == (1, 2)
        assert a["name"] == b["name"] and a["color"] == b["color"] and a["led"] == b["led"]


def test_matrix_presets_by_column(built):
    """Per widget, all C2 notes set one color slot and all C3 notes another (usually Color1 / Color2;
    a Plain matrix that follows the secondary column takes C3 on Color1)."""
    vc = _root(built).find(NS + "VirtualConsole")
    c2 = {str(pad_channel(2, r)) for r in range(1, 9)}
    for m in vc.iter(NS + "Matrix"):
        by_col = {}
        for c in m.findall(NS + "Control"):
            if c.find(NS + "Input").get("Universe") != "0":
                continue
            col = 2 if c.find(NS + "Input").get("Channel") in c2 else 3
            by_col.setdefault(col, set()).add(c.findtext(NS + "Type"))
        assert all(len(t) == 1 for t in by_col.values()), m.get("Caption")
        if len(by_col) == 2:
            assert by_col[2] == {"Color1"} and by_col[3] == {"Color2"}, m.get("Caption")
