# Checkpoint: The Awakening of Johto v2 at the end of feature implementation (pre-review)

> **Archived reference.** An earlier checkpoint. Use the [current handoff](claude-handoff.md) for next steps.

> **Superseded in part, 2026-11-29.** The ten checkpoint decisions below were answered by the owner after the whole-game review (decisions D1-D20, [`creative-decisions-2.1.md`](creative-decisions-2.1.md)). The Awakening's slices 0-16 are **first-pass content** (implemented and tested with staged evidence), not finalized; the refinement roadmap R1-R7 now governs what happens to them.

**Status: feature implementation is stopped here, on the owner's instruction.** No further content is built until the Game Design, Narrative and Adventure Review
([`review-phase-plan.md`](review-phase-plan.md)) has been held and its decisions made. Comprehensive QA has **not** been started: it follows the review and the finalization of content.

- Branch `claude/sleepy-ramanujan-kc278b`; the checkpoint is the commit that adds this file (the last feature commit is `9ca6c0f`, slice 16).
- ROM: `polishedcrystal-3.2.3.gbc`, **4 MiB MBC5**, 2,077,288 bytes free (49.5%); content lives in banks `$80` and up. Emulation evidence only (see "Limits").
- Regression (incremental, kept green through every slice): `make qa-regression` = **70 of 70**; the legacy movie-campaign checks (`test_campaigns`, `test_movie_events`, `test_story`) pass.
  The all-map suite was started twice and stopped both times (to rebuild); 13 of its tests passed, none failed. **It is not a clean result and is not claimed as one.**

## 1. What is implemented

Each row has its own document with design, evidence, frames and limits. "Reward" lists everything the player is given.

| # | Adventure or system | Where in Johto | How it plays | Reward / consequence | Doc |
|---|---|---|---|---|---|
| 0 | **The dawn sighting, the Rainbow Feather, the Field Book and Field Notes, Elm's Research Wall and questions** | Route 29, Elm's Lab, Routes 30-31 | A cinematic dawn (Ho-Oh passes, a feather falls); the feather shows what the light is (a menu entry); notes write themselves as things are discovered; Elm asks questions by phone | The Feather and Field Notes (a log of 62 possible entries) | [`slice0.md`](slice0.md) |
| 0 | **The bells of Sprout Tower** | Violet City | A sound-and-memory puzzle: bells rung in the order the morning light walks; feather shows a painting's second line | Tower restored; a note | [`slice0.md`](slice0.md) |
| 1 | **Secrets of Alph, part 1** | Ruins of Alph | Hale and Molly appear before Red; the ruins hum at night; the first glyph rises from a wall | Notes; opens part 2 | [`slice1.md`](slice1.md) |
| 7 | **Secrets of Alph, part 2** | Sprout Tower, Burned Tower, Slowpoke Well, Union Cave, Ilex, Whirl tide cave | Six glyph records in different voices, each with its own hour or place; Hale compares them and asks which reading you trust | Notes; a chosen reading (message / place / memory) | [`slice7.md`](slice7.md) |
| 2 | **Echoes of the Forest 1: The Charcoal Seasons** (slip) | Ilex shrine at first light | A separate past map: three witnesses and three clues disagree about one morning; Celebi returns you on request; the present's bell answers | Notes | [`slice2.md`](slice2.md) |
| 6 | **Echoes 2: The Fire Night** (slip) | Burned Tower basement, night | Three witnesses (sage, boy, trainer) each show a different fire; no verdict; the present's wall answers | Notes | [`slice6.md`](slice6.md) |
| 5 | **Echoes 3: The Well Before the Well** (slip) | Slowpoke Well water's edge, night | Keeper, digger and child; a pebble down the shaft; the present's worn lip | Notes | [`slice5.md`](slice5.md) |
| 3 | **Kurt's season** | Azalea, Kurt's workshop; Ilex pit | The oven fails; the Ilex charcoal pit shows what a fire needs; prop the flue open | Charcoal | [`slice3.md`](slice3.md) |
| 3 | **The Slowpoke Well's late echo** | Well B2F | A drip returns after it has stopped | Note | [`slice3.md`](slice3.md) |
| 9 | **Goldenrod's lost and found** | Dept. Store, Underground, Station | Three clues in any order; a Meowth that only took what was left behind | Silk Scarf | [`slice9.md`](slice9.md) |
| 4 | **The Presence layer (v1)** | Roam routes, Ecruteak | Observation scenes when a beast is on your map under its own condition (Raikou in a storm, Entei at night, Suicune at dawn), once a day, never a battle; a true rumor in Ecruteak | Notes | [`slice4.md`](slice4.md) |
| 14 | **Reading tracks** | Field Book, any roam route | A new Field Book entry reads the ground: fresh tracks for a beast here now, cooling for one that just left | Notes | [`slice14.md`](slice14.md) |
| 15 | **Entei's trail, Raikou's ledger** | Roam routes; Burned Tower | Follow a beast's tracks across four maps (Raikou's only in storms); each chain ends in a place in the Burned Tower (warm ash; glass map in the stone) | Notes | [`slice15.md`](slice15.md) |
| 13 | **Suicune: the Quiet Water; Eusine's page** | Lake of Rage, dawn | Waiting as a mechanic: touch nothing for ten seconds and the water clears | Notes | [`slice13.md`](slice13.md) |
| 8 | **The Tin Tower dawn vigil** | Tin Tower roof | Optional dawn after the feather has been held in rain: segments assembled from what you found, then Ho-Oh crosses the sun | Note; the old battle untouched | [`slice8.md`](slice8.md) |
| 10 | **Beneath the Whirl Islands, part 1** | Olivine lighthouse, Cianwood | Tides from the clock; three chained mirrors light the beacon; at night the sea answers; the lookout's shadow | Notes | [`slice10.md`](slice10.md) |
| 11 | **Beneath the Whirl Islands, part 2** | Whirl Islands B2F (new maps) | A gap at low tide, a tide cave, a sealed hall: disturb, leave or listen, once | Notes | [`slice11.md`](slice11.md) |
| 12 | **The Rite of Scales: Trial of Breath** | Dragon's Den lake | A rhythm trial: repeat the water's pattern with the A Button | Note | [`slice12.md`](slice12.md) |
| 16 | **The Rocket Research Station, part 1** | Behind the Lake of Rage, in a storm (new maps) | Power routing (B, A, C), tanks to open, the four executives' traces, the records to give, delete or leave | Notes | [`slice16.md`](slice16.md) |

**Engine and infrastructure built along the way** (all with tests): the 4 MiB banking audit (two real defects fixed), the adventure-state record (64 counters, 1,024 flags, saved with the game; old saves migrate),
the cinematic library (tints, pulses, flashes, silhouettes, pans, shadows), the slip rules (separate map, no saving there, exit on request), the Presence layer's trail memory, the Field Notes reader, and review tooling.

**Resources:** adventure counters in use 21 of 64; adventure flags 0 to 87 of 1,024; Field Notes 62 of 256; event flags 13 of 16 spare (the new state uses the adventure record, not event flags); worst scene measured
24 of 40 sprites, 4 of 10 per scanline, worst frame drop 1.6%; 7 new maps (3 past, 2 Whirl Islands, 2 Station; slice 0 also added new Research Wall tiles to Elm's Lab).

## 2. Documented adventures that are unfinished or not started

From [`johto-expansion-proposal.md`](johto-expansion-proposal.md) (approved v2). "Partial" means the first mechanic or part is built and the rest is not.

| Adventure | State | What is missing |
|---|---|---|
| Secrets of Alph part 3 | not started | the research annex, the Archive (4 maps), the Union Cave inscription room, the Alph radio broadcast, the records' effect on the Research Wall |
| Echoes of the Forest 4: The First Scale | not started | Blackthorn past maps; the earliest Dragon Clan hall and first rite |
| The Three Beasts | **partial** | scripted meetings and battles for a patient player; players who own a beast (the beast appearing from your party); visual trails on maps; behavior profile switching; radio triangulation of Raikou; Entei's ridge, foundry and hot spring; Eusine's multi-chapter arc across Johto and his shared notebook |
| Beneath the Whirl Islands | **partial** | currents on sea routes; Chuck's storm scene; the boat-view shadow; the extra hidden chambers; leaving something behind at the hall |
| The Rocket Conspiracy | **partial** | the Station's signal tower, stealth zones, the puzzle of lights, the recovering ecology areas; Slowpoke Well and Radio Tower scene deepening; Silver's path; the executives' scenes as encounters; Lance at the Station; radio-detector mechanic |
| The Dragon Legacy | **partial** | Trial of Scale; Trial of Fang (restricted duel); the Elders' Hall, tradition wall, festival, storyteller; Clair's choice; Lance's mentorship; Silver's arc |
| Local adventures | **3 of 14** (Violet bells, Azalea Kurt, Goldenrod) | Cherrygrove bottles, National Park cartographer, Ecruteak dance theatre, Routes 38-39 night watch, Olivine harbor, Cianwood herbarium, Lake of Rage fishing season, Mt. Mortar waterfall echo, Mahogany smugglers' route, Blackthorn archivist; the Ilex kiln's own adventure |
| Conclusions by adventure | 4 of 9 (Entei, Raikou, Echoes, Whirl hall in part) | Alph's Archive, Suicune's Eusine morning (partial), Dragon's Rite completion and Clair's choice, Station's consequence in the world |
| Characters | thin | Lyra's own small adventure; Morty as interpreter of the Ecruteak legends; Jasmine and Amphy beyond the beacon; Silver, Eusine and Lance arcs |
| After Johto (roadmap) | not started | the clock, recurring activities, the Pokemon ecosystem, nature-driven follower upgrades; the living Pokemon world investigation |

## 3. Known limitations (honest list)

**Evidence.** Everything is emulation (PyBoy, plus SameBoy for the power-cut test). Not run: a physical cartridge or flash board, link-cable play on 4 MiB images, audio listening (all new sound is existing effects and music reused),
real-time clock behavior of the tides on hardware, the phone ringing timing for Elm's calls. Owner items remain (ledger L8, L9).

**Presentation.** The past maps, the tide cave, the sealed hall and the Station reuse existing layouts (Ilex Forest, Slowpoke Well B1F, the Burned Tower, the Mahogany base, the Whirl Islands cave and Lugia chamber); interaction points (bells, kiln,
shaft, wall, switches, tanks, records) have no prop art; the trail and tracks are text through a menu, not marks on the ground; the tide, the beasts' crests, and the sighting scenes are tints, pulses, flashes and sounds,
not drawn animation. Many scenes are one text block and a colour pulse. The Tin Tower dawn's segments are one line each.

**Design risks to review** (not defects): a lot of the new content is *text and observation*; many notes are written automatically; the Field Notes list has 62 entries and the reader is a long list; several adventures share a
"find clue in 3 places" shape; most triggers are bg_events on walls whose position was chosen for reachability, not for the world; several require the Rainbow Feather, a time of day or weather the player may never think to try
(discoverability); rewards are near zero outside two items; the slip episodes are short and read like a series of facts; the rumor NPC exists in one town only.

**Engineering.** The adventure content bank is full and a second section was opened; the first read of a hand-placed beast right after a map change returned nothing in one test (recorded, ledger L45); the map QA suite has not completed a clean
run since slice 2; the Silk Scarf and Charcoal paths when the bag is full are by code reading only; text width is checked by tool but nothing has been read aloud for rhythm.

## 4. Decisions waiting for the owner (nothing here was decided without you)

1. **Voice and density.** Is the new content's voice right (the exported reading copy, [`review/johto-v2-dialogue.md`](review/johto-v2-dialogue.md))? Too sparse, too clipped, too many notes?
2. **Feather gating.** Should the feather and hours stay as hidden conditions, or should the game tell the player more (Elm, Lyra, the Field Book)?
3. **The notes list.** Keep 62 auto-written notes, or fewer, richer ones, or an Adventure Album page per adventure?
4. **Rewards.** Which adventures should give something tangible (items, a move tutor, a Pokemon behavior, a cosmetic), and what is too much?
5. **Where the beasts' ends should be.** Entei and Raikou both end in the Burned Tower for now; the plan wanted a ridge/foundry/hot spring and a storm hollow (new maps).
6. **Silver, Eusine, Lance, Clair arcs.** Scale and where they appear; the existing Silver rival meeting in the Den was left alone.
7. **Slips as a form.** Keep four short episodes or fewer, longer ones? Whether to build Echoes 4.
8. **Presence layer visuals.** Whether to invest in drawn trails (scorch, static, clear rings) or keep the observation-only approach.
9. **The remaining local adventures, and whether the Rocket Station needs the stealth/lights mechanics** or stays small.
10. **Adventure Album / conclusions** (roadmap phase 13) and **what must be cut for density** (nothing will be removed without you).

## 5. Where everything is

- Plan: [`johto-expansion-proposal.md`](johto-expansion-proposal.md). Status index: [`johto-implementation-status.md`](johto-implementation-status.md). Roadmaps: [`roadmap-2.1.md`](roadmap-2.1.md), [`link-edition-master-roadmap.md`](link-edition-master-roadmap.md).
- Technical: [`rom-banking-4mib.md`](rom-banking-4mib.md), [`adventure-state.md`](adventure-state.md), [`event-flags.md`](event-flags.md), [`sram-allocation.md`](sram-allocation.md), [`issue-ledger.md`](issue-ledger.md).
- Review materials: [`review-phase-plan.md`](review-phase-plan.md), [`review/johto-v2-dialogue.md`](review/johto-v2-dialogue.md) (generated reading copy), `docs/slice*-screens/` (review frames).
- Tools: `utils/review/export_new_text.py` (regenerate the reading copy), `utils/slice0/capture*.py` (frames), `utils/slice0/mapgrid.py` (map grids), `qa/tests/test_slice*.py` (the slices' tests).
