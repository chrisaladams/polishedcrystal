# Slice 14: the Three Beasts — reading tracks (implementation evidence)

The visible trail of the Presence layer ([slice 4](slice4.md)): the ground shows where a beast is and where it has just been. Playable in the build; evidence is emulation only. Frames:
[`slice14-screens/`](slice14-screens/).

## What was built

| Part | Where | Notes |
|---|---|---|
| **Trail memory** | `PresenceTrailNote` (`engine/events/presence.asm`), called first by `UpdateRoamMons` (`engine/overworld/wildmons.asm`); `wBeastTrail` (6 bytes, volatile, WRAM bank 5) | Each time the roamers are about to move, the map each living beast is on is remembered as the place it is leaving. Nothing is written to the roamers; a caught beast leaves no trail. Lost on reset |
| **Reading tracks** | the **Field Book's sixth entry, Tracks**; `PresenceTracks`, `FieldBookTracks` | Outdoors, "look at the ground": a beast **on this map now** leaves fresh tracks, one that **left from here at its last move** leaves cooling ones, each recognisable by what it does to the place (Raikou: grass combed flat, a split tree, static; Entei: deep scorched prints, the ground hot; Suicune: clear wet prints that do not dry). Following the trail means reading the ground each time the map changes |
| **Notes** | three Field Notes, flags 71 to 73 | Reading each beast's tracks the first time is written down |

## Tests and results

`slice14_tracks_follow_the_beasts` (nothing with no beast near or indoors; a beast here reads as itself, for all three; a caught beast leaves none; the map a beast just left shows cooling tracks),
`slice14_tracks_from_the_field_book` (the real menu path writes Entei's note). `make qa-regression`: **67 of 67**.

## Not in this slice

Visual trail effects on the maps (scorch marks, static, clear rings; behavior profiles switched), the scripted meetings and conclusions for Entei (the place it runs to) and Raikou (the ledger of strikes; the radio
triangulation), and Eusine's further chapters. This slice is the reading half of the plan's tracks.

## Known limits

Tracks are text through a menu, not marks drawn on the ground; the trail is one move deep; audio is not auditioned.
