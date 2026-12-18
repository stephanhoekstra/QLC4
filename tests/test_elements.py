from qlcws import NS, load
from test_shapes_runs import _pads


def _matrix(root, fid):
    for m in root.find(NS + "VirtualConsole").iter(NS + "Matrix"):
        if m.find(NS + "Function").get("ID") == fid:
            return m


def test_pix_wash_split(built):
    """C4R1: steady wash, bar A primary (C2), bar B secondary (C3); pad named after the element."""
    root = load(built).getroot()
    pads, _ = _pads(root)
    f = pads[(4, 1)]
    assert f.get("Name") == "PIX Wash Split" and f.get("Type") == "RGBMatrix"
    assert f.find(NS + "Algorithm").text == "Alternate"
    props = {p.get("Name"): p.get("Value") for p in f.findall(NS + "Property")}
    assert props["blockSize"] == "8" and props["orientation"] == "Horizontal"
    assert f.find(NS + "Speed").get("Duration") == "4294967294"
    m = _matrix(root, f.get("ID"))
    types = {c.findtext(NS + "Type") for c in m.findall(NS + "Control")}
    assert types == {"Color1", "Color2"}
    ch = str(128 + 3)
    btn = next(b for b in root.find(NS + "VirtualConsole").iter(NS + "Button")
               if b.find(NS + "Input") is not None and b.find(NS + "Input").get("Channel") == ch)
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
