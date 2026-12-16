"""Pad C2R6: one red pixel travels across both PIX bars as one 16-pixel run (A1..A8, B1..B8), one step per beat."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show

PIX_A, PIX_B = 3, 6
show = Show(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")


def bar(lit_head=None, r=255):
    v = {}
    for h in range(8):
        base = h * 6     # dimmer, strobe, red, green, blue, auto
        v.update({base: 255, base + 1: 0, base + 2: r if h == lit_head else 0, base + 3: 0, base + 4: 0, base + 5: 0})
    return v


scene = {PIX_A: bar(), PIX_B: bar()}
steps = [{PIX_A: bar(n), PIX_B: bar()} for n in range(8)] + [{PIX_A: bar(), PIX_B: bar(n)} for n in range(8)]
sid = show.add_sequence("PIX red run 16", scene, steps, duration_ms=500, path="PIX")
show.assign_pad(2, 6, sid, color=10)   # Red
show.follow_bpm(sid)
show.save()
print("pad C2R6 ->", sid)
