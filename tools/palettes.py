"""Palette pads (Stephan 2026-12-17): column 2 picks the primary color (Color1), column 3 the secondary
(Color2), independently. Same 8 colors in the same order in both columns, row 1 at the bottom.
Picking the same color in both gives a monochrome palette.
"""

COLORS = [  # name, color, pad LED (APC color table)
    ("Red", "#ff0000", 10), ("Orange", "#ff6000", 18), ("Yellow", "#ffc000", 24),
    ("Green", "#00ff00", 42), ("Cyan", "#00ffff", 74), ("Blue", "#0000ff", 90),
    ("Purple", "#8000ff", 98), ("Magenta", "#ff00ff", 106),
]

PALETTES = [dict(name=n, col=col, row=i + 1, slot=slot, color=c, led=led)
            for col, slot in ((2, 1), (3, 2))
            for i, (n, c, led) in enumerate(COLORS)]

DEFAULT = dict(color1="#ff0000", color2="#00ffff", led=10)   # start palette: red + cyan
