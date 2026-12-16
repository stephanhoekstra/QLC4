"""The 16 palettes on APC columns 2-3 (column 2: color + dim shade, column 3: color + complement) (spec: one active palette).

Pair palettes use Color1 one step off the pure color (#fe0000 instead of #ff0000):
QLC+ marks a palette preset active by exact color match, so two palettes must never share
a Color1 or a Color2, or both pad LEDs would light. The difference is invisible.
"""

def _dim(hexcolor, f=0.3):
    r, g, b = (int(hexcolor[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (round(r * f), round(g * f), round(b * f))


_SINGLE = [  # name, color, pad LED (APC color table)
    ("Red", "#ff0000", 10), ("Orange", "#ff6000", 18), ("Yellow", "#ffc000", 24),
    ("Green", "#00ff00", 42), ("Cyan", "#00ffff", 74), ("Blue", "#0000ff", 90),
    ("Purple", "#8000ff", 98), ("Magenta", "#ff00ff", 106),
]
_PAIRS = [  # name, row on column 3 (same row as its first color in column 2), color1, color2, pad LED
    ("Red-cyan", 1, "#fe0000", "#00ffff", 10),
    ("Orange-blue", 2, "#fe6000", "#0000ff", 18),
    ("Yellow-purple", 3, "#fec000", "#8000ff", 24),
    ("Green-magenta", 4, "#00fe00", "#ff00ff", 42),
    ("Cyan-red", 5, "#00fefe", "#ff0000", 74),
    ("Blue-orange", 6, "#0000fe", "#ff6000", 90),
    ("Purple-yellow", 7, "#8000fe", "#ffc000", 98),
    ("Magenta-green", 8, "#fe00fe", "#00ff00", 106),
]

PALETTES = [dict(name=n, col=2, row=i + 1, color1=c, color2=_dim(c), led=led)
            for i, (n, c, led) in enumerate(_SINGLE)]
PALETTES += [dict(name=n, col=3, row=r, color1=c1, color2=c2, led=led) for n, r, c1, c2, led in _PAIRS]

DEFAULT = PALETTES[0]   # Red: every palette matrix starts in it
