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
    assert [p.get("Name") for p in parts] == ["PIX Wash Split A", "PIX Wash Split B"]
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


def test_other_pads_still_clear(built):
    pads, _ = _pads(load(built).getroot())
    for col in (1, 4, 5, 6, 7, 8):
        for row in range(1, 9):
            if (col, row) != (4, 1):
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
