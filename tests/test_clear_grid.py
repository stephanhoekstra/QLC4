from qlcws import NS, load
from test_shapes_runs import _pads


def test_only_palettes_mapped(built):
    """Stephan 2026-12-17: keep palettes (C2, C3), clear C1 and C4-C8; jam one pad at a time from here."""
    pads, _ = _pads(load(built).getroot())
    for col in (1, 4, 5, 6, 7, 8):
        for row in range(1, 9):
            assert pads[(col, row)].get("Path") == "APC grid/Empty pads", (col, row)
