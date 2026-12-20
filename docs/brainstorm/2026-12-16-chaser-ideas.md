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

Combos: the energy row picks the speed (slowest on calm rows, fastest on wild). Sub chasers: the column's fader picks the speed within the allowed set.

## Names
Full words, no acronyms, always in the order Fixture, Layer, Pattern, Color, Speed (leave out what doesn't apply). Used in QLC+, the pad overview and chats. Examples: *PIX Shape Odd-even 1 beat* · *PIX Color Alternating Blue-orange 2 beats* · *PIX Run A-to-B Half beat* · *PIX Wash Journey Free* · *Discospot Flash White Quarter beat* · *Discospot On White*.

## Mapping decisions
- **Columns (2026-12-16):** C1 Combos · C2–C3 Palettes (12) · C4 PIX Shapes · C5 PIX Runs · C6 PIX Colors · C7 PIX Washes · C8 Discospot. Rows calm (bottom) to wild (top). Metronome goes back to the right-hand buttons (fix: start it on load). Shift = tap.
- **Palette pads:** C2 = single colors in rainbow order, red (row 1) to magenta (row 8). C3 = pairs next to their first color: Red-cyan row 1, Yellow-purple row 3, Green-magenta row 4, Blue-orange row 6. C3 rows 2, 5, 7, 8 spare.
- **Speed control:** only in the combo column does the row set the speed. In the sub chaser columns, each column's **fader** picks the speed live (within that type's allowed speeds), and rows just order patterns from calm to wild. One pad per pattern. Fader 9 stays the grand master.
- **C4 Shapes (rows 1→8):** Half swap · Bar swap · Outside-in · Build-up · Odd-even · Full flash · Sparkle · spare.
- **C5 Runs (rows 1→8):** Each bar rightward · Each bar leftward · A to B · B to A · Mirror in · Mirror out · Bounce · Comet bounce.
- **C6 Colors (rows 1→8):** Mono · Halves · Alternating · Per bar · Roll · Swap · White accent · spare. Fader: 4 beats / 2 beats / 1 beat; static ones ignore it. Claude's call: a color pattern with no shape or run active lights all pixels.
- **C7 Washes (rows 1→8):** Together static · Independent static · Journey (the only look that ignores the palette) · Pair fade (to refine) · Breathing (to refine) · spare · spare · spare. Fader: Free or 4 beats, pair fade and breathing only.
- **C8 Discospot (rows 1→8):** On White · On Palette color · Flash White · Flash Palette color · Flash White-palette · spare · spare · Hardware strobe White. Off = stop button. Fader: 1 beat / half beat / quarter beat (flashes only). Palette color = the palette's first color.

### Full grid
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
fader -      -         -              speed       speed                speed         speed               speed      (fader 9 = grand master)
```
\* to refine: wash or effect. Right-hand buttons = metronome, Shift = tap.

## Still open
- Pair fade / breathing: wash or effect?
- Pad exclusivity within a column or layer.
- The 8 combos in C1 (including discospot solo combos): which collections, stepping how.
- The 3 test jams (PIX C2R5 and C2R6, discospot C6R7) sit where palettes and colors now go; they get rebuilt in the new layout.
