"""Rewrite the 'Stop column N' scripts so each stops every function on its column's pads.

Run after assigning functions to pads. Usage: python tools/sync_stop_scripts.py [Hidden-Workspace.qxw]
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lxml import etree
from qlcws import NS, load, save, set_script_lines, column_pad_functions


def sync(path):
    tree = load(path); root = tree.getroot()
    scripts = {f.get("Name"): f for f in root.find(NS + "Engine").findall(NS + "Function")
               if f.get("Type") == "Script"}
    for col, ids in column_pad_functions(root).items():
        s = scripts[f"Stop column {col}"]
        lines = [f"// Stops every pad function in column {col}. Kept in sync by tools/sync_stop_scripts.py"]
        lines += [f"stopfunction:{i}" for i in ids]
        set_script_lines(s, lines)
        etree.indent(s, space=" ", level=2)
    save(tree, path)


if __name__ == "__main__":
    sync(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
