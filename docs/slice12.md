# Slice 12: the Dragon Legacy, the Rite of Scales — the Trial of Breath (implementation evidence)

The first trial of [section 6.G](johto-expansion-proposal.md): a rhythm trial at the Dragon's Den lake, a different mechanic from the other adventures (the player's own timing). Playable in
the build; evidence is emulation only.

## What was built

| Part | Where | Notes |
|---|---|---|
| **The stone at the lake** | `data/events/rite.asm`, `maps/DragonsDenB1F.asm` (a read at (19, 20), from (19, 21)) | Needs the **Rising Badge** (Clair's gym); plain stone before it. A yes/no offer ("Hear its pattern, then press A to repeat it, in your own time") |
| **The pattern** | `BreathPlay` | The water gives four soft crests: a first, then 50, 50 and 90 frames apart |
| **The answer** | `BreathListen` | The player presses A to begin whenever they like (that is the first beat), then three more presses must fall where the pattern's do (50, 100 and 190 frames after the first, each within 14). It reads the joypad itself every frame; a late or early beat fails at once; about ten seconds without a first press also fails. No battle, no limit on tries: a failure asks "Try again?" |
| **The pass** | `DragonLakeFar` | Blue tint, sparkle, gold and white pulses; a text that says it was never about force; a Field Note; `ADVC_RITE` 1 (flag 68). It cannot be passed twice |

## Tests and results

`slice12_trial_of_breath`: the stone is plain without the badge; a late second beat does not pass and "Try again?" can be declined (the script ends); the water's own rhythm passes, is noted
and counted, leaves no scene on, and is not repeated. The test drives the real routine frame by frame. `make qa-regression`: **63 of 63**.

Found and fixed while building it: the joypad is not polled while a `callasm` routine runs its own frame loop, so `BreathListen` calls `GetJoypad` itself (a stale "A" from the offer's confirm was otherwise
read as the first beat).

## Not in this slice

The Trial of Scale (mirror-scales in a hall), the Trial of Fang (a restricted duel against an elder), the Elders' Hall, the tradition wall, the festival, the storyteller, and Silver's arc through the
Rite (Silver already has his existing rival meeting in the Den, which was left alone). Echoes 4 (The First Scale) is not built.

## Known limits

The lake and its stone are interaction points without props; there is no visible wave (the crests are sounds only: a drawn wave pattern is a polish item); audio is not auditioned, and the rhythm's
feel on real hardware (frame-exact on the console clock) is untested here.
