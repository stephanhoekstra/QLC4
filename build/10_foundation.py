"""Foundation: metronome + base dimmers on load, LTP PIX dimmers, grand master on all channels,
the PIX bar group, and a one-pad spike (palettes Red and Blue, Mono color, Full flash shape).

Usage: python build/10_foundation.py [Hidden-Workspace.qxw]
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show
from palettes import DEFAULT

PIX = (3, 6)                       # bar A, bar B
DIMMER = [h * 6 for h in range(8)]  # head dimmer channel per head (48-channel mode)
OLD_JAMS = ["PIX beat chase blue", "PIX red run 16", "PIX red run 16 (scene)", "Discospot white strobe",
            "Discospot white full", "Discospot off"] + [f"PIX chase blue step {i}" for i in range(1, 9)]


def pix_dimmers(on):
    """{fixture: {dimmer channel: 255/0}} for pixel indexes 0-15 in `on` (A1..A8 = 0..7, B1..B8 = 8..15)."""
    return {fx: {DIMMER[h]: 255 if b * 8 + h in on else 0 for h in range(8)} for b, fx in enumerate(PIX)}


def main(path):
    show = Show(path)
    show.remove_functions([f.get("ID") for f in show._funcs() if f.get("Name") in OLD_JAMS])

    # shape masks color: dimmers are LTP, a full base under everything, shapes write on top
    for fx in PIX:
        show.force_ltp(fx, DIMMER)
    show.set_gm_all_channels()
    base = show.add_scene("PIX Base Dimmers Full", pix_dimmers(range(16)), "PIX")
    start = show.add_collection("Start on load", [17, base], "System")
    show.set_startup(start)

    gid = show.add_group("PIX bars", [(fx, h) for fx in PIX for h in range(8)])

    mono = show.add_rgbmatrix("PIX Color Mono", gid, None, [DEFAULT["color1"], DEFAULT["color2"]], path="PIX/Colors")
    show.assign_pad(6, 1, mono, DEFAULT["led"])
    show.add_palette_matrix_widget(mono)

    flash = show.add_sequence("PIX Shape Full flash 1 beat", pix_dimmers(range(16)),
                              [pix_dimmers(range(16)), pix_dimmers([])], path="PIX/Shapes")
    show.assign_pad(4, 6, flash, 6)
    show.follow_bpm(flash, 5)       # 2 steps of half a beat = one flash per beat
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
