"""Discospot (column 8, PS10W aimed at the disco ball).

Palette looks are a Collection of an RGB matrix (follows the palette) plus its own dimmer part,
so stopping one pad never takes the dimmer away from another.
Usage: python build/40_discospot.py [Hidden-Workspace.qxw]
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show, INFINITE
from palettes import DEFAULT

SPOT = 0
DIM, W, STROBE = 0, 4, 5
QUARTER, HALF = 4, 5
LED = 6
STROBE_FAST = 200          # strobe channel: 0-15 lamp on, 16-255 slow to fast
C1, WHITE = DEFAULT["color1"], "#ffffff"


def main(path):
    show = Show(path)
    gid = show.add_group("Discospot", [(SPOT, 0)])
    p = "Discospot"

    on_white = show.add_scene("Discospot On White", {SPOT: {DIM: 255, W: 255}}, p)
    show.assign_pad(8, 1, on_white, LED)

    def palette_look(row, name, algo, props, colors, with_color2, speed, dimmer):
        mtx = show.add_rgbmatrix(name + " (color)", gid, algo, colors, props,
                                 duration_ms=INFINITE if speed is None else 500, path=p + "/Parts")
        show.add_palette_matrix_widget(mtx, with_color2=with_color2)
        if speed is not None:
            show.follow_bpm(mtx, speed)
        coll = show.add_collection(name, [mtx, dimmer], p)
        show.assign_pad(8, row, coll, LED)

    def flash_dimmer(name, extra):
        """Dimmer (plus extra channels) on/off; a flash cycle per half beat = quarter-beat steps."""
        vals = {SPOT: {DIM: 255, **extra}}
        fid = show.add_sequence(name, vals, [vals, {SPOT: {}}], path=p + "/Parts")
        show.follow_bpm(fid, QUARTER)
        return fid

    palette_look(2, "Discospot On Palette color", None, {}, [C1], False, None,
                 show.add_scene("Discospot On Palette color (dimmer)", {SPOT: {DIM: 255}}, p + "/Parts"))

    fw = flash_dimmer("Discospot Flash White Half beat", {W: 255})
    show.func_by_name("Discospot Flash White Half beat").set("Path", p)
    show.assign_pad(8, 3, fw, LED)

    palette_look(4, "Discospot Flash Palette color Half beat", None, {}, [C1], False, None,
                 flash_dimmer("Discospot Flash Palette color Half beat (dimmer)", {}))

    palette_look(5, "Discospot Flash White-palette Half beat", "Alternate",
                 {"orientation": "Horizontal", "align": "Left", "blockSize": 1, "offset": 0},
                 [C1, WHITE], False, HALF,
                 show.add_scene("Discospot Flash White-palette Half beat (dimmer)", {SPOT: {DIM: 255}}, p + "/Parts"))

    strobe = show.add_scene("Discospot Hardware strobe White", {SPOT: {DIM: 255, W: 255, STROBE: STROBE_FAST}}, p)
    show.assign_pad(8, 8, strobe, LED)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
