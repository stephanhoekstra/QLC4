"""Elements (Stephan 2026-12-18): one QLC+ function on one fixture type, toggled by its own pad, named on the pad.

Built one at a time while jamming.
  C4R1 PIX Wash Split: steady wash, bar A = primary palette color (C2), bar B = secondary (C3).
    Collection of two Plain RGB matrices, one per bar.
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


def remove_widget(show, caption):
    for m in list(show.root.find(NS + "VirtualConsole").iter(NS + "Matrix")):
        if m.get("Caption") == caption:
            m.getparent().remove(m)


def main(path):
    show = Show(path)
    bar_a = show.add_group("PIX bar A", [(PIX[0], h) for h in range(8)])
    bar_b = show.add_group("PIX bar B", [(PIX[1], h) for h in range(8)])

    # PIX Wash Split: bar A = primary (C2), bar B = secondary (C3). Two Plain matrices in one Collection:
    # QLC+ 4.14.1 renders two-color RGB scripts (Alternate) black, Plain color works.
    name = "PIX Wash Split"
    remove_widget(show, name)          # first version was a single Alternate matrix with its own widget
    a = show.add_rgbmatrix(name + " A", bar_a, None, [DEFAULT["color1"]], duration_ms=INFINITE, path="Elements/PIX/Parts")
    b = show.add_rgbmatrix(name + " B", bar_b, None, [DEFAULT["color2"]], duration_ms=INFINITE, path="Elements/PIX/Parts")
    show.add_palette_matrix_widget(a, follow=[(1, 1)])
    show.add_palette_matrix_widget(b, follow=[(2, 1)])
    fid = show.add_collection(name, [a, b], path="Elements/PIX")
    show.assign_pad(4, 1, fid, WHITE_PAD)
    name_pad(show, 4, 1, name)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
