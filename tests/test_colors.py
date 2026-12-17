import os, shutil, subprocess, pytest
from qlcws import NS, load
from palettes import PALETTES
from test_shapes_runs import _by_name

EXPECTED = {  # (col,row): (name, type, palette widget?, Color2 presets?)
    (6, 1): ("PIX Color Mono", "RGBMatrix", True, True),
    (6, 2): ("PIX Color Halves 2 beats", "RGBMatrix", True, True),
    (6, 3): ("PIX Color Alternating", "RGBMatrix", True, True),
    (6, 4): ("PIX Color Per bar 2 beats", "RGBMatrix", True, True),
    (6, 5): ("PIX Color Roll 1 beat", "RGBMatrix", True, True),
    (6, 6): ("PIX Color Swap 2 beats", "RGBMatrix", True, True),
    (6, 7): ("PIX Color White accent 1 beat", "RGBMatrix", True, False),
    (7, 1): ("PIX Wash Together", "RGBMatrix", True, True),
    (7, 2): ("PIX Wash Independent", "RGBMatrix", True, True),
    (7, 3): ("PIX Wash Journey Free", "Chaser", False, False),
    (7, 4): ("PIX Wash Pair fade 4 beats", "RGBMatrix", True, True),
    (7, 5): ("PIX Wash Breathing 4 beats", "RGBMatrix", True, False),
}


def test_color_and_wash_pads(built):
    root = load(built).getroot()
    named = _by_name(root)
    widgets = {m.find(NS + "Function").get("ID"): m for m in root.iter(NS + "Matrix")}
    for pos, (name, ty, widget, c2) in EXPECTED.items():
        f = named.get(name)
        assert f is not None and f.get("Name") == name and f.get("Type") == ty, pos
        assert (f.get("ID") in widgets) == widget, name
        if widget:
            types = [c.findtext(NS + "Type") for c in widgets[f.get("ID")].findall(NS + "Control") if c.find(NS + "Input").get("Universe") == "0"]
            assert types.count("Color1") == 8
            assert types.count("Color2") == (8 if c2 else 0), name


def test_static_looks_never_step(built):
    named = _by_name(load(built).getroot())
    for pos in [(6, 3), (7, 2)]:
        assert named[EXPECTED[pos][0]].find(NS + "Speed").get("Duration") == "4294967294"


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_apc_patterns_script():
    js = os.path.join(os.path.dirname(__file__), "..", "_RGBScripts", "apcpatterns.js")
    out = subprocess.run(["node", "-e", f"""
        eval(require('fs').readFileSync({js!r}, 'utf8')); const a = testAlgo;
        a.rgbMapSetColors([1, 2]);
        console.log(a.rgbMapStepCount(16, 1), a.rgbMap(16, 1, 0, 0)[0].join(''));
        a.setPattern('White accent');
        console.log(a.rgbMapStepCount(16, 1), a.rgbMap(16, 1, 0, 0)[0][0], a.rgbMap(16, 1, 0, 2)[0][0]);
    """], capture_output=True, text=True, check=True).stdout.split("\n")
    assert out[0] == "16 2222222211111111"
    assert out[1] == f"4 {0xffffff} 1"


def test_journey_scenes_set_every_pixel(built):
    root = load(built).getroot()
    for f in root.find(NS + "Engine").findall(NS + "Function"):
        if f.get("Path") == "PIX/Washes/Journey":
            for fv in f.findall(NS + "FixtureVal"):
                assert len(fv.text.split(",")) == 48, f.get("Name")   # 8 heads x R,G,B as ch,val pairs
