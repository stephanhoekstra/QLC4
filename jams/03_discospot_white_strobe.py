"""Pad C6R7: discospot (PS10W on the disco ball) strobes white, locked to the tapped BPM.

Two-step chaser (full white / off), each step a 1/4 beat, so 2 flashes per beat.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show
from qlcws import NS

DISCOSPOT = 0      # beamZ PS10W, 7CH: dimmer, red, green, blue, white, strobe, auto
show = Show(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")

for fx in show.eng.findall(NS + "Fixture"):
    if fx.findtext(NS + "ID") == str(DISCOSPOT):
        fx.find(NS + "Name").text = "Discospot"

on = show.add_scene("Discospot white full", {DISCOSPOT: {0: 255, 1: 255, 2: 255, 3: 255, 4: 255, 5: 0, 6: 0}}, path="Discospot")
off = show.add_scene("Discospot off", {DISCOSPOT: {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0}}, path="Discospot")
cid = show.add_chaser("Discospot white strobe", [on, off], duration_ms=125, path="Discospot")
show.assign_pad(6, 7, cid, color=6)    # White
show.follow_bpm(cid, multiplier_index=4)   # 1/4 beat per step
show.save()
print("pad C6R7 ->", cid)
