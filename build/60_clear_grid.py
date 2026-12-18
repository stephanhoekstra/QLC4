"""Clear column 1 and columns 4-8 (Stephan 2026-12-17). Palettes on columns 2-3 stay.
Functions stay in the workspace as a library; from now on pads are mapped one at a time while jamming.
Usage: python build/60_clear_grid.py [Hidden-Workspace.qxw]
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from jam import Show


def main(path):
    show = Show(path)
    for col in (1, 4, 5, 6, 7, 8):
        for row in range(1, 9):
            show.clear_pad(col, row)
    show.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Hidden-Workspace.qxw")
