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
from qlcws import NS, load, save, grid_frame, pad_channel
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
        steps: list of {fixture_id: {channel: value}}; channels left out are 0.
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
            parts = []
            for fx in sorted(st):
                nz = [(c, v) for c, v in sorted(st[fx].items()) if v]
                if nz:
                    parts.append(f"{fx}:" + ",".join(f"{c},{v}" for c, v in nz))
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
                inp.set("LowerParams", "1"); inp.set("UpperParams", "6"); inp.set("MonitorParams", "6")
                # drop the pad's empty placeholder
                for f in self._funcs():
                    if f.get("ID") == old and f.get("Path") == "APC grid/Empty pads":
                        prev = f.getprevious(); prev.tail = f.tail; self.eng.remove(f)
                return
        raise ValueError(f"no pad at column {col}, row {row}")

    def follow_bpm(self, fid, multiplier_index=6):
        """multiplier_index: 4=1/4, 5=1/2, 6=1x, 7=2x, 8=4x beats per step."""
        dial = self.root.find(".//" + NS + "SpeedDial")
        for fn in dial.findall(NS + "Function"):
            if fn.text.strip() == str(fid):
                dial.remove(fn)
        last = dial.findall(NS + "Function")[-1]
        e = etree.Element(NS + "Function", FadeIn="0", FadeOut="0", Duration=str(multiplier_index))
        e.text = str(fid); e.tail = last.tail; last.tail = "\n     "
        last.addnext(e)

    def save(self):
        save(self.tree, self.path)
        sync_stop_scripts.sync(self.path)
