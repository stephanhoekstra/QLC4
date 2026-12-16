# Chaser ideas: brainstorm summary

2026-12-16 · Stephan + Claude · Input for mapping the APC grid. Nothing here is a programmed chaser yet.

## Fixtures in scope
- **PIX bars** (A and B, 8 pixels each, 16 total).
- **Discospot** (beamZ PS10W, always aimed at the disco ball).
- **Betopper:** out of scope until further notice.

## Structure: three levels
1. **Sub chaser:** always one fixture and one layer. On a pad.
2. **Collection:** stacks several sub chasers into one look. Not on a pad (you can't pick it directly).
3. **Combo:** a chaser of collections that steps through looks over time. On column 1.
- Pressing a sub pad while a combo runs **adds it on top**; the combo keeps stepping underneath.
- Collections can include a color pattern; the **active palette fills in the colors**.

## Layers for the PIX bars
Shape and color are separate layers. The **shape masks the color**: the color pattern runs underneath, the shape decides which pixels are lit, and unlit pixels are black. (Build note: shape = per-pixel dimmer channels, color = RGB channels, so they run side by side.)

**Flash shapes:** full flash · odd/even · bar swap · half swap · outside-in · build-up (fills over 4 beats) · sparkle (3 random pixels per beat). Dropped: ends only.

**Pixel runs (shape layer):** across both bars A→B and B→A · across both bars, bounce · each bar same direction (both directions) · each bar opposite, mirror out · each bar opposite, mirror in · comet tail (fading trail, as a variant of any run). Dropped: two pixels per bar.

**Color patterns (all pixels lit):** mono static · complementary alternating (static) · complementary swap (whole rig, per step) · per bar (A color, B complement, swapping) · halves (each bar split color/complement) · white accent (all white on beat 1 of each bar) · color roll (complement edge moves 1 pixel per step). Dropped: mono shades.

**Washes:** together static (both bars one color) · independent static (bar A color, bar B complement) · color journey (one color at a time, slowly drifting through all colors). Dropped: white wash, slow bar swap.
- **To refine, wash or effect?** pair fade (rig fades between a pair) · breathing (one color dims and swells).

## Discospot
- Use cases: **on**, **off**, **flashing**.
- Flashing comes in two kinds: beat-locked flashes (grooves) and hardware strobe (build-up peaks).
- Colors: white most of the time, colors too when they follow the color rules.
- **Solo moments:** the discospot needs moments where nothing else is dominant.
  - Dominant = busy, not bright. Washes and pixel runs (any constant motion) are dominant.
  - Not dominant: bright bursts at most once per 2+ bars.
  - Solos are pre-built **solo combos** in column 1 (spot on + rare PIX bursts). No separate solo button.

## Color rules
- Allowed at the same time: monochromatic, or a complementary pair. White goes with anything.
- **One active palette** at a time, with a pad for each palette. Every color pattern (also inside collections and combos) follows it, so clashes can't happen. Built as one generated copy of each color pattern per palette.
- **12 palettes:** pairs red-cyan, blue-orange, yellow-purple, green-magenta · single colors red, orange, yellow, green, cyan, blue, purple, magenta.
- On a single-color palette, the second color in two-color patterns is the same color dimmed (about 30%).
- Palette pad shows the palette's first color; the active one is bright or pulsing.

## Speeds
Names: **Free** (own slow clock) · **4 beats** (1 step per bar) · **2 beats** · **1 beat** · **Half beat** · **Quarter beat**. All except Free follow the Shift tap.

| Type | Allowed speeds |
|---|---|
| Wash, static | none |
| Wash, color journey | Free |
| Pair fade / breathing | Free, 4 beats |
| Color patterns | 4 beats, 2 beats, 1 beat |
| Flash shapes | 2 beats, 1 beat, half beat |
| Pixel runs | 1 beat, half beat, quarter beat |
| Discospot on | none |
| Discospot beat flash | 1 beat, half beat, quarter beat |
| Discospot hardware strobe | top row only |

Within a type, the energy row picks the speed: slowest allowed on calm rows, fastest on wild rows.

## Names
Full words, no acronyms, always in the order Fixture, Layer, Pattern, Color, Speed (leave out what doesn't apply). Used in QLC+, the pad overview and chats. Examples: *PIX Shape Odd-even 1 beat* · *PIX Color Alternating Blue-orange 2 beats* · *PIX Run A-to-B Half beat* · *PIX Wash Journey Free* · *Discospot Flash White Quarter beat* · *Discospot On White*.

## Open for the mapping session
- Rethink the columns (Stephan's request): 12 palette pads, shapes, runs, color patterns, washes, discospot, combos, metronome (column 8 was reserved).
- Pair fade / breathing: wash or effect?
- Pad exclusivity within a column or layer.
