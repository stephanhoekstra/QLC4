"""Elements (Stephan 2026-12-18): one QLC+ function on one fixture type, toggled by its own pad, named on the pad.

Built one at a time while jamming.
  C4R1 PIX Wash Split: steady wash, bar A = primary palette color (C2), bar B = secondary (C3).
Usage: python build/80_elements.py [Hidden-Workspace.qxw]
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show, INFINITE, NS, grid_frame, pad_channel
from palettes import DEFAULT
from pix import PIX

WHITE_PAD = 6     # elements that follow the palette have no color of their own


def name_pad(show, col, row, name):
    ch = str(pad_channel(col, row))
    for b in grid_frame(show.root).findall(NS + "Button"):
        inp = b.find(NS + "Input")
        if inp is not None and inp.get("Channel") == ch:
            b.set("Caption", name)
            return
    raise ValueError(f"no pad at column {col}, row {row}")


def main(path):
    show = Show(path)
    gid = show.add_group("PIX bars", [(fx, h) for fx in PIX for h in range(8)])

    # PIX Wash Split: 16 heads, blocks of 8 = bar A Color1, bar B Color2; static (no steps)
    name = "PIX Wash Split"
    fid = show.add_rgbmatrix(name, gid, "Alternate",
                             [DEFAULT["color1"], DEFAULT["color2"]],
                             {"orientation": "Horizontal", "align": "Left", "blockSize": 8, "offset": 0},
                             duration_ms=INFINITE, path="Elements/PIX")
    show.assign_pad(4, 1, fid, WHITE_PAD)
    name_pad(show, 4, 1, name)
    show.add_palette_matrix_widget(fid, with_color2=True)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
