"""PIX colors (column 6) and washes (column 7): RGB matrices on the RGB channels that follow the active palette.

Shapes and runs (dimmers) mask them; with no shape running the base dimmers light every pixel.
Needs _RGBScripts/apcpatterns.js installed for Roll and White accent.
Usage: python build/20_colors.py [Hidden-Workspace.qxw]
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show, INFINITE
from palettes import DEFAULT
from pix import PIX

ONE_BEAT, TWO_BEATS, FOUR_BEATS = 6, 7, 8
LED = 6                     # palette looks have no color of their own: white pads
C1, C2 = DEFAULT["color1"], DEFAULT["color2"]
BLACK, WHITE = "#000000", "#ffffff"


def alternate(block):
    return "Alternate", {"orientation": "Horizontal", "align": "Left", "blockSize": block, "offset": 0}


#  col, row, name, (algorithm, properties), colors, speed index or None (static), Color2 follows palette, fade
LOOKS = [
    (6, 1, "PIX Color Mono", (None, {}), [C1, C2], None, True, False),
    (6, 2, "PIX Color Halves 2 beats", alternate(4), [C1, C2], TWO_BEATS, True, False),
    (6, 3, "PIX Color Alternating", alternate(1), [C1, C2], None, True, False),
    (6, 4, "PIX Color Per bar 2 beats", alternate(8), [C1, C2], TWO_BEATS, True, False),
    (6, 5, "PIX Color Roll 1 beat", ("APC Patterns", {"pattern": "Roll"}), [C1, C2], ONE_BEAT, True, False),
    (6, 6, "PIX Color Swap 2 beats", alternate(16), [C1, C2], TWO_BEATS, True, False),
    (6, 7, "PIX Color White accent 1 beat", ("APC Patterns", {"pattern": "White accent"}), [C1, WHITE], ONE_BEAT, False, False),
    (7, 1, "PIX Wash Together", (None, {}), [C1, C2], None, True, False),
    (7, 2, "PIX Wash Independent", alternate(8), [C1, C2], None, True, False),
    (7, 4, "PIX Wash Pair fade 4 beats", alternate(16), [C1, C2], FOUR_BEATS, True, True),
    (7, 5, "PIX Wash Breathing 4 beats", alternate(16), [C1, BLACK], FOUR_BEATS, False, True),
]

JOURNEY = ["#ff0000", "#ff6000", "#ffc000", "#00ff00", "#00ffff", "#0000ff", "#8000ff", "#ff00ff"]


def rgb(hexcolor):
    return [int(hexcolor[i:i + 2], 16) for i in (1, 3, 5)]


def main(path):
    show = Show(path)
    gid = show.add_group("PIX bars", [(fx, h) for fx in PIX for h in range(8)])
    for col, row, name, (algo, props), colors, speed, c2, fade in LOOKS:
        duration = INFINITE if speed is None else 500
        fid = show.add_rgbmatrix(name, gid, algo, colors, props, duration_ms=duration,
                                 fade_ms=500 if fade else 0, path="PIX/Washes" if col == 7 else "PIX/Colors")
        show.assign_pad(col, row, fid, LED)
        show.add_palette_matrix_widget(fid, with_color2=c2)
        if speed is not None:
            show.follow_bpm(fid, speed, speed if fade else 0)

    # Journey: the one look that ignores the palette; drifts through all colors on its own slow clock
    steps = []
    for c in JOURNEY:
        r, g, b = rgb(c)
        values = {fx: {h * 6 + off: v for h in range(8) for off, v in ((2, r), (3, g), (4, b))} for fx in PIX}
        steps.append(show.add_scene(f"PIX Wash Journey {c}", values, "PIX/Washes/Journey"))
    jid = show.add_chaser("PIX Wash Journey Free", steps, duration_ms=8000, fade_ms=6000, path="PIX/Washes")
    show.assign_pad(7, 3, jid, LED)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
