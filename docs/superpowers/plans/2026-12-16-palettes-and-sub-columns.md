# Palettes and Sub Columns Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fill APC columns 2 to 8 (palettes, PIX shapes, runs, colors, washes, discospot) and bring the right-side metronome back, so Stephan can test the sub columns on his hardware.

**Architecture:** Everything is generated into `Hidden-Workspace.qxw` by Python build scripts on top of `tools/jam.py`. Shapes and runs are Sequences on the PIX head dimmers. Colors, washes and the palette-colored discospot looks are RGB Matrix functions; one hidden Animation (VCMatrix) widget per matrix holds 24 color presets (Color1 and Color2 for each of the 12 palettes), and every preset is mapped to its palette pad, so one palette press recolors every matrix live. The PIX head dimmers are forced to LTP with a full-dimmer base scene started on load, so a running shape overrides the base (shape masks color) and stopping it shows all pixels again.

**Tech Stack:** Python 3 + lxml, pytest; QLC+ 4.14 workspace XML; built-in RGB scripts (Alternate, Plain color) plus custom scripts in `_RGBScripts/` where no built-in fits.

**Spec:** `docs/superpowers/specs/2026-12-16-apc-grid-show-design.md`, with the mapping in `docs/brainstorm/2026-12-16-chaser-ideas.md`.

## Global Constraints

- QLC+ 4.14, nothing Windows-specific (eventual target Raspberry Pi 3 B); keep functions light (Sequences over chasers of scenes).
- Names: full words, order Fixture Layer Pattern Color Speed (e.g. *PIX Shape Odd-even 1 beat*).
- Pad feedback: profile color-table values; idle LowerParams 0, active Upper/Monitor Params 6; empty pads stay 0/0/0.
- Faders: unused (Stephan, 2026-12-16). Fader 9 stays grand master. Each sub pad gets one fixed speed that follows the Shift tap.
- Fixed speeds (SpeedDial multiplier index): colors 2 beats (7), flash shapes 1 beat (6), runs half beat (5), discospot flashes half beat (5), pair fade and breathing 4 beats (8), static washes none, journey Free (not on the dial), hardware strobe = fixture strobe channel.
- One active palette; single-color palettes use the same color at about 30% as Color2.
- Betopper out of scope. Combos (column 1) are not part of this plan.

## Palettes

| Pad | Palette | Color1 | Color2 | Pad LED |
|---|---|---|---|---|
| C2R1 | Red | #ff0000 | #4d0000 | 10 |
| C2R2 | Orange | #ff6000 | #4d1d00 | 18 |
| C2R3 | Yellow | #ffc000 | #4d3a00 | 24 |
| C2R4 | Green | #00ff00 | #004d00 | 42 |
| C2R5 | Cyan | #00ffff | #004d4d | 74 |
| C2R6 | Blue | #0000ff | #00004d | 90 |
| C2R7 | Purple | #8000ff | #26004d | 98 |
| C2R8 | Magenta | #ff00ff | #4d004d | 106 |
| C3R1 | Red-cyan | #ff0000 | #00ffff | 10 |
| C3R3 | Yellow-purple | #ffc000 | #8000ff | 24 |
| C3R4 | Green-magenta | #00ff00 | #ff00ff | 42 |
| C3R6 | Blue-orange | #0000ff | #ff6000 | 90 |

Matrices whose look is "palette + white" (White accent, Discospot Flash White-palette) take Color1 = palette Color1 and Color2 = #ffffff from every preset.

## Review Focus

- Shape stopped while a color runs: all 16 pixels must light again (base dimmer under LTP). Hardware test in Task 1.
- Grand master must still dim the PIX after the dimmers go LTP: set the grand master to act on all channels. Hardware test in Task 1.
- Palette pressed while no color pad runs: the next color pad must start in that palette (presets persist on the stopped matrix). Hardware test in Task 2.
- Palette pad LEDs: all presets on one note send identical feedback, so the LED shows the active palette bright and the rest dim; before the first press all are dim. `test_palette_feedback_identical`.
- Stop column scripts must not stop the base dimmer scene or the metronome. `test_stop_scripts_skip_base`.

---

### Task 1: Foundations and a one-pad spike (hardware test gate)

**Files:**
- Modify: `tools/jam.py`, `tools/check_workspace.py`
- Create: `build/foundation.py`, `tests/test_foundation.py`

**Interfaces:**
- Produces in `Show`: `set_startup(fid)`, `add_group(name, heads: list[(fixture_id, head)])  -> gid` (16x1 for PIX, 1x1 for Discospot), `force_ltp(fixture_id, channels)`, `set_gm_all_channels()`, `add_rgbmatrix(name, gid, algorithm, colors, properties, path) -> fid`, `add_palette_matrix_widget(fid, palettes)` (hidden Animation widget with 24 Color1/Color2 controls, inputs on the palette notes, feedback Lower=LED/Params 0, Upper=LED/Params 6), `PALETTES` table above in `tools/palettes.py`.
- `check_workspace.py`: allow the same note on many VCMatrix controls only when it is a palette note; report missing RGB Matrix groups and VCMatrix function refs.

- [ ] **Step 1:** Write `tests/test_foundation.py`: after `build/foundation.py` the workspace has startup function = a collection holding chaser 17 (metronome) and "PIX Base Dimmers Full"; ForcedLTP lists channels 0,6,...,42 on fixtures 3 and 6; group "PIX bars" has 16 heads in order A1..A8, B1..B8; `check_workspace.check()` returns no problems; `test_stop_scripts_skip_base`.
- [ ] **Step 2:** Run `pytest tests/test_foundation.py -v`, expect FAIL.
- [ ] **Step 3:** Implement the helpers, then `build/foundation.py`: startup collection, LTP dimmers, base scene, grand master on all channels, palette widgets for Red (C2R1) and Blue (C2R6) only, *PIX Color Mono 2 beats* on C6R1, *PIX Shape Full flash 1 beat* on C4R6. Remove the three old jams (their pads are reassigned).
- [ ] **Step 4:** Run the tests, expect PASS; run `python tools/check_workspace.py Hidden-Workspace.qxw`, expect OK.
- [ ] **Step 5:** Commit, push, pull on the PC. **Stephan tests:** metronome blinks with the tap; C6R1 lights all pixels red; C2R6 turns them blue live; C4R6 flashes them on the beat; stopping C4 shows all pixels again; fader 9 dims everything. Stop here if any fails.

### Task 2: All palettes, PIX colors (C6) and washes (C7)

**Files:** Create `build/colors.py`, `_RGBScripts/*.js` (Halves, Per bar, Roll, White accent, Breathing if no built-in fits), `_RGBScripts/install.bat`; Test `tests/test_colors.py`.

- [ ] **Step 1:** Tests: all 12 palette notes drive 24 controls in every palette matrix; C6 rows 1-7 and C7 rows 1-5 hold functions named per the Global Constraints; Journey has no palette widget; `test_palette_feedback_identical`; check passes.
- [ ] **Step 2:** Run, expect FAIL. **Step 3:** Implement (Mono = Plain color; Alternating, Swap = Alternate; static washes = Plain color / Alternate with no step change; Journey = built-in color fade, Free). **Step 4:** Run, expect PASS. **Step 5:** Commit.

### Task 3: PIX shapes (C4) and runs (C5)

**Files:** Create `build/shapes_runs.py`; Test `tests/test_shapes_runs.py`.

- [ ] **Step 1:** Tests: C4 rows 1-7, C5 rows 1-8 are Sequences touching only PIX dimmer channels; step counts: Half swap 2, Bar swap 2, Outside-in 4, Build-up 4 (fills over 4 beats), Odd-even 2, Full flash 2, Sparkle 8 (3 random pixels per step, fixed seed), each-bar runs 8, A-to-B and B-to-A 16, mirror in/out 4, bounce 30, comet bounce 30 with 2 trailing pixels at 50% and 20%.
- [ ] **Step 2-5:** Run fail, implement, run pass, commit.

### Task 4: Discospot (C8)

**Files:** Create `build/discospot.py`; Test `tests/test_discospot.py`.

- [ ] **Step 1:** Tests: R1 On White (scene: dimmer 255, W 255), R2 On Palette color and R4 Flash Palette color and R5 Flash White-palette are RGB Matrices on group "Discospot" with palette widgets, R3 Flash White (Sequence, half beat), R8 Hardware strobe White (scene, strobe channel at a fast value, W 255); R6, R7 stay empty.
- [ ] **Step 2-5:** Run fail, implement, run pass, commit.

### Task 5: Check, overview, hand over

- [ ] Run all tests and `check_workspace.py`; regenerate `PADS.md` and `grid.html` with `tools/make_pad_map.py`; copy them to `/mnt/project-files/overview/`; update the spec change log (faders unused, fixed speeds, LTP dimmers); commit, push, pull on the PC; Stephan tests columns 2 to 8.
