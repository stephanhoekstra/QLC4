"""Pad C2R5: one blue pixel chases across both PIX bars (mirrored), one step per tapped beat."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show

PIX_A, PIX_B = 3, 6          # fixture IDs
show = Show(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")


def pixel(head, r=0, g=0, b=0):
    base = head * 6           # per head: dimmer, strobe, red, green, blue, auto
    return {base: 255, base + 1: 0, base + 2: r, base + 3: g, base + 4: b, base + 5: 0}


steps = []
for lit in range(8):
    vals = {}
    for h in range(8):
        vals.update(pixel(h, b=255 if h == lit else 0))
    steps.append(show.add_scene(f"PIX chase blue step {lit + 1}", {PIX_A: vals, PIX_B: vals}, path="PIX/Beat chase blue"))
cid = show.add_chaser("PIX beat chase blue", steps, duration_ms=500, path="PIX")
show.assign_pad(2, 5, cid, color=90)   # Blue 3
show.follow_bpm(cid)
show.save()
print("pad C2R5 ->", cid)
