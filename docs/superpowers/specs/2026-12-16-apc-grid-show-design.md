# New APC grid show: design

Date: 2026-12-16 · Owner: Stephan · Status: draft, waiting for Stephan's review

## Why

The old show was built for a bigger rig (Phantoms, Derbies, Bee Eye, fogger) and had a crowded APC layout. Stephan now DJs club and party gigs and runs the lights himself, between mixes, with fewer fixtures. He wants a show he can play from the APC mini mk2 with very few, predictable moves.

## Goals

- One 8x8 pad grid that reads at a glance: **energy goes from calm (bottom row) to wild (top row)** in every column.
- **Column 1** holds 8 combos, one per energy level. A combo is a chaser of collections; a collection stacks sub chasers.
- **Columns 2 to 8** hold palettes and sub chasers (one fixture, one layer each). Full layout and rules: `docs/brainstorm/2026-12-16-chaser-ideas.md`.
- Most chasers follow the BPM tapped on Shift. Slow, mood-type chasers may run on their own timing.
- Keep what works today: the right-hand scene buttons as a visual BPM metronome and Shift as the BPM tap.

## Where it runs

- **Now:** the skeleton is built and jammed on Stephan's Windows PC (checkout at C:\QLC4), with QLC+ 4.14.
- **Eventually:** a **Raspberry Pi 3 B** (1 GB RAM, 4x 1.2 GHz) runs the show at gigs, with the APC and the DMX dongle plugged into it.

What that means for the build:
- Keep CPU use low. Prefer simple chasers and scenes; use few RGB Matrix scripts running at once, and test the busiest set piece on the Pi early.
- Nothing in the show may depend on Windows: no Windows paths, no Windows-only plugins. Custom fixture files must be installable on Linux too (in QLC+'s user fixtures folder).
- The Pi must run the same QLC+ version as the PC (4.14), or the show file must be checked on the Pi's version.
- The Pi likely runs without a screen, so the APC must be enough to run the whole show. QLC+'s web interface can serve as a backup.
- Input/output names (APC, FT232R) may differ on Linux, so the universe patch will need redoing on the Pi.

## Non-goals (for now)

- No use for the 9 faders. They stay free as room to grow.
- No reuse of the old functions. Everything is built fresh.
- No automatic or audio-triggered look changes.

## Anti-goals

- A layout Stephan has to look at closely or remember by heart mid-set.
- Pads that silently fight each other over the same fixture.

## Hardware (confirmed 2026-12-16)

| Fixture | DMX address | Mode | Grid columns |
|---|---|---|---|
| 2x Eurolite LED PIX-144 (A and B, always used together) | 68 and 301 | 48CH | 4, 5, 6, 7 |
| beamZ PS10W "discospot" (always aimed at the disco ball) | 141 | 7CH | 8 |
| Betopper L1015 moving beam bar | 148 | 43CH | none: out of scope until further notice |

Controller: Akai APC mini mk2. DMX: FT232R USB dongle (Pro Rx/Tx mode). One universe. PR 1 already removed the fixtures he no longer owns.

## APC layout (revised 2026-12-16)

```
row  C1      C2        C3             C4          C5                   C6            C7                  C8
 8   combo   Magenta   ·              ·           Comet bounce         ·             ·                   Hardware strobe White
 7   combo   Purple    ·              Sparkle     Bounce               White accent  ·                   ·
 6   combo   Blue      Blue-orange    Full flash  Mirror out           Swap          ·                   ·
 5   combo   Cyan      ·              Odd-even    Mirror in            Roll          Breathing*          Flash White-palette
 4   combo   Green     Green-magenta  Build-up    B to A               Per bar       Pair fade*          Flash Palette color
 3   combo   Yellow    Yellow-purple  Outside-in  A to B               Alternating   Journey             Flash White
 2   combo   Orange    ·              Bar swap    Each bar leftward    Halves        Independent static  On Palette color
 1   combo   Red       Red-cyan       Half swap   Each bar rightward   Mono          Together static     On White
     stop    stop      stop           stop        stop                 stop          stop                stop
fader -      -         -              speed       speed                speed         speed               speed     (fader 9 = grand master)
```
C1 Combos · C2-C3 Palettes · C4 PIX Shapes · C5 PIX Runs · C6 PIX Colors · C7 PIX Washes · C8 Discospot. \* to refine: wash or effect.

- **Pads**: one sub chaser each, toggling on and off. Rows go from calm (1) to wild (8).
- **Combos (C1)**: the row sets the speed. Pressing a sub pad while a combo runs adds it on top; the combo keeps stepping.
- **Sub columns (C4-C8)**: the column's fader sets the speed, within that type's allowed speeds.
- **Palettes (C2-C3)**: one active palette at a time. All color patterns, including those inside combos, follow it. Each palette pad shows the palette's first color; the active one is bright.
- **PIX layers**: shapes and runs use the per-pixel dimmer channels, colors use RGB, so a shape masks the color pattern. A color pattern with no shape running lights all pixels.
- **Bottom row buttons**: each stops everything in the column above it.
- **Right-hand scene buttons**: visual metronome, restored (it now starts when the show loads).
- **Shift (bottom right)**: tap tempo.
- **Pad LEDs**: programmed pads glow at 10% when off and 100% when running. Pads with nothing on them stay dark (Stephan: even the dimmest level is bright in a dark room).

## Pad overview

`PADS.md` (table) and `grid.html` (visual APC map) list every programmed pad. Both are generated from the show file by `tools/make_pad_map.py`, so rerun it after each change.

## Approaches considered

1. **Skeleton first, then jam (chosen).** Claude builds the empty grid and its wiring in the workspace file. Stephan and Claude then fill pads together: Claude edits the file, Stephan tests on hardware. This fits Stephan's wish to discover details while programming.
2. Generator script that builds the whole show from a pad list. Rejected: it fights the hand tweaks Stephan makes in the QLC+ editor.
3. Stephan builds it in QLC+ with Claude advising. Rejected: slower, and Claude can make the repetitive wiring changes reliably.

## Build phases

**Phase 1: skeleton**
- Remove all remaining old functions and Virtual Console widgets, except the metronome (chaser "Metronome Lights", its 8 scenes on the NOOP fixture, the 8 right-hand buttons) and the tap speed dial.
- Create a 9x8 Virtual Console layout: 64 pad buttons plus 8 stop buttons, laid out like the APC, captioned and mapped to their MIDI inputs.
- Wire each bottom button to stop its column.
- Set up LED feedback (off, running, started-by-column-1) for each pad.
- Fix the duplicate input mapping on "Button 42", which shares the metronome's button 4 input.

**Phase 2: fill the grid (together, iterative)**
- Design the PIX, PS10W and Betopper chasers per column and row, calm to wild.
- Build the 8 column 1 set pieces out of them.
- Add the beat-based chasers to the tap speed dial; leave the slow ones out.

## Technical notes for the builder

- QLC+ 4.14 MIDI input numbers for the APC mini mk2 (seen in the current file): notes are 128 + note number. Pad at column c, row r (row 1 = bottom) is input channel **128 + (r-1)*8 + (c-1)**, so 128 is bottom left and 191 top right. Bottom row buttons are notes 100-107, so **228-235**. Right-hand scene buttons are **240-247** (metronome). Shift is **250** (tap). Faders are CC 48-56.
- Pad feedback in the current file uses `LowerValue/UpperValue/MonitorValue` for the color index and `LowerParams/UpperParams/MonitorParams` for the MIDI channel, which on the mk2 sets brightness or blink. Example from today's file: `<Input Universe="0" Channel="187" LowerValue="24" UpperValue="24" MonitorValue="24" LowerParams="6" UpperParams="14" MonitorParams="6"/>`.
- Feedback values are QLC+ color-table values, which QLC+ halves to get the MIDI velocity. Use the even numbers from QLC+'s APC mini mk2 profile: 6 = white, 10 = red, 18 = orange, 24 = yellow, 42 = green, and so on. `*Params` 0-6 = 10%-100% brightness, 7-10 = pulsing, 11-15 = blinking. The bottom-row and right-hand buttons are single-color: 0 = off, 3 = on, 5 = blink.
- A pad must have a function, or QLC+ ignores presses and sends no feedback for it. A Scene with no values stops right away, so placeholders write 0 to the unused NOOP channel.
- The **monitor** feedback value is what a pad shows when its function was started by something else (such as a column 1 collection). This is how "light up its parts" works.
- BPM sync today: the speed dial "Duration" has the tap on input 250 and a list of functions whose duration it sets. A chaser follows the BPM only if it's on that list.
- Watch for this when column 1 is a Collection: stopping the collection stops its children, and pressing a child pad while the collection runs may behave unexpectedly. Test this early in phase 1 with two dummy chasers.

## Change log

- 2026-12-16: column 8 was briefly reserved for a metronome. Replaced by the revised layout: the metronome goes back to the right-hand buttons, and column 8 is the discospot.

- 2026-12-16: faders under columns 4-8 stay unused (QLC+ can't change speed from a fader and keep the tapped BPM). Each sub pad has one fixed speed that follows the tap: colors 2 beats, flash shapes 1 beat, runs and discospot flashes half a beat, pair fade and breathing 4 beats.
- 2026-12-16: built columns 2-8 (plan: docs/superpowers/plans/2026-12-16-palettes-and-sub-columns.md). PIX head dimmers are forced LTP over a full-dimmer base that starts on load with the metronome, so shapes mask colors; the grand master acts on all channels. Palettes drive hidden Animation widgets ("Palette engine" frame). Roll and White accent need _RGBScripts/install.bat.

- 2026-12-16 (evening): Stephan zoomed out, since there were too many permutations for the pads. Column 1 now has 8 combos from calm to wild. Columns 4-8 are unmapped, but their functions stay as building blocks. Palette pads stay. Approved combo design: each combo is a Script that plays a pre-shuffled list of looks (Collections) and loops. Each look lasts 4, 8 or 16 bars, counted by SingleShot timer chasers on the speed dial (16 beats per step), so lengths follow the Shift tap. Wilder combos change faster and have more contrast (dark looks, flashes). The discospot is mostly off with solo moments, and never flashes or strobes in combos 1-5. Combo 8 has a 1-bar strobe burst look. Journey is not used, so combos always respect the palette. No MIDI clock (Stephan doesn't want to connect DJ software). Built by build/50_combos.py.

## Open, to decide while programming together

- Can more than one pad run at once within a column, or within one fixture's columns?
- What the 4 PIX columns and the 2 Betopper columns each stand for (for example color vs. pattern vs. movement).
- Which chasers stay off the BPM sync.
- LED color convention for multi-color looks.

## Calls Claude made (check these)

- Both PIX bars are programmed as one unit. Different patterns on A and B are still possible inside one chaser.
- Pressing a pad toggles it on and off.
- The bottom row stop buttons also cover column 1, where they stop the running set piece.
