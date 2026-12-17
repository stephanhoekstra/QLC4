"""Check Hidden-Workspace.qxw for broken references and APC mapping mistakes.

Usage: python tools/check_workspace.py [Hidden-Workspace.qxw]
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlcws import NS, NONE_ID, load, tag, script_lines, column_pad_functions, pad_channel
from palettes import PALETTES


def check(path):
    root = load(path).getroot()
    eng = root.find(NS + "Engine")
    probs = []
    funcs = {f.get("ID"): f for f in eng.findall(NS + "Function")}
    fixtures = {f.findtext(NS + "ID") for f in eng.findall(NS + "Fixture")}
    groups = {g.get("ID") for g in eng.findall(NS + "FixtureGroup")}
    for fid, f in funcs.items():
        name = f"{f.get('Type')} {fid} '{f.get('Name')}'"
        ty = f.get("Type")
        if ty in ("Chaser", "Collection"):
            for s in f.findall(NS + "Step"):
                if (s.text or "").strip() not in funcs:
                    probs.append(f"{name}: step points at missing function {s.text}")
        if ty == "Sequence" and f.get("BoundScene") not in funcs:
            probs.append(f"{name}: bound scene missing")
        if ty == "Scene":
            for v in f.findall(NS + "FixtureVal"):
                if v.get("ID") not in fixtures:
                    probs.append(f"{name}: uses missing fixture {v.get('ID')}")
        if ty == "EFX":
            for x in f.findall(NS + "Fixture"):
                if x.findtext(NS + "ID") not in fixtures:
                    probs.append(f"{name}: uses missing fixture {x.findtext(NS + 'ID')}")
        if ty == "RGBMatrix":
            g = f.findtext(NS + "FixtureGroup")
            if g != NONE_ID and g not in groups:
                probs.append(f"{name}: uses missing fixture group {g}")
    vc = root.find(NS + "VirtualConsole")
    seen = {}
    palette_owner = vc  # stands for "the palette engine" in duplicate reports
    palette_notes = {pad_channel(p["col"], p["row"]) for p in PALETTES}
    for w in vc.iter():
        t = tag(w)
        if t == "Button":
            fn = w.find(NS + "Function")
            if fn is not None and fn.get("ID") not in (None, NONE_ID) and fn.get("ID") not in funcs:
                probs.append(f"Button '{w.get('Caption')}': missing function {fn.get('ID')}")
        if t == "CueList":
            c = (w.findtext(NS + "Chaser") or "").strip()
            if c and c != NONE_ID and c not in funcs:
                probs.append(f"CueList '{w.get('Caption')}': missing chaser {c}")
        if t == "SpeedDial":
            for fn in w.findall(NS + "Function"):
                if (fn.text or "").strip() not in funcs:
                    probs.append(f"SpeedDial '{w.get('Caption')}': missing function {fn.text}")
        if t == "Matrix":
            fid = w.find(NS + "Function").get("ID")
            if fid not in funcs or funcs[fid].get("Type") != "RGBMatrix":
                probs.append(f"Animation '{w.get('Caption')}': function {fid} is not an RGB matrix")
        if t == "Input" and w.get("Channel") is not None:
            owner = w.getparent()
            if tag(owner) in ("Tap", "AbsoluteValue", "GrandMaster", "Previous", "Next", "Stop", "Playback"):
                owner = owner.getparent()
            key = (w.get("Universe"), w.get("Channel"))
            if tag(owner) == "Control":          # palette presets share their pad note on purpose
                owner = palette_owner
                if key[0] == "1":                # loopback palette driver
                    continue
                if int(key[1]) not in palette_notes:
                    probs.append(f"Animation preset on note {key[1]} is not a palette pad")
            if tag(owner) == "Button" and int(key[1]) in palette_notes and key[0] == "0":
                owner = palette_owner            # palette pad's own button (stops the palette chasers)
            if key in seen and seen[key] is not owner:
                probs.append(f"MIDI input {key[1]} mapped twice: '{seen[key].get('Caption', tag(seen[key]))}' and '{owner.get('Caption', tag(owner))}'")
            seen.setdefault(key, owner)
    # stop scripts
    stops = {f.get("Name"): f for f in funcs.values() if f.get("Type") == "Script"}
    for col, ids in column_pad_functions(root).items():
        s = stops.get(f"Stop column {col}")
        if s is None:
            probs.append(f"Stop script 'Stop column {col}' missing")
            continue
        have = {ln.split(":", 1)[1] for ln in script_lines(s) if ln.startswith("stopfunction:")}
        for i in ids:
            if i not in have:
                probs.append(f"'Stop column {col}' does not stop function {i} (run tools/sync_stop_scripts.py)")
    return probs


if __name__ == "__main__":
    p = check(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
    print("\n".join(p) if p else "OK")
    sys.exit(1 if p else 0)
