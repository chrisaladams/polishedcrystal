# Slice 11: Beneath the Whirl Islands, part 2 — the gap, the tide cave, the sealed hall (implementation evidence)

Part 2 of [section 6.E](johto-expansion-proposal.md), following [slice 10](slice10.md). Two new maps. Playable in the build; evidence is emulation only. Frames:
[`slice11-screens/`](slice11-screens/).

## What was built

| Part | Where | Notes |
|---|---|---|
| **The gap at low tide** | `WhirlGapFar` (`data/events/whirl.asm`), the east wall of the landing in Whirl Islands B2F (11, 11) | Stone before the lookout's shadow was seen; at high tide the wall is wet and something dark shows under the water; **at low tide** (the clock's tide, slice 10) the water draws back (blue tint, a small quake, a flash) and a gap shows. The real Lugia chamber and its capture are untouched |
| **The tide cave** | `maps/WhirlIslandTideCave.asm` (new map, a copy of the Whirl Islands cave's layout) | A sailor's glyph record on the wall (the **sixth record**: *we are the current, we carry what is dropped far from where it began*; counted with the other five), and a door to the hall. Leave by the south end |
| **The sealed hall** | `maps/WhirlIslandSealedHall.asm` (new map, a copy of the Lugia chamber layout), `WhirlHallDoorFar`, `WhirlHallPoolFar` | The door opens for the first time with an earthquake, darkness and light. At the pool the player chooses, **once**: **Disturb it** (an earthquake, the camera pans up, a vast white and silver shape rises, looks, and leaves: no battle), **Leave it** (turn away), or **Listen** (a slow breath in time with the tide). Each keeps its own Field Note and none can be redone; the sea reaches stage 4 |
| **State** | `ADVF_REC_WHIRL` 63, flags 64 to 67, four Field Notes, `ADVC_SEA` 4 | |

## Tests and results

`slice11_gap_only_at_low_tide_and_after_the_shadow` (stone before the shadow and at high tide; the gap at low tide; the cave's record is counted; the south exit returns to the landing),
`slice11_sealed_hall_choices` (the door and the hall; each of the three choices keeps exactly one outcome and its note, raises the sea to 4, leaves no scene on, starts no battle, cannot be redone;
the hall's exit returns to the cave). `make qa-regression`: **62 of 62**.

## Known limits

- Both new maps reuse existing layouts; the plan's three hidden chambers are one cave here, with its own layout a later polish. The Lugia figure is the existing big-sprite (head and wings rising from the pool).
- Currents on the sea routes, Chuck's storm scene and the boat-view shadow (*Lugia beneath the boat*) are not built.
- What the player "leaves behind" is the choice and its note; a physical offering (an item left at the pool) is not implemented.
- Audio is not auditioned.
