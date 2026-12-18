"""Elements (Stephan 2026-12-18): one QLC+ function on one fixture type, toggled by its own pad, named on the pad.

Built one at a time while jamming.
  C4R1 PIX Wash Split: steady wash, bar A = primary palette color (C2), bar B = secondary (C3).
    Collection of two Plain RGB matrices, one per bar.
  C4R2 PIX Wash Split Fade: the same wash; each bar fades up 2 bars, down 2 bars, then stays black 4 bars;
    bar B runs 4 bars behind bar A (tap tempo).
Usage: python build/80_elements.py [Hidden-Workspace.qxw]
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show, INFINITE, NS, grid_frame, pad_channel
from palettes import DEFAULT
from pix import PIX, pix_dimmers

FADE_NAME = "PIX Wash Split Fade"
EIGHT_BEATS = 9   # Speed dial multiplier index: 8 beats per step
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

    # one-time rename (Stephan 2026-12-18): the first "Heartbeat" became "PIX Wash Split Fade"
    old = "PIX Wash Split Heartbeat"
    if show.func_by_name(old + " Fade") is not None:
        show.remove_functions([f.get("ID") for f in show._funcs() if f.get("Name") in
                               (old, old + " Fade", old + " A full", old + " B full", old + " Dark")])

    # Fade: same color parts plus a dimmer chaser (dimmers are ForcedLTP, so it overrides the base full level).
    # 8-bar cycle, 2 bars per step: A up, A down, B up, B down. Each bar is black for the 4 bars the other one beats.
    hb = FADE_NAME
    a_full = show.add_scene(hb + " A full", pix_dimmers(range(8)), path="Elements/PIX/Parts")
    b_full = show.add_scene(hb + " B full", pix_dimmers(range(8, 16)), path="Elements/PIX/Parts")
    dark = show.add_scene(hb + " Dark", pix_dimmers({}), path="Elements/PIX/Parts")
    fade = show.add_chaser(hb + " Chaser", [a_full, dark, b_full, dark], path="Elements/PIX/Parts")
    show.follow_bpm(fade, EIGHT_BEATS, EIGHT_BEATS)     # every step fades over its full 2 bars
    hid = show.add_collection(hb, [a, b, fade], path="Elements/PIX")
    show.assign_pad(4, 2, hid, WHITE_PAD)
    name_pad(show, 4, 2, hb)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
