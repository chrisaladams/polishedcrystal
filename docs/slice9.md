# Slice 9: local adventures — Goldenrod's lost and found (implementation evidence)

The first of the local adventures to be added after the vertical slices ([section 6.H](johto-expansion-proposal.md); Violet's bells and Azalea's Kurt are slices 0 and 3). Playable in the
build; evidence is emulation only.

## What was built

| Part | Where | Notes |
|---|---|---|
| **The mystery** | `data/events/lost_found.asm` | Things left behind go missing across Goldenrod, each with one corner bitten off neatly. Three places each show a piece, **in any order**: the lost and found shelf in the Dept. Store 1F (0, 2), a heap of cloth with tiny paw prints in the Underground corridor (10, 8), and a nest under the luggage trolley at the Magnet Train Station (8, 8) |
| **The finding** | same | With all three seen, the nest gives the finding: a Meowth that only ever took what was left behind (cry, sparkle, gold pulse), and one unclaimed scarf, a **Silk Scarf**, given once (offered again at the nest if the bag was full) |
| **No padding** | | No fetching, no battle, no gate: each clue is one look; the station nest is both the first and the last. Independent of every other adventure |
| **State** | `ADVC_GOLDENROD` (18: 1 started, 3 all clues, 4 solved), flags 54 to 58, two Field Notes | |

## Tests and results

`slice9_goldenrod_lost_and_found`: the nest alone is only a clue; two clues do not solve it; the third completes the clues and the Field Note; the finding then happens, pays exactly one Silk Scarf and
leaves no scene on; the nest pays once. `make qa-regression`: **58 of 58**.

## Known limits

- The clue spots are interaction points on the counter, wall and trolley with no prop art; no frames were captured for this text-led adventure beyond the shared effects.
- The Dept. Store's counter counts as the receptionist (talking across it), so the shelf stands at the store's west wall.
- Audio not auditioned.
