# Slice 5: Echoes of the Forest, episode 3 — The Well Before the Well (implementation evidence)

The second slip, built on the rules of [slice 2](slice2.md) (separate map, one entry under set conditions, exit on request, no saving, nothing carried back but
what was learned). Playable in the build; evidence is emulation only. Frames: [`slice5-screens/`](slice5-screens/).

## What was built

| Part | Where | Notes |
|---|---|---|
| **Entry** | `WellPastEntryFar` (`data/events/echoes.asm`), water's edge at (6, 11) in Slowpoke Well B2F | Plain water unless **the Well's late echo has been heard** (slice 3), **the Rainbow Feather is held and it is night**; then a yes/no offer, a blue tint, Celebi's cry and the warp. Declining changes nothing. Independent of Echoes episode 1 |
| **The past** | `maps/SlowpokeWellPast.asm`, `.ablk` (a copy of B1F's layout), registered in `SlipMaps` | A sunlit golden cave (the present's is a dark violet one). A keeper (the spring failed three summers), a digger (six winters of digging; "a pebble dropped comes back late, that is how I know the water is still there") and a child (water left at the lip each dusk, the Slowpoke came for it) |
| **The shaft** | bg event (3, 4) | A pebble dropped down the fitted-stone shaft: a surf sound, a blue pulse, and the echo comes back late, as it does in the present, now explained |
| **Return and the present's answer** | `WellPastCelebiScript`; the same edge in the present | Celebi takes the player home on request. After learning everything, the present's water edge shows the stone lip worn smooth by generations of hands (episode 3 reaches 3) |
| **State and notes** | `ADVC_ECHO_WELL` (5), flags 32 to 37, three Field Notes (the people, the shaft, the lip) | The Well's echo (slice 3) is thus a natural thing with a human origin, as the plan has it; Rocket's tail-cutting scheme does not explain it |

## Tests and results

`slice5_well_before_the_well` (in `qa/tests/test_slice2.py`): the edge is plain before the echo, without the feather, in the day; at night with all conditions the slip happens
(a registered slip, counter 1, no scene left on); each account and the pebble record their flags; the accounts alone do not finish; all four raise the episode to 2;
Celebi returns the player to the present; the lip raises it to 3. `make qa-regression`: **51 of 51** (the slip registry and save-lock test covers both slip maps).

## Known limits

- The shaft and the lip are interaction points on rock faces, without props of their own (see the props pass in the slice 2 and 3 notes).
- The past reuses the B1F layout; its own two-room design belongs with a props pass.
- Audio is not auditioned.
