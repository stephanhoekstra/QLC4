"""Shared helpers for reading/writing the QLC+ workspace."""
from urllib.parse import quote, unquote
from lxml import etree

NS = "{http://www.qlcplus.org/Workspace}"
NONE_ID = "4294967295"


def load(path):
    return etree.parse(path, etree.XMLParser(remove_blank_text=False))


def save(tree, path):
    body = etree.tostring(tree.getroot(), encoding="unicode")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE Workspace>\n' + body + "\n")


def tag(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


def pad_channel(col, row):
    """APC mini mk2 pad -> QLC+ input channel. row 1 = bottom."""
    return 128 + (row - 1) * 8 + (col - 1)


def stop_channel(col):
    return 228 + (col - 1)


def script_lines(func):
    return [unquote(c.text or "") for c in func.findall(NS + "Command")]


def set_script_lines(func, lines):
    for c in func.findall(NS + "Command"):
        func.remove(c)
    for ln in lines:
        etree.SubElement(func, NS + "Command").text = quote(ln, safe="")


def grid_frame(root):
    for fr in root.find(NS + "VirtualConsole").iter(NS + "Frame"):
        if fr.get("Caption") == "APC grid":
            return fr
    return None


def column_pad_functions(root):
    """{col: [function ids on that column's pads]} from the APC grid frame."""
    out = {c: [] for c in range(1, 9)}
    fr = grid_frame(root)
    if fr is None:
        return out
    for b in fr.findall(NS + "Button"):
        cap = b.get("Caption", "")
        col = b.get("ID") and _pad_col(b)
        if col:
            fn = b.find(NS + "Function")
            if fn is not None and fn.get("ID") not in (None, NONE_ID):
                out[col].append(fn.get("ID"))
    return out


def _pad_col(button):
    inp = button.find(NS + "Input")
    if inp is None:
        return None
    ch = int(inp.get("Channel"))
    if 128 <= ch <= 191:
        return (ch - 128) % 8 + 1
    return None
