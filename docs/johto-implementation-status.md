# The Awakening of Johto v2: implementation status

> **Archived reference.** First-pass slice evidence. The dated notices below describe earlier work orders. Use the [current handoff](claude-handoff.md).

> **2026-11-29: feature implementation resumes as the owner-approved creative refinement (R1-R7), see [`creative-decisions-2.1.md`](creative-decisions-2.1.md).** Everything built so far is *first-pass*: implemented and tested with staged evidence, none reviewed by a person or finalized. Baseline: [`refinement-baseline.md`](refinement-baseline.md).

> **Feature implementation is stopped at the checkpoint described in [`johto-checkpoint.md`](johto-checkpoint.md).** Next: the Game Design, Narrative and Adventure Review ([`review-phase-plan.md`](review-phase-plan.md)); comprehensive QA only after content is finalized.

The running evidence index for [`johto-expansion-proposal.md`](johto-expansion-proposal.md). Everything here is **emulation evidence** (PyBoy; SameBoy for the power-cut test): no physical-cartridge
runs and no audio auditioning yet. Update this file with every batch.

## Built so far (each slice has its own document, review frames and tests)

| Slice | What | Document | Tests |
|---|---|---|---|
| 0 | Ho-Oh dawn cinematic, Rainbow Feather, Field Book and Field Notes, Elm's Research Wall and questions, early regional discoveries, Sprout Tower bells | [`slice0.md`](slice0.md) | 6 |
| 1 | Secrets of Alph part 1: Hale and Molly before Red, the hum, the first glyph | [`slice1.md`](slice1.md) | 1 |
| 2 | Echoes of the Forest 1, The Charcoal Seasons; the **slip rules** (separate map, no saving, exit on request) | [`slice2.md`](slice2.md) | 3 |
| 3 | Kurt's season (Azalea); the Slowpoke Well's late echo | [`slice3.md`](slice3.md) | 3 |
| 4 | **Presence layer v1**: sightings and rumors for Raikou, Entei, Suicune, from the roamers' real positions | [`slice4.md`](slice4.md) | 4 |
| 5 | Echoes of the Forest 3, The Well Before the Well | [`slice5.md`](slice5.md) | 1 |
| 6 | Echoes of the Forest 2, The Fire Night | [`slice6.md`](slice6.md) | 1 |
| 7 | Secrets of Alph part 2: five glyph records elsewhere in Johto and Hale's comparison | [`slice7.md`](slice7.md) | 2 |
| 8 | The Tin Tower dawn vigil (modular segments, Ho-Oh arrives and leaves) | [`slice8.md`](slice8.md) | 3 |
| 9 | Local adventure: Goldenrod's lost and found | [`slice9.md`](slice9.md) | 1 |
| 10 | Beneath the Whirl Islands part 1: tides from the clock, the lighthouse beacon mirrors and the sea's answer, the Cianwood lookout | [`slice10.md`](slice10.md) | 2 |
| 11 | Beneath the Whirl Islands part 2: the gap at low tide, the tide cave (sixth glyph record), the sealed hall (disturb, leave or listen) | [`slice11.md`](slice11.md) | 2 |
| 12 | The Dragon Legacy, Rite of Scales: the Trial of Breath (rhythm) | [`slice12.md`](slice12.md) | 1 |
| 13 | Suicune: the Quiet Water (waiting as a mechanic) and Eusine's notebook page | [`slice13.md`](slice13.md) | 2 |
| 14 | Reading tracks: the Presence layer's trail memory and the Field Book's Tracks | [`slice14.md`](slice14.md) | 2 |
| 15 | Entei's trail and Raikou's ledger (chains of tracks read across maps) and the places they end | [`slice15.md`](slice15.md) | 1 |
| 16 | The Rocket Research Station part 1: found in a storm, power routing, the tanks, the executives' traces, the records | [`slice16.md`](slice16.md) | 2 |

`make qa-regression`: **70 of 70** (suites `general` and `full` carry the same tests). The legacy movie-campaign checks (`test_campaigns`, `test_movie_events`, `test_story`) pass on the build.

## Resources (after slice 6)

| Resource | Used | Notes |
|---|---|---|
| ROM | 4 MiB image, **2,087,460 bytes free (49.8%)** | content lives in bank `$80` and up; ROM0 untouched |
| Adventure counters | 0 to 6, 16, 17, 48 to 50 of 64 (test slots 62, 63) | |
| Adventure flags | 0 to 42 of 1,024 (story range 0 to 255) | |
| Field Notes | 32 of 256 | the reader lists them in table order |
| Event flags | 13 of 16 spare remain | the adventure record carries the new state |
| Maps | 3 slip maps (`ILEX_FOREST_PAST`, `SLOWPOKE_WELL_PAST`, `BURNED_TOWER_PAST`) and 2 Whirl Islands maps (`WHIRL_ISLAND_TIDE_CAVE`, `WHIRL_ISLAND_SEALED_HALL`) and 2 Station maps (`ROCKET_STATION_1F`, `ROCKET_STATION_2F`) in the past group, plus the Research Wall tileset work | |
| Sprites | worst measured: 24 of 40, 4 of 10 on one scanline | |
| Frame pacing | worst measured scene: 1.6% of frames missed | |

## Not yet built (from the plan)

The Alph annex, Archive and records, and the Union Cave inscription; the beasts' trails (scorch, static, clear water) and local effects, their adventures, meetings and Eusine's
chapters; the sea (tides, lookout, beacon, the sealed hall); the Rocket Research Station, radio and signal; the Dragon Legacy and the Rite of Scales; Echoes 4 (The First Scale);
the remaining local adventures; the Tin Tower dawn and the other conclusions. Then the comprehensive QA cycle and the later phases.

## Known polish items collected from the slices

- Interaction points in the past maps (bells, kiln, shaft, wall) have no prop art; the past maps reuse the present's layouts. A props and layouts pass is due.
- Audio has not been auditioned; physical cartridge, link-cable multiplayer on a 4 MiB image, and the phone ringing timing remain untested in this environment.
- The reward bag-full path of Kurt's oven is by code reading only.
