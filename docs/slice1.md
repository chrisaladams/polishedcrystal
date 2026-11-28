# Slice 1: Secrets of Alph, part 1 (implementation evidence)

Part 1 of [Secrets of Alph](johto-expansion-proposal.md): the Ruins of Alph gain the people and the strangeness the later parts build on.
Everything is playable in the build; evidence is emulation only.

## What was built

| Part | Where | Notes |
|---|---|---|
| **Prof. Hale and Molly before Red** | `maps/RuinsOfAlphResearchCenter.asm`, `data/events/alph.asm` | Hale (a new scientist at the desk) introduces himself and the Unown, and asks two things to look for; Molly is there from the start with her own lines. **After Red** Hale is gone (the Spell of the Unown takes him) and Molly's campaign starts as before: the existing script runs unchanged after the new lines are skipped |
| **The hum** | `maps/RuinsOfAlphOutside.asm` | At night, beside a stone outside, the ruins hum, and the hum rises when the player stops moving: a purple pulse and sparkle, a note, Elm's research counter style |
| **The first glyph** | `maps/RuinsOfAlphEntranceChamber.asm` | Scratches in the wall lift off the stone as letters: tint, quake, flash, sparkles; only after meeting Hale |
| **Notes and state** | `data/events/field_notes.asm`, `constants/adventure_constants.asm` | three Field Notes (Hale, the hum, the glyph); `ADVC_ALPH` 0 to 3; flags 13 to 15; one more free event flag (`EVENT_ALPH_HALE_EARLY`) for Hale's visibility |

Not in this slice (kept for part 2 and 3, as the plan has it): the research annex and archive maps, the Union Cave inscription room and the
records elsewhere in Johto. The annex needs new map layouts; it is better built together with the Archive.

## Tests and results

`slice1_alph_hale_hum_and_glyph` (in `regression` and `general`): the glyph does nothing before Hale; Hale's introduction sets flags, note
and counter; the hum is silent in the day and answers at night; the glyph is seen and the scene leaves nothing on; after Red Hale is gone and
Molly is still there. `make qa-regression`: **40 of 40**. The existing movie-campaign test (`utils/anime_events/test_campaigns.py`, which
covers Molly, the Hale rescue staging, Shamouti and the Ilex time travel) **passes on this build**, and so do the rest of the project's older
checkers that were run against it with a six-Pokémon staged save: `test_story` (Red through the Cup and the sketch), `test_movie_events`,
`test_cinematic`, `test_quest_map`, `test_software_clock`, `test_engine_cleanup`, `test_cameos`, `test_orange_league` (0 problems each).
`test_movie_events` carried one deliberate change: Molly is now at the Research Center before Red (she never starts the battle then), so its
"Molly - there before Red" expectation became "there, and no battle".

Resources: the build stays at 4 MiB (bank `$80`); the home bank, WRAM0 and HRAM are unchanged; one more event flag spent (13 left).
