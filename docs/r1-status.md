# R1 status: writing and characterization

Status words as in [`creative-decisions-2.1.md`](creative-decisions-2.1.md). **Nothing here is "reviewed" (read by a person) or "finalized".** All of it is *first-pass revised* text, tested only for builds, text width and the regression suite.

## Batch 1 (this commit)

Objective: establish the editorial standard and revise the text whose structure will survive later phases.

| Area | State | Files |
|---|---|---|
| Editorial standard, voice sheets, samples | written | `editorial-standard.md` |
| Continuity ledger | started (10 entries; 3 resolved) | `continuity-ledger.md` |
| Field Notes: all 70 notes in the player's plain journal voice, facts and flags unchanged, no morals | first pass | `data/events/field_notes.asm` |
| Elm: journal request, wall, research questions, phone calls | first pass | `data/events/elm_research.asm`, `data/phone/text/elm.asm` |
| Hale and Molly (Alph part 1 and the records) | first pass | `data/events/alph.asm`, `data/events/alph_records.asm` |
| The six glyph-record scenes: one frame repeated six times replaced by six place-specific scenes | first pass | `alph_records.asm` |
| Kurt's oven and the Ilex pit | first pass | `data/events/kurt.asm` |
| Goldenrod lost and found | first pass | `data/events/lost_found.asm` |
| Sprout Tower bells and sages (also fixes continuity C1) | first pass | `data/events/sprout_bells.asm` |
| Eusine aligned with canon (notebook page, Quiet Water lines) | first pass | `field_notes.asm`, `quiet_water.asm` |
| Molly remembers the player after Red (C3) | first pass, small script branch | `maps/RuinsOfAlphResearchCenter.asm` |

**Effect on the metrics (STATIC, `review/voice-analysis.md`):** exclamations in the Awakening layer rose from 0.2 to 1.6 per 100 words (base game 5.4); spoken lines from 0.7 to 3.7. The crude *abstract-word* rate barely moved (50.0 to 49.1 per 1,000) because the 151 narration blocks (scenes and signs: 80% of non-note blocks) were not touched. **That is expected and is the next work, not a success.**

## Deliberately not yet rewritten (and why)

Text that belongs to content the approved decisions will redesign. Rewriting it now would be done twice.

| Text | Redesigned in | Decision |
|---|---|---|
| Echoes 1-3 witnesses, clues and the Celebi slips | R3 (four differentiated episodes, new places and verbs) | D7 |
| Beast sightings, tracks, ends, Quiet Water scenes | R3/R5 (distinct places, visible environmental effects) | D5, D8 |
| Tin Tower dawn segments (one line each) | R4/R5 (conclusion with pictures) | D13, D16 |
| Whirl Islands (beacon, lookout, tide cave, sealed hall) | R3 (completed with consequences) | D9, D12 |
| Rite of Scales, Dragon Legacy | R3 (Clair, Lance, Silver arcs) | D6 |
| Rocket Research Station | R3 (executives in scenes, Silver) | D6, D9 |
| Orange Crew and the movie strands | R4 (and R5 for staging) | D15, D18 |
| Hints (rumors, Field Book leads) | R2, together with the Adventure Album | D2, D3 |

## Next in R1

1. Narration blocks that survive: signs and plain interactions across the Alph, Whirl, Rite and Station sites, rewritten as people and action where possible.
2. Rumor and ordinary NPC lines for the Awakening (more speakers, humor, ordinary life).
3. A first reading by the owner of one adventure end to end, to confirm the standard before it is applied elsewhere (not required to proceed).
