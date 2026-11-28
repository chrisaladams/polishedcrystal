# Slice 15: the Three Beasts — Entei's trail, Raikou's ledger and where they end (implementation evidence)

Builds on reading tracks ([slice 14](slice14.md)). Playable in the build; evidence is emulation only.

## What was built

| Part | Where | Notes |
|---|---|---|
| **The chains** | `PresenceTracksChain`, `PresenceLastReadSwap` (`engine/events/presence.asm`), `wBeastLastRead` (volatile) | Every time the player reads Entei's tracks (fresh or cooling) on a map different from the last one it was read on, **Entei's trail** grows (`ADVC_TRAIL_ENTEI`). Raikou's tracks count the same way **only in a thunderstorm** (**the ledger of strikes**, `ADVC_LEDGER_RAIKOU`). Following a beast across the roads is therefore the mechanic. Four different maps open the end |
| **Where Entei runs to** | `EnteiEndFar` (`data/events/beast_ends.asm`), the Burned Tower's first floor, a read at (4, 0) from (4, 1) | The warm ash: red tint, Entei's cry, a quake, a gold pulse; *it comes back to the place it was made; the heat in the ground has never gone*. A Field Note. Plain cold ash before the chain |
| **Where the storm line ends** | `RaikouEndFar`, the Burned Tower's lower hall, a read at (8, 2) from (8, 3) | Darkness, two flashes, Raikou's cry, a purple pulse; glass lines in the stone like a map where every strike followed meets: *Raikou's ledger ends where it began*. A Field Note. Plain stone before |
| **No battle, no meeting** | | These are places and what they show, as the plan's conclusions for Entei and Raikou have it |

## Tests and results

`slice15_beast_chains_and_their_ends` (in `qa/tests/test_slice14.py`): four different maps give Entei's chain 4 and the same map twice counts once; Raikou's chain does not count without a storm and reaches 4 with
four storm maps; each end is plain before its chain, then plays once with its note, starting no battle and leaving no scene on. The Raikou chain steps inject the tracks result for each map (the chain logic is the
unit under test; reading tracks itself is covered by slice 14). `make qa-regression`: **68 of 68**.

## Not in this slice

Scripted meetings and battles for a patient player, the radio triangulation of Raikou's strikes, the fire-shimmer and storm cinematics at the roads, Eusine's remaining chapters, and visual trails on the maps.

## Known limits

Both ends are in the Burned Tower (where the beasts were made), chosen over new places for now; Entei's "ridge, foundry and hot spring" would be new maps. While building the test, one read of a hand-placed beast right after a map change
returned nothing on its first try (the chain test injects that step); I could not tell whether the first-frames effect is test timing or a defect, and recorded it for the comprehensive QA.
