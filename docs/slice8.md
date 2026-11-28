# Slice 8: the Tin Tower dawn vigil (implementation evidence)

The optional Ho-Oh conclusion of [section 8 of the plan](johto-expansion-proposal.md). Playable in the build; evidence is emulation only. Frames:
[`slice8-screens/`](slice8-screens/).

## What was built

| Part | Where | Notes |
|---|---|---|
| **Discoverable trigger** | `data/events/vigil.asm`, coord event (6, 8) on the Tin Tower roof | Plays once, in the morning, for a player who holds the **Rainbow Feather** and has held it **up in the rain or a storm** (`RainbowFeatherLook` remembers that, `ADVF_FEATHER_RAIN`). That is the discoverable "returns after rain at sunrise"; nothing else is required, and the Elite Four is neither gated nor affected |
| **Segments** | `TinTowerDawnVigilFar` | Assembled from what the player found: the feather's shimmer (always), the Sprout Tower bells (restored), the fire night (episode 2), the forest (episode 1), Alph's records, the beasts seen, Lyra's sighting, Elm's note. Each is one line of text and a color pulse. A player who found nothing gets the short, quiet dawn |
| **Ho-Oh** | the same | The camera pans up to the roof's far end, the roof's own Ho-Oh figure appears, the cry, a gold pulse and a quake, and a text that explains nothing; it vanishes, the camera comes back. Afterwards the figure is returned to the map as the map had decided (present with the Rainbow Wing until fought), so the existing battle and capture are untouched |
| **State** | `ADVC_DAWN` (8), flags 52 and 53, one Field Note | |

## Tests and results

`slice8_dawn_vigil` (nothing without the feather, before the feather has been in the rain, in the day; then the quiet dawn plays once, is noted, starts no battle and leaves no scene on;
not twice), `slice8_full_dawn` (everything found: the long vigil finishes within the limits), `slice8_feather_in_the_rain_opens_the_vigil` (the feather's look remembers rain, not clear
weather). Measured notes are in the reports (sprites at most within 40 and 10 per scanline).
`make qa-regression`: **57 of 57**. Measured: quiet dawn 16 of 40 sprites, 6 on one scanline, 0.9% frames missed.

## Known limits

- The vigil is textual segments with tints, not animated vignettes of each memory (the plan's modular scenes of 20 to 30 seconds); richer segments are a later polish pass.
- The rainbow arc is the gold pulse, not a drawn arc. Audio is not auditioned.
- The old Ho-Oh battle was not changed and was not re-fought in these tests (the legacy story test covers the existing route to the roof).
