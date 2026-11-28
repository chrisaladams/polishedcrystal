# Slice 16: the Rocket Conspiracy — the Research Station, part 1 (implementation evidence)

A first, complete pass of [section 6.F](johto-expansion-proposal.md)'s hidden Station behind the Lake of Rage: two new maps, power routing, environmental storytelling, the executives' personalities, the tanks, and
the records. **No battles**: Rocket made the Lake's forced Gyarados and worsened what it did not cause, and the Station shows it. Playable in the build; evidence is emulation only. Frames:
[`slice16-screens/`](slice16-screens/).

## What was built

| Part | Where | Notes |
|---|---|---|
| **Finding it** | a read at (18, 28) on the Lake of Rage's south shore (`StationEntryFar`) | In clear weather the rock face is cold and the Pokegear radio hisses "more than it should". **In a thunderstorm** (Raikou's static, as the plan has it) the static rattles the radio and the face swings open |
| **Power routing** | `data/events/station.asm`, `maps/RocketStation1F.asm` (a copy of the Mahogany base's first floor layout) | A maintenance log gives the order: **switch B, then A, then C**. Three switches on the west wall; a wrong one drops every relay and starts over (`wPowerSeq`, volatile); the right order restores power with a red tint, a flash and a gold pulse, and the sealed door at the south end opens |
| **The tanks** | `maps/RocketStation2F.asm` (a copy of the base's second floor) | Three tanks (two scarred Gyarados, a thin Magikarp). Each may be opened once: the water drains, the Pokemon slides out to the lake (a Gyarados's cry, a blue pulse). A Field Note |
| **The executives, from what they left** | four reads along the south wall | Archer's neat desk and photo (*he would be proud*), Ariana's minute-by-minute schedule (*subjects are inventory*), Proton's whiteboard of boasts, Petrel's costume rack and mirror. All four write one Field Note |
| **The records** | a terminal on the east wall | The oldest pages are from the Cinnabar lab (the forced evolution tied to the cloning project, without touching that campaign). The player **gives them to Elm, deletes them, or leaves them**, once; each keeps its flag and the Station's stage reaches 3 |
| **State** | `ADVC_STATION` (14), flags 76 to 87, four Field Notes | |

## Tests and results

`slice16_station_found_in_a_storm_and_powered_in_order` (clear weather leaves the rock; a storm opens it; the sealed door needs power; one switch does not power it; B, A, C does; the door then leads to floor 2),
`slice16_tanks_executives_and_records` (each tank opened once with its note; the four traces write one note; the records decided exactly once, stage 3, no scene left on, no battle). `make qa-regression`: **70 of 70**.

Engineering note: the adventure code bank (16 KB) became full, so the later content files moved to a second section, `Adventure Content 2`, in `main.asm`; nothing else changed.

## Not in this slice

The plan's signal tower and the stealth zones (cameras and patrols avoided without battles), the "puzzle of lights" at the Station's heart, the ecological-disruption areas that recover, the executives' scenes as
encounters, Silver's and Lance's parts, and the radio-detector mechanic (the storm opens the door by rule, not by tuning). The Station is two floors, not twelve maps.

## Known limits

Both floors reuse the Mahogany base's layouts; the rock-face door, switches and tanks are interaction points without props; the Station has no wild or trainer encounters; audio is not auditioned.
