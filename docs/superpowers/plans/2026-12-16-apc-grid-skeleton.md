# APC grid skeleton: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn Hidden-Workspace.qxw into an empty, fully wired 8x8 APC grid (phase 1 of the spec), ready to fill with chasers.

**Architecture:** A checker (`tools/check_workspace.py`) defines what a valid show is and stays useful during jamming. A one-shot script (`tools/build_skeleton.py`) rewrites the workspace once. A small helper (`tools/sync_stop_scripts.py`) regenerates the per-column stop scripts after pads get functions.

**Tech Stack:** Python 3 + lxml, QLC+ 4.14 workspace XML.

**Spec:** `docs/superpowers/specs/2026-12-16-apc-grid-show-design.md`

## Global Constraints

- QLC+ 4.14. XML must keep `<?xml version="1.0" encoding="UTF-8"?>` + `<!DOCTYPE Workspace>` header and LF endings.
- Pad input channel = `128 + (row-1)*8 + (col-1)`, row 1 = bottom. Stop buttons = `228..235`. Metronome = `240..247`. Tap = `250`.
- Nothing Windows-specific (Raspberry Pi 3 B target).
- Keep: fixtures, metronome (functions 13, 14, 15, 16, 140, 388, 389, 390 and chaser 17), metronome solo frame, speed dial "Duration" (tap on 250), grand master on CC 56.

## Review Focus

- Two widgets mapped to the same MIDI input (the "Button 42" bug): checker fails on duplicate input channels.
- A widget pointing at a missing function: checker fails.
- Stop script out of date after a pad gets a function: checker fails when a column's stop script doesn't stop every function on that column's pads.
- Speed dial pointing at deleted functions: checker fails.
- File won't open in QLC+: only Stephan can verify; reported as a manual test.

---

### Task 1: Workspace checker

**Files:** Create `tools/check_workspace.py`

**Interfaces:** Produces `check(path) -> list[str]` (empty = valid) and CLI `python tools/check_workspace.py Hidden-Workspace.qxw` (exit 1 on problems).

- [ ] Implement checks: missing function refs (chaser/collection steps, sequence BoundScene, VC button Function, CueList Chaser, SpeedDial Function); scenes/EFX on missing fixtures; duplicate VC input channels (except identical Tap/metronome pairs, none expected); for each column 1..8, stop script "Stop column N" contains `stopfunction:<id>` for every function on that column's pads.
- [ ] Run on current file: expected FAIL (duplicate 243 from Button 42, stop scripts missing).
- [ ] Commit.

### Task 2: Build the skeleton

**Files:** Create `tools/build_skeleton.py`; Modify `Hidden-Workspace.qxw`

- [ ] Delete all functions except the metronome set; drop fixture group "Techno Derbies"; prune SpeedDial to function 17.
- [ ] In VC frame "AKAI APC": remove every child except solo frame "Metronome"; set Multipage to 1 page. Remove frame "Virtual Buttons" children except SpeedDial "Duration".
- [ ] Add frame "APC grid" containing 64 pad buttons (caption `C<col>R<row>`, 60x60, Toggle, no function) and 8 buttons "Stop <col>" bound to Script functions "Stop column <col>".
- [ ] Pad feedback: unassigned pad `LowerValue=UpperValue=MonitorValue=3` (white), `LowerParams=0` (10%), `UpperParams=6` (100%), `MonitorParams=6`. Stop buttons same, color 5 (red).
- [ ] Run checker: expected PASS. Commit.

### Task 3: Stop-script sync helper

**Files:** Create `tools/sync_stop_scripts.py`

- [ ] Rewrites each "Stop column N" script body to one `stopfunction:<id>` line per function on that column's pads.
- [ ] Test: assign a dummy function to pad C2R1 in a temp copy, run checker (FAIL), run sync, checker PASS. Commit.

### Task 4: Hand over for hardware test

- [ ] Push branch; pull on the PC at C:\QLC4. Stephan opens it in QLC+ 4.14 and checks: grid shows dim white, pads light full when pressed, metronome and tap still work, stop buttons show red.
