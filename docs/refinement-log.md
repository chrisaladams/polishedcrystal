# Refinement batch log (2.1 creative refinement, R1-R7)

One row per batch, newest last. State words: planned / first pass / implemented / tested / reviewed / finalized ([`creative-decisions-2.1.md`](creative-decisions-2.1.md)). "Tested" here means the regression suite and staged evidence only; **no batch has been reviewed by a person or finalized**, and no natural playthrough exists (D19).

| # | Date | Phase | Batch | Decisions | State | Evidence | Commit |
|---|---|---|---|---|---|---|---|
| 1 | 2026-11-29 | R0 | Decisions recorded; roadmaps, status and review README updated; baseline; hardware plan | all | done | `refinement-baseline.md`, regression 70/70, general 62/62 | aafc4de |
| 2 | 2026-11-29 | R1 | Editorial standard; continuity ledger; Field Notes, Elm, Hale, Molly, Kurt, lost-and-found, Sprout bells and Eusine text revised; Molly remembers the player | D1, D2 (partly), D11, D18 (start) | first pass, tested | `r1-status.md`; text width clean; regression 70/70 | aafc4de |
| 3 | 2026-11-29 | R2 | **Adventure Album**: notes grouped into 11 pages with headers (hint while open, conclusion when done) and Next page | D2 (partly), D3 (first step), D10 (partly) | first pass, tested | `adventure-album.md`; `test_album.py`; frames in `album-screens/`; regression 72/72 | (this series) |
| 4 | 2026-11-29 | R3/R5 pilot | **The beasts are visible**: Raikou, Entei and Suicune sightings and the Quiet Water show the beast's picture with its cry, using the engine's `pokepic` (no sprite budget used) | D8 (first step), D13 (first step) | first pass, tested | `pokepic-screens/`; staged lag measured: Raikou 2.0% of frames missed (was 1.6%), sprites unchanged at 36 of 40; regression 72/72 | (this series) |
| 5 | 2026-11-29 | R2 | **Consequences and leads**: Elm reacts once to nine kinds of discoveries in the player's journal; Elm points at seven adventures the player has not found (gated by badges, one per visit); Hale and Molly remember the Alph reading; the Cianwood telescope follows the sealed hall's outcome | D2, D12, D18 | first pass, tested | `test_consequences.py` (3 tests); regression 75/75; dead flags 19 to 17 of 106 | (this series) |
| 6 | 2026-11-29 | R3 | **Entei's Ember Hollow** (first beast destination): the Burned Tower's warm ash opens onto a new cave (`EmberHollow`, volcano tileset) once Entei's chain is complete; carry a spark from the fire by the steps to three cold hearths; Entei comes out and settles by the fire; Album notes; persists across visits | D5, D8 (first step), D13, D10 | first pass, tested | `test_ember.py` (full adventure by input; 22 of 40 sprites, 4 of 10 per line, 0.7% frames missed); frames in `ember-screens/`; regression 76/76; ROM0 and WRAM0 unchanged | (this series) |

## What batch 4 is and is not

It is a **first step**: the legendary now appears, in its own colors, at the moment it is sighted, with its cry. It is **not** the dynamic environment D8 asks for (scorched terrain, electrical disturbances, water clarity that follows the beast), and it is **not** the distinct destinations of D5. Those need new maps, tiles and map events (R3) and are planned, not started. The picture is a framed `pokepic` in the upper right; richer treatments (a silhouette that resolves, an animated or world-space appearance) belong to the cinematic library extension D13 authorizes.

## Next (in order)

0. Batch 5 limits: hints currently come from Elm in his lab and only if the player talks to him (not yet by phone, rumor NPCs in towns, or changes in the world); Station records *deleted/left* and the glyph "memory" reading still have no consequence beyond a note; the Spell of the Unown does not know the player's reading.
1. R1: the remaining narration and ordinary-NPC text (people and action instead of description); Orange Crew text in R4.
2. R2: hints for undiscovered adventures (rumors, Elm, sages) and consequences for the unread flags (D12); the Album's conclusions per adventure; reducing waiting and backtracking.
3. R3/R5: design the three beasts' destinations (maps, tiles, effects) with feasibility checks against ROM0 (146 B free), WRAM0 (9 B free), VRAM tiles per scene, OAM and frame time; then the four Celebi episodes.

## Batch 6 limits (Entei's Ember Hollow)

First pass. The cave is a simple 8x8-block room built from the existing volcano tileset's pieces (no new art), the hearths and fires are the campfire sprite, Entei is a still world sprite plus its picture and cry. **Not done:** the fixed-conditions catch opportunity and the gift (both flagged in `beasts-design.md` §6 as balance decisions for you); dynamic effects that follow the roaming Entei on the routes; a layout with more character (raised ground, lava, a painted ceiling); music of its own; consequences (D12) such as Entei recognising Kurt's Charcoal. Raikou still ends in the Burned Tower's lower hall, and Suicune's place is still the Quiet Water alone: their destinations are next (`beasts-design.md` §7).
