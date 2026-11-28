# Slice 4: the Presence layer, version 1 (implementation evidence)

The first working part of [section 5 of the plan](johto-expansion-proposal.md): the world reacts to **where Raikou, Entei and Suicune actually are**.
Roaming is untouched (`wRoamMon1` to `3`, `RoamMaps`, encounters, capture rules). Evidence is emulation only. Frames: [`slice4-screens/`](slice4-screens/).

## What was built

| Part | Where | Notes |
|---|---|---|
| **Presence query** | `engine/events/presence.asm` (`BeastIsHere`) | Reads each roamer's species and map; a caught beast (map group N/A) or an empty slot is never present. Nothing is stored for it: the roamer structs are the single source of truth |
| **Sightings** | `CheckPresenceSighting`, hooked into `CheckTimeEvents` (`engine/overworld/events.asm`) before the phone check | On every idle overworld frame outdoors: if a beast is on the player's map **and its own condition holds** (Raikou in a thunderstorm, Entei at night, Suicune at dawn) and it has not been sighted today, a scene plays. The "today" marker is a counter per beast (`ADVC_SIGHT_*`, 48 to 50) holding the weekday + 1 |
| **The scenes** | `data/events/presence.asm` | Raikou: darkness, white flashes, the cry, a purple pulse, a quake. Entei: red tint, the cry, a long quake, gold pulse. Suicune: blue tint, sparkle, the cry, white pulse. Each ends in a text and a Field Note, never a battle |
| **The beast moves on** | `PresenceMoveOn` | After a sighting the beast is relocated by the existing `JumpRoamMon`, so a sighting never doubles as an encounter |
| **Rumors** | `PresenceRumor`, an ordinary person in Ecruteak City (16, 22) | Tells where one living beast is *now*, by the real map's landmark name (starting at a beast chosen by the weekday); with none out, that nothing has passed. Rumors are therefore true to the current state |
| **State and notes** | `constants/adventure_constants.asm`, `data/events/field_notes.asm` | `ADVC_BEASTS` (4, "a beast has been seen"); `ADVC_SIGHT_RAIKOU/ENTEI/SUICUNE` (48 to 50); flags 29 to 31; three Field Notes |

## Not in this slice (planned)

- **Trails and local effects** (scorched grass, static, clear rings; wild behavior profiles switched for the map; fading over the clock): these need tile or palette
  overrides per route and belong with the beasts' adventures. The presence query is what they will read.
- **Scripted meetings, Eusine's chapters and the players who own the beast** (section 5, "Synchronization, duplicates and caught Pokémon"): the beast adventures.
- More rumor people (one in Ecruteak so far).

## Tests and results

`qa/tests/test_slice4.py`: `slice4_sightings_follow_the_roamers` (nothing outside the condition; the sighting plays, notes, never battles, the beast moves on; a second look the
same day sees nothing; another day does; a caught beast never appears), `slice4_raikou_in_the_storm`, `slice4_suicune_at_dawn` (the other two conditions; sprite
budget and frame pacing are measured in each), `slice4_rumor_names_a_real_place` (nothing out; a living beast names a place).

Measured while a sighting plays on Route 36 (`BudgetWatch`/`LagMeter`): **16 to 20 of 40 sprites at most, 4 of 10 on one scanline; 0.6% to 1.6% of frames missed**.
`make qa-regression`: **50 of 50**.
