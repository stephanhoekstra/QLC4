from qlcws import NS, load
from test_shapes_runs import _pads

DIM, R, G, B, W, STROBE = 0, 1, 2, 3, 4, 5


def _vals(scene):
    fv = scene.find(NS + "FixtureVal")
    v = fv.text.split(",")
    return {int(c): int(x) for c, x in zip(v[::2], v[1::2])}


def test_discospot_pads(built):
    root = load(built).getroot()
    pads, funcs = _pads(root)
    widgets = {m.find(NS + "Function").get("ID") for m in root.iter(NS + "Matrix")}
    names = {r: pads[(8, r)].get("Name") for r in (1, 2, 3, 4, 5, 8)}
    assert names == {1: "Discospot On White", 2: "Discospot On Palette color", 3: "Discospot Flash White Half beat",
                     4: "Discospot Flash Palette color Half beat", 5: "Discospot Flash White-palette Half beat",
                     8: "Discospot Hardware strobe White"}
    assert _vals(pads[(8, 1)]) == {DIM: 255, W: 255}
    assert _vals(pads[(8, 8)])[STROBE] >= 16 and _vals(pads[(8, 8)])[W] == 255
    assert pads[(8, 3)].get("Type") == "Sequence"
    for r in (2, 4, 5):   # palette looks: a collection holding a palette matrix
        c = pads[(8, r)]
        assert c.get("Type") == "Collection"
        members = [funcs[s.text] for s in c.findall(NS + "Step")]
        assert any(m.get("Type") == "RGBMatrix" and m.get("ID") in widgets for m in members)
    for r in (6, 7):
        assert pads[(8, r)].get("Path") == "APC grid/Empty pads"
