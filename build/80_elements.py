"""Elements (Stephan 2026-12-18): one QLC+ function on one fixture type, toggled by its own pad, named on the pad.

Built one at a time while jamming.
  C4R1 PIX Wash Split: steady wash at a quarter brightness (64), bar A = primary palette color (C2), bar B = secondary (C3).
    Collection of two Plain RGB matrices, one per bar.
  C4R4 PIX Wash Split Full: the same steady wash at full brightness.
  C5R4 PIX Random Pixels: every beat one random pixel turns primary, secondary or off (custom RGB script).
  C5R5 PIX Rainbow: a rainbow scrolls across both bars, one pixel per quarter beat; ignores the palette.
  C6R1 PIX Flash White 16 bars: every 16 bars all pixels flash full white (RGB only, ignores the palette), 1 s fade-out tail.
  C6R2 / C6R3: the same every 8 / every 4 bars.
  C6R4 PIX Flash Primary Build-up: primary-color flashes 16, 12, 8, 6, 4, 3, 2, 1 bars apart, then half a bar,
    then it starts over.
  C6R5 PIX Flash Secondary Build-up: the same in the secondary color (C3).
  C8R1-4 Discospot White / Red / Green / Blue, C8R5-8 the same with strobe; each stops the PIX washes
    (C4) and all of C5 when started.
  C7R1-3 PIX Streak White 16/8/4 bars: a white pixel with a tail shoots across both bars (~0.4 s), RGB only.
  C4R2 PIX Wash Split Fade: the same wash; each bar fades up 2 bars, down 2 bars, then stays black 4 bars;
    bar B runs 4 bars behind bar A (tap tempo).
  C4R3 PIX Wash Split Heartbeat: the same wash; bar A bursts and fades twice in bar 1 (2 beats per pulse)
    and rests in bar 2 while bar B does the same (tap tempo).
  C5R1 PIX Run Primary: one pixel in the primary color (C2) with a 3-pixel tail runs left to right
    across both bars (A then B), one pass every 2 bars (tap tempo), wrapping around.
  C5R2 PIX Run Primary Reverse: the same, right to left.
  C5R3 PIX Run Primary Per Bar: one pixel per bar, each running left to right within its own bar (1 bar per pass).
Usage: python build/80_elements.py [Hidden-Workspace.qxw]
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show, INFINITE, NS, grid_frame, pad_channel
from palettes import DEFAULT
from pix import PIX, pix_dimmers

FADE_NAME = "PIX Wash Split Fade"
HEARTBEAT_NAME = "PIX Wash Split Heartbeat"
HALF_BEAT = 5     # Speed dial multiplier index: 1/2 beat per step
TAIL = [255, 110, 35]   # head pixel, then the tail behind it
ONE_BEAT = 6
FLASH_TAIL_MS = 1000
STREAK_STEP_MS = 20   # QLC+ timer tick: 16 pixels + tail ~ 0.4 s
SPOT = 0                                   # beamZ PS10W "Discospot", 7-channel mode
SPOT_DIMMER, SPOT_STROBE = 0, 5            # channels: 0 dimmer, 1 red, 2 green, 3 blue, 4 white, 5 strobe, 6 auto
SPOT_STROBE_SPEED = 200                    # strobe channel: 0-15 lamp on, 16-255 slow to fast
SPOT_COLORS = [("White", 4, 6), ("Red", 1, 10), ("Green", 2, 42), ("Blue", 3, 90)]   # name, channel, pad LED
QUARTER_BEAT = 4  # Speed dial multiplier index: 1/4 beat per step
# one pulse = 8 quarter-beat steps (2 beats): burst to full in 1/4 beat, then a linear fade to 0 over 7/4 beats
PULSE = [255 - round(255 * k / 7) for k in range(8)]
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
    if show.func_by_name(name + " Half") is not None:
        show.remove_functions([show.func_by_name(name + " Half").get("ID")])
    level = show.add_scene(name + " Dimmer", pix_dimmers({p: 64 for p in range(16)}), path="Elements/PIX/Parts")
    fid = show.add_collection(name, [a, b, level], path="Elements/PIX")   # a quarter of the peak of Fade and Heartbeat
    show.assign_pad(4, 1, fid, WHITE_PAD)
    name_pad(show, 4, 1, name)

    # C4R4: the same wash at full brightness
    full = show.add_scene(name + " Full Dimmer", pix_dimmers(range(16)), path="Elements/PIX/Parts")
    wid = show.add_collection(name + " Full", [a, b, full], path="Elements/PIX")
    show.assign_pad(4, 4, wid, WHITE_PAD)
    name_pad(show, 4, 4, name + " Full")

    # C4R5 / C4R6: both bars at 20% brightness in the primary (C2) / secondary (C3) color
    both = show.add_group("PIX bars", [(fx, h) for fx in PIX for h in range(8)])
    low = show.add_scene("PIX Wash 20% Dimmer", pix_dimmers({p: 51 for p in range(16)}), path="Elements/PIX/Parts")
    for row, which, slot, default in ((5, "Primary", 1, "color1"), (6, "Secondary", 2, "color2")):
        wn = f"PIX Wash {which} 20%"
        mx = show.add_rgbmatrix(wn + " Color", both, None, [DEFAULT[default]], duration_ms=INFINITE,
                                path="Elements/PIX/Parts")
        show.add_palette_matrix_widget(mx, follow=[(slot, 1)])
        show.assign_pad(4, row, show.add_collection(wn, [mx, low], path="Elements/PIX"), WHITE_PAD)
        name_pad(show, 4, row, wn)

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

    # Heartbeat: Sequence in quarter-beat steps, every step fading over its full length
    hb = HEARTBEAT_NAME
    steps = []
    for bar in range(2):            # bar 0: A pulses, bar 1: B pulses
        for _ in range(2):          # two pulses of 2 beats
            for lv in PULSE:
                steps.append(pix_dimmers({p: lv for p in range(bar * 8, bar * 8 + 8)}))
    seq = show.add_sequence(hb + " Sequence", pix_dimmers({}), steps, path="Elements/PIX/Parts")
    show.follow_bpm(seq, QUARTER_BEAT, QUARTER_BEAT)
    hid = show.add_collection(hb, [a, b, seq], path="Elements/PIX")
    show.assign_pad(4, 3, hid, WHITE_PAD)
    name_pad(show, 4, 3, hb)

    # Run: one Plain matrix over all 16 pixels following C2, plus a dimmer Sequence that moves the pixel
    rn = "PIX Run Primary"
    both = show.add_group("PIX bars", [(fx, h) for fx in PIX for h in range(8)])
    color = show.add_rgbmatrix(rn + " Color", both, None, [DEFAULT["color1"]], duration_ms=INFINITE, path="Elements/PIX/Parts")
    show.add_palette_matrix_widget(color, follow=[(1, 1)])
    forward = [{(pos - k) % 16: lv for k, lv in enumerate(TAIL)} for pos in range(16)]
    reverse = [{(pos + k) % 16: lv for k, lv in enumerate(TAIL)} for pos in reversed(range(16))]
    per_bar = [{b * 8 + (pos - k) % 8: lv for b in range(2) for k, lv in enumerate(TAIL)} for pos in range(8)]
    for col, row, ename, levels in ((5, 1, rn, forward),
                                    (5, 2, rn + " Reverse", reverse),
                                    (5, 3, rn + " Per Bar", per_bar)):
        seq = show.add_sequence(ename + " Sequence", pix_dimmers({}), [pix_dimmers(l) for l in levels],
                                path="Elements/PIX/Parts")
        show.follow_bpm(seq, HALF_BEAT, HALF_BEAT)     # fade each step over its length: smooth motion
        eid = show.add_collection(ename, [color, seq], path="Elements/PIX")
        show.assign_pad(col, row, eid, WHITE_PAD)
        name_pad(show, col, row, ename)

    # C6R1 Flash: all 16 pixels white (RGB 255, palette-agnostic), fading out, once every 16 bars.
    # RGB only: colors are HTP, so it adds on top of whatever runs; dimmers (LTP) are left to the other elements.
    rgb = lambda v: {fx: {h * 6 + off: v for h in range(8) for off in (2, 3, 4)} for fx in PIX}
    white = show.add_scene("PIX Flash White 16 bars White", rgb(255), path="Elements/PIX/Parts")
    black = show.add_scene("PIX Flash White 16 bars Rest", rgb(0), path="Elements/PIX/Parts")
    for row, bars in ((1, 16), (2, 8), (3, 4)):
        fl = f"PIX Flash White {bars} bars"
        ch = show.add_chaser(fl + " Chaser", [white] + [black] * (bars * 4 - 1), path="Elements/PIX/Parts")
        f = show.func_by_name(fl + " Chaser")
        f.find(NS + "SpeedModes").set("FadeOut", "PerStep")         # the dial sets the step length only
        f.findall(NS + "Step")[0].set("FadeOut", str(FLASH_TAIL_MS))  # the tail
        show.follow_bpm(ch, ONE_BEAT)                                 # one beat per step
        show.add_collection(fl, [ch], path="Elements/PIX")
        show.assign_pad(6, row, show.func_by_name(fl).get("ID"), WHITE_PAD)
        name_pad(show, 6, row, fl)

    # C6R4 Build-up: both bars flash in the primary color (C2), gaps of 16, 12, 8, 6, 4, 3, 2, 1 bars, then every
    # half a bar, then it starts over (Stephan 2026-12-18). RGB only, like the white flashes; one-beat steps on the tap tempo.
    for row, which, slot, default in ((4, "Primary", 1, DEFAULT["color1"]), (5, "Secondary", 2, DEFAULT["color2"])):
        bn = f"PIX Flash {which} Build-up"
        pcolor = show.add_rgbmatrix(bn + " Color", both, None, [default], duration_ms=INFINITE,
                                    path="Elements/PIX/Parts")
        show.add_palette_matrix_widget(pcolor, follow=[(slot, 1)])
        order = []
        for gap_beats in [64, 48, 32, 24, 16, 12, 8, 4, 2]:   # the loop's first flash ends the half bar
            order += [pcolor] + [black] * (gap_beats - 1)
        ch = show.add_chaser(bn + " Chaser", order, path="Elements/PIX/Parts")
        f = show.func_by_name(bn + " Chaser")
        f.find(NS + "SpeedModes").set("FadeOut", "PerStep")
        for st in f.findall(NS + "Step"):
            if st.text == pcolor:
                st.set("FadeOut", str(FLASH_TAIL_MS))
        show.follow_bpm(ch, ONE_BEAT)
        show.add_collection(bn, [ch], path="Elements/PIX")
        show.assign_pad(6, row, show.func_by_name(bn).get("ID"), WHITE_PAD)
        name_pad(show, 6, row, bn)

    # C5R4 Random Pixels (Stephan 2026-12-18): every beat one random pixel becomes primary (C2), secondary (C3)
    # or off, for as long as the element runs. Custom API-2 script _RGBScripts/apcrandompixels.js (needs
    # install.bat + QLC+ restart); it reads the palette from the step color, the one color path 4.14.1 keeps.
    old_fill = "PIX Fill Random"
    for suffix in ("", " Primary", " Secondary", " Sequence", " Sequence (scene)"):
        f = show.func_by_name(old_fill + suffix)
        if f is not None:
            remove_widget(show, old_fill + suffix)
            show.remove_functions([f.get("ID")])
    for g in list(show.eng.findall(NS + "FixtureGroup")):
        if g.findtext(NS + "Name", "").startswith(old_fill):
            g.getparent().remove(g)
    rp = "PIX Random Pixels"
    mx = show.add_rgbmatrix(rp + " Matrix", both, "APC Random pixels", [DEFAULT["color1"], DEFAULT["color2"]],
                            duration_ms=500, path="Elements/PIX/Parts")
    show.add_palette_matrix_widget(mx)                 # C2 -> Color1, C3 -> Color2
    show.follow_bpm(mx, ONE_BEAT)                      # one pixel change per beat
    show.add_collection(rp, [mx], path="Elements/PIX")
    show.assign_pad(5, 4, show.func_by_name(rp).get("ID"), WHITE_PAD)
    name_pad(show, 5, 4, rp)

    # C5R5 PIX Rainbow (Stephan 2026-12-20): stock Gradient script, Rainbow preset, scrolls across both bars.
    # Takes no colors (acceptColors 0), so it ignores the palette and dodges the 4.14.1 two-color bug.
    rb = "PIX Rainbow"
    rmx = show.add_rgbmatrix(rb + " Matrix", both, "Gradient", [],
                             properties={"presetIndex": "Rainbow", "presetSize": 3, "orientation": "Horizontal"},
                             duration_ms=125, path="Elements/PIX/Parts")
    show.follow_bpm(rmx, QUARTER_BEAT)                 # one pixel per quarter beat: a full pass every bar
    show.add_collection(rb, [rmx], path="Elements/PIX")
    show.assign_pad(5, 5, show.func_by_name(rb).get("ID"), WHITE_PAD)
    name_pad(show, 5, 5, rb)

    # C7R1-3 Streak: a white pixel (RGB only) with a tail shoots left to right over both bars in about half a beat,
    # once every 16 / 8 / 4 bars. The sweep runs on its own fixed clock (20 ms per pixel, the QLC+ timer tick);
    # the tapped chaser only decides when it fires.
    pix_rgb = lambda levels: {fx: {h * 6 + off: levels.get(b * 8 + h, 0) for h in range(8) for off in (2, 3, 4)}
                              for b, fx in enumerate(PIX)}
    sweep = [pix_rgb({pos - k: lv for k, lv in enumerate(TAIL) if 0 <= pos - k < 16}) for pos in range(16 + len(TAIL))]
    sw = show.add_sequence("PIX Streak White Sweep", rgb(0), sweep, duration_ms=STREAK_STEP_MS, path="Elements/PIX/Parts")
    swf = show.func_by_name("PIX Streak White Sweep")
    swf.find(NS + "RunOrder").text = "SingleShot"
    swf.find(NS + "Speed").set("FadeIn", str(STREAK_STEP_MS))
    for row, bars in ((1, 16), (2, 8), (3, 4)):
        sn = f"PIX Streak White {bars} bars"
        ch = show.add_chaser(sn + " Chaser", [sw] + [black] * (bars * 4 - 1), path="Elements/PIX/Parts")
        show.follow_bpm(ch, ONE_BEAT)
        show.add_collection(sn, [ch], path="Elements/PIX")
        show.assign_pad(7, row, show.func_by_name(sn).get("ID"), WHITE_PAD)
        name_pad(show, 7, row, sn)

    # C8 Discospot (Stephan 2026-12-18): rows 1-4 steady White / Red / Green / Blue, rows 5-8 the same with the
    # fixture's own strobe. Starting one stops the PIX washes (C4) and everything in C5 (runs, Random Pixels);
    # flashes and streaks stay. Only one spot pad at a time.
    stop_names = ["PIX Wash Split", "PIX Wash Split Fade", "PIX Wash Split Heartbeat", "PIX Wash Split Full",
                  "PIX Wash Primary 20%", "PIX Wash Secondary 20%",
                  "PIX Random Pixels", "PIX Fill Random",
                  "PIX Run Primary", "PIX Run Primary Reverse", "PIX Run Primary Per Bar", "PIX Rainbow"]   # all of C5 (2026-12-18)
    stop_ids = [show.func_by_name(n).get("ID") for n in stop_names if show.func_by_name(n) is not None]
    if show.func_by_name("Discospot Stop PIX washes") is not None:      # replaced by one stop script per spot pad
        show.remove_functions([show.func_by_name("Discospot Stop PIX washes").get("ID")])
    spots = [(f"Discospot {cname}" + (" Strobe" if strobe else ""), chan, led, strobe, (5 if strobe else 1) + i)
             for i, (cname, chan, led) in enumerate(SPOT_COLORS) for strobe in (False, True)]
    ids = {en: show.add_collection(en, [], path="Elements/Discospot") for en, *_ in spots}   # IDs first
    for en, chan, led, strobe, row in spots:
        vals = {SPOT_DIMMER: 255, chan: 255, SPOT_STROBE: SPOT_STROBE_SPEED if strobe else 0}
        scene = show.add_scene(en + " Scene", {SPOT: vals}, path="Elements/Discospot/Parts")
        others = [ids[o] for o in ids if o != en]                    # one spot at a time (Stephan 2026-12-18)
        stopper = show.add_script(en + " Stop others", [f"stopfunction:{i}" for i in stop_ids + others],
                                  path="Elements/Discospot/Parts")
        show.add_collection(en, [stopper, scene], path="Elements/Discospot")
        show.assign_pad(8, row, ids[en], led)
        name_pad(show, 8, row, en)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
