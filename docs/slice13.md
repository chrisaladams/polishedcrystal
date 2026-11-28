# Slice 13: the Three Beasts — Suicune, the Quiet Water (implementation evidence)

The first piece of [section 6.D](johto-expansion-proposal.md)'s Suicune thread, built on the Presence layer ([slice 4](slice4.md)): **waiting as a mechanic**, and Eusine's notebook. Playable in the build;
evidence is emulation only. Frames: [`slice13-screens/`](slice13-screens/).

## What was built

| Part | Where | Notes |
|---|---|---|
| **Eusine's page** | `data/events/presence.asm`, Field Notes | After a Suicune sighting a page of Eusine's notebook reaches the player (forwarded by Elm): *it only came on the mornings I stopped*. Eusine's own scenes and house were left alone |
| **The waiting** | `data/events/quiet_water.asm` (`QuietWait`), a read at (24, 26) on the Lake of Rage's south shore, from (24, 27) | Needs the page and **dawn**. After a yes/no, the player must **let go of every button and touch nothing for about ten seconds**; any press breaks it ("the water ripples and closes again. Try again?"). The routine reads the joypad itself each frame |
| **The water clears** | same | Blue tint, a sparkle, white and blue pulses, Suicune's cry; the water goes clear to the bottom and something pale and blue stands at the far shore, then is gone. **No battle, no encounter.** Once |
| **Eusine's morning** | same | A short text about Eusine, told by what the player owns: if they have caught Suicune, their Suicune stirs and is quiet; if not, they keep the morning for him. Both set the same Field Note |
| **State** | `ADVC_QUIET` (11), flags 69 and 70, three Field Notes | |

## Tests and results

`slice13_page_follows_a_suicune_sighting`, `slice13_the_water_clears_only_for_those_who_wait` (plain without the page and in the day; moving breaks the waiting and the retry is offered; standing still
clears the water once, notes it, starts no battle and leaves no scene on; the routine is watched through a hook on its entry). `make qa-regression`: **65 of 65**.

## Not in this slice

Eusine's multi-chapter arc across Johto (Route 36, the Burned Tower, Cianwood, the lookout, the Whirl Islands shore, the Tin Tower) and his shared notebook beyond this page, the lake-at-dawn scene with Eusine
standing beside the player, the scripted meeting and battle for a patient player, and Entei's and Raikou's threads (trails, the storm line, tuning the radio).

## Known limits

The waiting spot is a few steps from the visible water's edge (the shore tiles are walls); the page's arrival is explained by Elm forwarding it, not by a scene; audio is not auditioned.
