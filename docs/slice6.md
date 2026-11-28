# Slice 6: Echoes of the Forest, episode 2 — The Fire Night (implementation evidence)

The third slip, on the rules of [slice 2](slice2.md). Playable in the build; evidence is emulation only. Frames: [`slice6-screens/`](slice6-screens/).

## What was built

| Part | Where | Notes |
|---|---|---|
| **Entry** | `FirePastEntryFar` (`data/events/echoes.asm`), the wall at (12, 14) in Burned Tower B1F | Plain scorched stone unless the **feather is held, a beast has been seen (the presence layer's `ADVC_BEASTS`) or the beasts have been released, and it is night**; then a yes/no offer, a red tint, Celebi's cry and the warp |
| **The past** | `maps/BurnedTowerPast.asm`, `.ablk` (a copy of the Burned Tower 1F hall), registered in `SlipMaps` | Three witnesses to one fire: **a sage** (lightning struck a beam: darkness, three flashes, a quake, a gold pulse), **a boy** (a lantern left by a window tipped, and he thinks it was him: a red glow), **a trainer** (rain put it out and three shapes ran into the storm: a blue tint, rain, Raikou's cry). Standing with each plays their view; the order is free |
| **No verdict** | `FirePastCheck`, the Field Notes | Each view becomes its own Field Note; after all three the episode is complete. Nothing declares one version true; the accounts match the differing legends of Ecruteak |
| **Return and the present** | `FirePastCelebiScript`; the same wall in the present | Celebi takes the player home on request; after learning everything, the wall shows a burn that climbs the stone and then bends toward a beam: *no one account explains both* |
| **State and notes** | `ADVC_ECHO_FIRE` (6), flags 38 to 42, four Field Notes | |

## Tests and results

`slice6_the_fire_night` (in `qa/tests/test_slice2.py`): plain without the feather, before any beast was seen, and in the day; at night with all conditions the slip happens (a registered
slip); each view records its flag and leaves no scene on; the episode finishes only with all three; the three accounts are kept as notes; Celebi returns the player; the present's wall
answers (episode 3). `make qa-regression`: **52 of 52**.

## Known limits

- The past reuses the Burned Tower 1F hall; the sage, the boy and the trainer stand where there is room, not at places that make narrative sense. A dedicated layout with the
  windows and the roof beam belongs with a props pass.
- The beasts' shapes in the trainer's view are the cry and the tint, not sprites.
- Audio is not auditioned.
