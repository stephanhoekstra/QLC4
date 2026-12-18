"""Helpers for adding chasers to the APC grid while jamming.

Import from a one-off script:  from jam import Show
    show = Show("Hidden-Workspace.qxw")
    sid = show.add_scene("name", {fixture_id: {channel: value}}, path="PIX")
    cid = show.add_chaser("name", [sid, ...], duration_ms=500, path="PIX")
    show.assign_pad(col, row, cid, color=90)   # color = APC profile color-table value
    show.follow_bpm(cid)                       # tap on Shift sets its step time
    show.save()   # also re-syncs the stop scripts
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lxml import etree
from qlcws import NS, load, save, grid_frame, pad_channel, set_script_lines
from palettes import PALETTES, DEFAULT, COLORS as PRIMARY_DRIVER

DRIVER_UNIVERSE = "1"   # loopback universe: functions there act as palette pad presses

ACTIVE = "14"            # APC pad param: blinking 1/4 (Stephan: active pads always blink)
INFINITE = 4294967294   # QLC+ Speed::infiniteValue(): the step never ends
import sync_stop_scripts


class Show:
    def __init__(self, path):
        self.path = path
        self.tree = load(path)
        self.root = self.tree.getroot()
        self.eng = self.root.find(NS + "Engine")

    def _funcs(self):
        return self.eng.findall(NS + "Function")

    def func_by_name(self, name):
        return next((f for f in self._funcs() if f.get("Name") == name), None)

    def _new(self, ftype, name, path):
        old = self.func_by_name(name)
        if old is not None:          # re-running a jam script replaces its functions
            fid = old.get("ID")
            old.getparent().remove(old)
        else:
            fid = str(max(int(f.get("ID")) for f in self._funcs()) + 1)
        f = etree.Element(NS + "Function", ID=fid, Type=ftype, Name=name, Path=path)
        self._funcs()[-1].addnext(f)
        return f

    def _finish(self, f):
        etree.indent(f, space=" ", level=2)
        prev = f.getprevious()
        f.tail = prev.tail
        prev.tail = "\n  "
        return f.get("ID")

    def add_scene(self, name, values, path=""):
        """values: {fixture_id: {channel: value}}"""
        f = self._new("Scene", name, path)
        etree.SubElement(f, NS + "Speed", FadeIn="0", FadeOut="0", Duration="0")
        for fx, chans in values.items():
            fv = etree.SubElement(f, NS + "FixtureVal", ID=str(fx))
            fv.text = ",".join(f"{c},{v}" for c, v in sorted(chans.items()))
        return self._finish(f)

    def add_chaser(self, name, steps, duration_ms=500, fade_ms=0, path="", run_order="Loop"):
        f = self._new("Chaser", name, path)
        etree.SubElement(f, NS + "Speed", FadeIn=str(fade_ms), FadeOut="0", Duration=str(duration_ms))
        etree.SubElement(f, NS + "Direction").text = "Forward"
        etree.SubElement(f, NS + "RunOrder").text = run_order
        etree.SubElement(f, NS + "SpeedModes", FadeIn="Common", FadeOut="Common", Duration="Common")
        for i, s in enumerate(steps):
            st = etree.SubElement(f, NS + "Step", Number=str(i), FadeIn="0", Hold="0", FadeOut="0")
            st.text = str(s)
        return self._finish(f)

    def add_sequence(self, name, scene_values, steps, duration_ms=500, path=""):
        """A QLC+ Sequence: one hidden bound scene plus per-step values (lighter than one scene per step).

        scene_values: {fixture_id: {channel: value}} - every channel the steps may touch.
        steps: list of {fixture_id: {channel: value}}; channels left out are written as 0.
        """
        scene = self.add_scene(name + " (scene)", scene_values, path)
        self.func_by_name(name + " (scene)").set("Hidden", "True")
        nvals = sum(len(c) for c in scene_values.values())
        f = self._new("Sequence", name, path)
        f.set("BoundScene", scene)
        etree.SubElement(f, NS + "Speed", FadeIn="0", FadeOut="0", Duration=str(duration_ms))
        etree.SubElement(f, NS + "Direction").text = "Forward"
        etree.SubElement(f, NS + "RunOrder").text = "Loop"
        etree.SubElement(f, NS + "SpeedModes", FadeIn="Common", FadeOut="Common", Duration="Common")
        for i, st in enumerate(steps):
            # every channel of the bound scene, zeros included: QLC+ applies only the values a step
            # lists, so a left-out channel would keep the previous step's value
            parts = [f"{fx}:" + ",".join(f"{c},{st.get(fx, {}).get(c, 0)}" for c in sorted(chans))
                     for fx, chans in sorted(scene_values.items())]
            e = etree.SubElement(f, NS + "Step", Number=str(i), FadeIn="0", Hold="0", FadeOut="0", Values=str(nvals))
            e.text = ":".join(parts)
        return self._finish(f)

    def assign_pad(self, col, row, fid, color):
        ch = str(pad_channel(col, row))
        for b in grid_frame(self.root).findall(NS + "Button"):
            inp = b.find(NS + "Input")
            if inp is not None and inp.get("Channel") == ch:
                fn = b.find(NS + "Function")
                old = fn.get("ID")
                fn.set("ID", str(fid))
                for k in ("Lower", "Upper", "Monitor"):
                    inp.set(k + "Value", str(color))
                inp.set("LowerParams", "0"); inp.set("UpperParams", ACTIVE); inp.set("MonitorParams", ACTIVE)
                # drop the pad's empty placeholder
                for f in self._funcs():
                    if f.get("ID") == old and f.get("Path") == "APC grid/Empty pads":
                        prev = f.getprevious(); prev.tail = f.tail; self.eng.remove(f)
                return
        raise ValueError(f"no pad at column {col}, row {row}")

    def follow_bpm(self, fid, multiplier_index=6, fade_index=0):
        """multiplier_index: 4=1/4, 5=1/2, 6=1x, 7=2x, 8=4x beats per step. fade_index: same scale, 0 = untouched."""
        dial = self.root.find(".//" + NS + "SpeedDial")
        for fn in dial.findall(NS + "Function"):
            if fn.text.strip() == str(fid):
                dial.remove(fn)
        last = dial.findall(NS + "Function")[-1]
        # the dial only pushes its time on a tap, so start the function at 120 BPM (500 ms per beat)
        factor = {4: 0.25, 5: 0.5, 6: 1, 7: 2, 8: 4, 9: 8, 10: 16}
        fn = next(f for f in self._funcs() if f.get("ID") == str(fid))
        sp = fn.find(NS + "Speed")
        sp.set("Duration", str(int(500 * factor[multiplier_index])))
        if fade_index:
            sp.set("FadeIn", str(int(500 * factor[fade_index])))
        e = etree.Element(NS + "Function", FadeIn=str(fade_index), FadeOut="0", Duration=str(multiplier_index))
        e.text = str(fid); e.tail = last.tail; last.tail = "\n     "
        last.addnext(e)

    # ---- engine-level setup -------------------------------------------------

    def set_startup(self, fid):
        """QLC+ starts this function when the workspace opens in Operate mode."""
        self.eng.set("Autostart", str(fid))

    def add_collection(self, name, members, path=""):
        f = self._new("Collection", name, path)
        for i, m in enumerate(members):
            etree.SubElement(f, NS + "Step", Number=str(i)).text = str(m)
        return self._finish(f)

    def force_ltp(self, fixture_id, channels):
        for fx in self.eng.findall(NS + "Fixture"):
            if fx.findtext(NS + "ID") == str(fixture_id):
                old = fx.find(NS + "ForcedLTP")
                if old is not None:
                    fx.remove(old)
                e = etree.SubElement(fx, NS + "ForcedLTP")
                e.text = ",".join(str(c) for c in channels)
                etree.indent(fx, space=" ", level=1)
                return
        raise ValueError(f"no fixture {fixture_id}")

    def set_gm_all_channels(self):
        gm = self.root.find(f"{NS}VirtualConsole/{NS}Properties/{NS}GrandMaster")
        gm.set("ChannelMode", "All")

    def add_group(self, name, heads):
        """heads: [(fixture_id, head_index)] laid out left to right on one row."""
        for g in self.eng.findall(NS + "FixtureGroup"):
            if g.findtext(NS + "Name") == name:
                gid = g.get("ID"); g.getparent().remove(g); break
        else:
            ids = [int(g.get("ID")) for g in self.eng.findall(NS + "FixtureGroup")]
            gid = str(max(ids) + 1 if ids else 0)
        g = etree.Element(NS + "FixtureGroup", ID=gid)
        etree.SubElement(g, NS + "Name").text = name
        etree.SubElement(g, NS + "Size", X=str(len(heads)), Y="1")
        for x, (fx, hd) in enumerate(heads):
            etree.SubElement(g, NS + "Head", X=str(x), Y="0", Fixture=str(fx)).text = str(hd)
        last = self.eng.findall(NS + "Fixture")[-1]
        others = self.eng.findall(NS + "FixtureGroup")
        (others[-1] if others else last).addnext(g)
        etree.indent(g, space=" ", level=1)
        g.tail = "\n  "
        return gid

    def add_rgbmatrix(self, name, gid, algorithm, colors, properties=None, duration_ms=500,
                      path="", fade_ms=0):
        """algorithm: RGB script name (script=True) or None for Plain color. colors: ['#rrggbb', ...]."""
        f = self._new("RGBMatrix", name, path)
        etree.SubElement(f, NS + "Speed", FadeIn=str(fade_ms), FadeOut="0", Duration=str(duration_ms))
        etree.SubElement(f, NS + "Direction").text = "Forward"
        etree.SubElement(f, NS + "RunOrder").text = "Loop"
        if algorithm is None:
            etree.SubElement(f, NS + "Algorithm", Type="Plain")
        else:
            etree.SubElement(f, NS + "Algorithm", Type="Script").text = algorithm
        for i, c in enumerate(colors):
            etree.SubElement(f, NS + "Color", Index=str(i)).text = str(0xff000000 | int(c[1:], 16))
        etree.SubElement(f, NS + "ControlMode").text = "RGB"
        etree.SubElement(f, NS + "FixtureGroup").text = str(gid)
        for k, v in (properties or {}).items():
            etree.SubElement(f, NS + "Property", Name=k, Value=str(v))
        return self._finish(f)

    # ---- palette engine -----------------------------------------------------

    def _vc_next_id(self):
        vc = self.root.find(NS + "VirtualConsole")
        return max(int(e.get("ID")) for e in vc.iter() if e.get("ID") is not None and e.get("Caption") is not None) + 1

    def _palette_frame(self):
        vc = self.root.find(NS + "VirtualConsole")
        for fr in vc.iter(NS + "Frame"):
            if fr.get("Caption") == "Palette engine":
                return fr
        top = vc.find(NS + "Frame")
        fr = etree.SubElement(top, NS + "Frame", Caption="Palette engine", ID=str(self._vc_next_id()))
        ap = etree.SubElement(fr, NS + "Appearance")
        for k, v in (("FrameStyle", "Sunken"), ("ForegroundColor", "Default"), ("BackgroundColor", "Default"),
                     ("BackgroundImage", "None"), ("Font", "Default")):
            etree.SubElement(ap, NS + k).text = v
        etree.SubElement(fr, NS + "WindowState", Visible="True", X="10", Y="680", Width="1400", Height="380")
        for k, v in (("AllowChildren", "True"), ("AllowResize", "True"), ("ShowHeader", "True"),
                     ("ShowEnableButton", "False"), ("Collapsed", "False"), ("Disabled", "False")):
            etree.SubElement(fr, NS + k).text = v
        return fr

    def add_palette_matrix_widget(self, fid, with_color2=True, follow=None):
        """Animation widget for RGB matrix `fid`: column 2 pads set Color1, column 3 pads set Color2.

        with_color2=False for looks whose second color is fixed (white): only Color1 follows the palette.
        follow: explicit [(palette column slot, matrix color slot)], e.g. [(2, 1)] = C3 pads set Color1.
        QLC+ 4.14.1 (Qt6) drops script colors when it clones the algorithm for playback, so two-color
        RGB scripts render black; a Plain matrix whose Color1 follows the secondary column works.
        Pad LED (Stephan 2026-12-17): bright and steady when selected, darkest shade (+4) when not.
        QLC+ sends this feedback with the Upper params in both states, so it can't blink without the idle pads blinking too.
        """
        fr = self._palette_frame()
        name = next(f.get("Name") for f in self._funcs() if f.get("ID") == str(fid))
        keep_id = None
        for m in fr.findall(NS + "Matrix"):
            if m.get("Caption") == name:      # re-run: replace in place, keep its widget ID
                keep_id = m.get("ID"); fr.remove(m)
        m = etree.SubElement(fr, NS + "Matrix", Caption=name, ID=keep_id or str(self._vc_next_id()))
        etree.SubElement(m, NS + "WindowState", Visible="True", X="10", Y="30", Width="220", Height="160")
        ap = etree.SubElement(m, NS + "Appearance")
        for k, v in (("FrameStyle", "Sunken"), ("ForegroundColor", "Default"), ("BackgroundColor", "Default"),
                     ("BackgroundImage", "None"), ("Font", "Default")):
            etree.SubElement(ap, NS + k).text = v
        etree.SubElement(m, NS + "Function", ID=str(fid), InstantApply="true")
        if follow is None:
            follow = [(1, 1), (2, 2)] if with_color2 else [(1, 1)]
        target = dict(follow)
        cid = 1   # ID 0 is the input slot of the widget's own slider: a preset there would start the matrix
        for p in PALETTES:
            ch = str(pad_channel(p["col"], p["row"]))
            if p["slot"] not in target:
                continue
            for ty, col in [("Color%d" % target[p["slot"]], p["color"])]:
                c = etree.SubElement(m, NS + "Control", ID=str(cid)); cid += 1
                etree.SubElement(c, NS + "Type").text = ty
                etree.SubElement(c, NS + "Color").text = col
                etree.SubElement(c, NS + "Input", Universe="0", Channel=ch,
                                 LowerValue=str(p["led"] + 4), UpperValue=str(p["led"]), MonitorValue=str(p["led"]),
                                 LowerParams="6", UpperParams="6", MonitorParams="6")
        # palette driver: a chaser on the loopback universe "presses" these (see build/70_palette_chaser.py)
        # two driver sets (mono chaser: ch 0-15, complementary chaser: ch 16-31), each 8 primary + 8 secondary
        for base in (0, 16):
            for slot, cslot in follow:
                for k, (_, color, _) in enumerate(PRIMARY_DRIVER):
                    c = etree.SubElement(m, NS + "Control", ID=str(cid)); cid += 1
                    etree.SubElement(c, NS + "Type").text = f"Color{cslot}"
                    etree.SubElement(c, NS + "Color").text = color
                    etree.SubElement(c, NS + "Input", Universe=DRIVER_UNIVERSE, Channel=str(base + (slot - 1) * 8 + k))
        self._layout_palette_widgets(fr)
        etree.indent(fr, space=" ", level=3)
        self._release_palette_pads()
        return m.get("ID")

    def _layout_palette_widgets(self, fr):
        """Six widgets per row, frame tall enough to show them all (a QLC+ save once stacked them out of view)."""
        ms = fr.findall(NS + "Matrix")
        for n, m in enumerate(ms):
            ws = m.find(NS + "WindowState")
            ws.set("X", str(10 + (n % 6) * 230)); ws.set("Y", str(30 + (n // 6) * 170))
        fr.find(NS + "WindowState").set("Height", str(40 + ((len(ms) + 5) // 6) * 170))

    def _release_palette_pads(self):
        """Palette pads are driven by the Animation widgets; the grid buttons must not grab the note."""
        chans = {str(pad_channel(p["col"], p["row"])): p for p in PALETTES}
        for b in grid_frame(self.root).findall(NS + "Button"):
            inp = b.find(NS + "Input")
            if inp is not None and inp.get("Channel") in chans:
                fn = b.find(NS + "Function")
                cur = next((f for f in self._funcs() if f.get("ID") == fn.get("ID")), None)
                if cur is None or cur.get("Path") != "APC grid/Empty pads":
                    continue     # already wired on purpose (build/70: the pad's button stops the palette chasers)
                p = chans[inp.get("Channel")]
                b.remove(inp)
                b.set("Caption", ("Primary " if p["slot"] == 1 else "Secondary ") + p["name"])
                fn = b.find(NS + "Function")
                old = fn.get("ID")
                fn.set("ID", "4294967295")
                for f in self._funcs():
                    if f.get("ID") == old and f.get("Path") == "APC grid/Empty pads":
                        prev = f.getprevious(); prev.tail = f.tail; self.eng.remove(f)

    def remove_functions(self, ids):
        """Delete functions; pads that played them go back to dark placeholders, speed dial entries go."""
        ids = {str(i) for i in ids}
        for f in list(self._funcs()):
            if f.get("ID") in ids:
                prev = f.getprevious(); prev.tail = f.tail; self.eng.remove(f)
        dial = self.root.find(".//" + NS + "SpeedDial")
        for fn in dial.findall(NS + "Function"):
            if fn.text.strip() in ids:
                dial.remove(fn)
        for b in grid_frame(self.root).findall(NS + "Button"):
            fn, inp = b.find(NS + "Function"), b.find(NS + "Input")
            if fn is not None and fn.get("ID") in ids:
                if inp is None:
                    fn.set("ID", "4294967295"); continue
                ch = int(inp.get("Channel")) - 128
                col, row = ch % 8 + 1, ch // 8 + 1
                fn.set("ID", self.add_scene(f"Empty C{col}R{row}", {5: {0: 0}}, "APC grid/Empty pads"))
                for k in ("Lower", "Upper", "Monitor"):
                    inp.set(k + "Value", "0"); inp.set(k + "Params", "0")

    def add_script(self, name, lines, path=""):
        f = self._new("Script", name, path)
        etree.SubElement(f, NS + "Speed", FadeIn="0", FadeOut="0", Duration="0")
        etree.SubElement(f, NS + "Direction").text = "Forward"
        etree.SubElement(f, NS + "RunOrder").text = "SingleShot"
        set_script_lines(f, lines)
        return self._finish(f)

    def clear_pad(self, col, row):
        """Unmap a pad: it gets a dark placeholder again (its function is kept)."""
        ch = str(pad_channel(col, row))
        for b in grid_frame(self.root).findall(NS + "Button"):
            inp = b.find(NS + "Input")
            if inp is not None and inp.get("Channel") == ch:
                fn = b.find(NS + "Function")
                cur = next((f for f in self._funcs() if f.get("ID") == fn.get("ID")), None)
                if cur is not None and cur.get("Path") == "APC grid/Empty pads":
                    return
                fn.set("ID", self.add_scene(f"Empty C{col}R{row}", {5: {0: 0}}, "APC grid/Empty pads"))
                for k in ("Lower", "Upper", "Monitor"):
                    inp.set(k + "Value", "0"); inp.set(k + "Params", "0")
                return
        raise ValueError(f"no pad at column {col}, row {row}")

    def add_loopback_universe(self, uid, name):
        """Universe whose output feeds straight back in as input (QLC+ Loopback plugin, line = uid)."""
        iom = self.eng.find(NS + "InputOutputMap")
        for u in iom.findall(NS + "Universe"):
            if u.get("ID") == str(uid):
                iom.remove(u)
        u = etree.SubElement(iom, NS + "Universe", Name=name, ID=str(uid))
        etree.SubElement(u, NS + "Input", Plugin="Loopback", UID=f"Loopback {int(uid) + 1}", Line=str(uid))
        etree.SubElement(u, NS + "Output", Plugin="Loopback", UID=f"Loopback {int(uid) + 1}", Line=str(uid))
        etree.indent(iom, space=" ", level=2)

    def add_fixture(self, fid, name, universe, address, channels, manufacturer="Generic", model="Generic"):
        for fx in self.eng.findall(NS + "Fixture"):
            if fx.findtext(NS + "ID") == str(fid):
                prev = fx.getprevious(); prev.tail = fx.tail; self.eng.remove(fx)
        fx = etree.Element(NS + "Fixture")
        for k, v in (("Manufacturer", manufacturer), ("Model", model), ("Mode", f"{channels} Channel"),
                     ("ID", fid), ("Name", name), ("Universe", universe), ("Address", address),
                     ("Channels", channels)):
            etree.SubElement(fx, NS + k).text = str(v)
        last = self.eng.findall(NS + "Fixture")[-1]
        last.addnext(fx)
        etree.indent(fx, space=" ", level=1)
        fx.tail = last.tail

    def assign_button(self, channel, fid, lower="0", upper="5"):
        """Map a single-color APC button (bottom row or right column) to a function; upper 5 = blink."""
        for b in self.root.find(NS + "VirtualConsole").iter(NS + "Button"):
            inp = b.find(NS + "Input")
            if inp is not None and inp.get("Channel") == str(channel):
                b.find(NS + "Function").set("ID", str(fid))
                inp.set("LowerValue", lower); inp.set("UpperValue", upper); inp.set("MonitorValue", upper)
                return b
        raise ValueError(f"no button on input {channel}")

    def sync_bpm_defaults(self):
        """Every function on the speed dial starts at its multiplier x 500 ms (120 BPM) until the first tap."""
        factor = {4: 0.25, 5: 0.5, 6: 1, 7: 2, 8: 4, 9: 8, 10: 16}
        funcs = {f.get("ID"): f for f in self._funcs()}
        for e in self.root.find(".//" + NS + "SpeedDial").findall(NS + "Function"):
            fn, m = funcs.get(e.text.strip()), int(e.get("Duration"))
            if fn is not None and m in factor and fn.get("Name") != "Metronome Lights":
                fn.find(NS + "Speed").set("Duration", str(int(500 * factor[m])))

    def save(self):
        self.sync_bpm_defaults()
        save(self.tree, self.path)
        sync_stop_scripts.sync(self.path)
