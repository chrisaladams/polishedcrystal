# Chronological narrative and adventure overview

How the game reads from a fresh save to the postgame, one stretch at a time. This is a curated reading of the source (`data/events/quest_map_goals.asm`, the maps, `README.md`, the adventure inventory); the numbers come from the generated files in `docs/review/` and keep their evidence labels (STATIC = counted from source, MODEL = estimated). **Layers** are marked on every beat: **[PC]** Polished Crystal (shipped upstream), **[LE]** Link Edition 2.0 (written for this project: the movies, cups, Orange League), **[AW]** The Awakening of Johto v2 (the expansion built in this phase). Nothing below is a judgement of quality; assessments are in [`master-creative-review.md`](master-creative-review.md).

"Mandatory" means the road to the Johto League and Champion, then to Red. Everything marked [LE] or [AW] is optional. **No mandatory content was added by either layer** (adventure inventory, "Reading the inventory").

No natural playthrough of this whole route has been logged by anyone (ledger L9). Where this document says "the player does X" it describes what the scripts make possible.

---

## 0. Fresh save: New Bark Town (stage J0, 0 badges)

- **[PC]** Mom, Elm, the starter choice, Lyra; the Mystery Egg errand; Mr. Pokémon on Route 30; the rival is introduced (Cherrygrove, Route 29/30 triggers).
- **[AW]** The catching tutorial with Lyra now includes a dawn sighting of Ho-Oh's light (cinematic) and the **Rainbow Feather** (Route 29). Elm asks the player to keep a journal: the **Field Book** gains a sixth entry and **Field Notes** begin to write themselves; Elm phones with research questions (`elm_research.asm`).
- **[AW]** Sprout Tower bells (order-in-sound puzzle, needs the feather for the painting).
- **Density:** 35 maps, 430 text blocks, ~43 min if every block were read (MODEL); 8 Field Book goals; 24 scene triggers, 17 trainer fights. The rival and Lyra scenes (Cherrygrove 17 presses, Sprout Tower 3F 18) are the longest forced text before the first badge.

## 1. Violet to Azalea (J1: badge 1, Falkner)

- **[PC]** Sprout Tower sages, Falkner, the aide, Slowpoke Well (Rocket grunts, Kurt), Azalea gym (Bugsy), Ilex Forest (Farfetch'd, Cut). Lyra's *Hidden Grottoes* lesson on Route 32 (4 trigger squares, one 16-press scene).
- **[LE]** *Spell of the Unown* is available only after Red; but Hale and Molly now appear early (see AW below).
- **[AW]** Secrets of Alph part 1 (a hum at night, a glyph rising from a wall; Hale and Molly are in the Research Center from the start), part 2 (six scratched records, per-hour/per-place; the player gives Hale a reading). *Echoes of the Forest* ep. 1 and ep. 3 (slips to a past Ilex Forest and Slowpoke Well), *Kurt's season* (light the oven, the Ilex pit). 4 of the 12 built adventures start here.
- **Density:** 40 maps, 408 blocks (~39 min, MODEL), 51 trainers, the Awakening's heaviest stage.

## 2. Goldenrod (J2: badge 2 Bugsy → badge 3 Whitney)

- **[PC]** Goldenrod City: radio quiz, Whitney, Squirtbottle/odd tree, the department store, the Underground, the Rocket's first Radio Tower scene, the Pokégear map and phone. Rising Star Cup and Rental Cup (the Link Edition's cups start here).
- **[AW]** Goldenrod lost and found (three clues, a Meowth, the Silk Scarf).
- **Density:** the largest Johto stage: 54 maps, **876 blocks, 10,909 words (~73 min, MODEL), 86 trainers**; the Rocket takeover (floors, director, Card Key) belongs to J2/J5 in the goal list and is the single longest scripted text in the base game (`RadioTower5FRocketBossTrigger`, 43 presses).

## 3. Ecruteak (J3: badge 3 Whitney → Morty)

- **[PC]** Burned Tower (the hole, the rival, Eusine's first meeting, the beasts released: Raikou/Entei/Suicune begin to roam), Morty, the Dance Theatre (Surf), Kimono Cup (LE).
- **[AW]** *Echoes* ep. 2 (the Fire Night, a slip to the past tower at night); the Tin Tower dawn vigil becomes available (feather held in the rain, at dawn, on the roof); the **Presence layer** starts to react to the released beasts: sightings, rumors, reading tracks, chain trails, scenes at their ends.
- **Density:** lightest early stage by blocks (311) but the Burned Tower is where the base story's one big legendary beat sits.

## 4. Olivine, Cianwood and the western sea (J4: badge 4 Morty → badges 5–6 route)

- **[PC]** The lighthouse and Amphy's illness, the medicine run to Cianwood by sea, Chuck, the Cianwood Suicune scene with Eusine (25 presses), Jasmine, the S.S. Aqua, Whirl Islands (Lugia).
- **[LE]** The Whirl Cup (Water-only; the Field Book lists "Enter the Whirl Cup" at this stage).
- **[AW]** *Beneath the Whirl Islands* (beacon, tides on the clock, lookout, tide cave, sealed hall: the choice to disturb, leave or listen).
- **Density:** 64 maps, 649 blocks (~57 min), **81 scene triggers**: this is the stage where the player is most often caught by a script because of the sea route and its checks.

## 5. Mahogany and the Lake of Rage (J5: badges 5–6)

- **[PC]** Lance and the red Gyarados, the Rocket base under Mahogany (passwords, the rival in B3F), Pryce, the Radio Tower takeover's climax.
- **[AW]** Suicune's *Quiet Water* (ten seconds of stillness at dawn), *The Rocket Research Station* part 1 (a thunderstorm at the lake shore; routing power, tanks, executive traces, a choice about the records).
- **Density:** 28 maps, 319 blocks (~29 min), 50 scene triggers (109 cinematic commands: the Rocket base scenes).

## 6. Blackthorn and the road to the League (J6: badges 7–8)

- **[PC]** Ice Path, Clair, the Dragon's Den and the elder's quiz, Victory Road (rival), the Indigo Plateau, the Elite Four, **Lance (Champion)**, the Hall of Fame.
- **[AW]** *The Rite of Scales: the Trial of Breath* (rhythm: four soft crests). Approved but **not built:** Secrets of Alph part 3, Echoes 4 (The First Scale), the Dragon Legacy's Elders' Hall.
- **Density:** the lightest stage: 15 maps, 198 blocks (~17 min), two scene triggers. The base game's own pacing here is "go to the League", with Clair the only character beat before it.

## 7. Kanto after the Johto League (stage K)

- **[PC]** Elm's ticket (a return to New Bark: the single longest hop in the Field Book order, ~176 px on the Pokégear map against ~130 px for Johto's width, MODEL), the S.S. Aqua, Vermilion (Surge, Power Plant, the machine part and the Cerulean grunt chase), Misty at the Cape, Saffron/Sabrina, Celadon/Erika, Fuchsia/Janine, the Lavender radio upgrade and Snorlax, Cinnabar (Blaine), Blue, Viridian, Victory Road (rival), Oak, Mt. Silver.
- **[LE]** The Mewtwo strand (the Pokémon Mansion flight log, the Cinnabar lab, Cerulean Cave: Mewtwo speaks), the Cinnabar lab's Celebi event; anime cameos (Ash, Tracey, Ritchie, Harrison, Casey).
- **[AW]** nothing: no Awakening adventure starts in Kanto, and none carries the feather, notes or beasts into it.
- **Density:** 282 maps, 2,590 blocks (~219 min), **299 trainers, 28 Field Book goals**: the largest stage and the longest stretch with no new character beat.

## 8. Mt. Silver and Red (S)

- **[PC]** One long cave and a final trainer. 6 maps, 18 blocks, 13 NPCs, no trainers. The rival's lines in Kanto are few (the export attributes him as "Rival" with 47 blocks over 13 maps; the "Silver" row, 2 blocks, is a separate speaker label: see the attribution limits in `character-inventory.md`).

## 9. The postgame: movies, Orange Islands, cups

- **[LE]** After Red the game opens a second campaign layer:
  - *Celebi: Voice of the Forest* (forest corruption, the Iron Mask Marauder, Sammy brought home, Oak's reveal in Pallet: Big Nugget, Master Ball),
  - *Spell of the Unown* (Molly and Hale, the knocking statue, illusion guards),
  - *Mewtwo Strikes Back* (clones of the player's team; Mewtwo's challenge),
  - *The Power of One* (three beacons in any order, Melody's song, Lugia between the lights; Lawrence's redemption),
  - the **Orange League**: Cissy (surf course), Danny (ice climb), Rudy (Grass/Fire/Water solo rounds), Luana (two-Pokémon singles), Drake (six-on-six) — then the Whirl Cup and the Pallet finals (Drake and Ash back to back),
  - six solo cups, the Cable Club's Friend Battles and the linked World Championship, the Battle Tower and the base-game contests.
- **Density:** the Orange Islands have 45 maps, 299 blocks (~25 min), **2 scene triggers and about 4 presses of unavoidable scripted text** (MODEL): the islands are mechanics and trainers, with story told by the four campaign strands.

## 10. Endgame, as the game leaves the player

The player who has finished the road has beaten the League and Red. A player who has *also* followed the optional threads has a Research Wall (Elm), up to 62 Field Notes, a Rainbow Feather, possibly Ho-Oh's dawn, Suicune's quiet morning, and (separately) four movie campaigns and six cups. There is **no event that gathers these**: no ending for the Awakening's story as a whole (the Adventure Album / conclusions, roadmap phase 13, is not built), and the Link Edition's strands each end in their own scene.

---

## Branching and paths

| Choice | Where | Effect on the world |
|---|---|---|
| Starter | New Bark | Standard (rival's team, Lyra's team, some trainer teams) |
| Reading of the glyphs (message / place / memory) | `alph_records.asm` | A note; **nothing else reads the flag** (`adventure-dependencies.md`, dead ends) |
| Hall: disturb / leave / listen | `whirl.asm` | A note; a once-only guard |
| Records: give / delete / leave | `station.asm` | A note; once-only guard |
| Tank 1 (open or not) | `station.asm` | Flag only |
| Orange League order | Orange Islands | Any order between Cissy/Danny/Rudy/Luana (Drake last) |
| Beacons | Shamouti | Any order |
| Feather held, hours, weather | multiple | Gate which [AW] adventures show up; the player is never told |

All of the Awakening's own *decisions* are cosmetic: they write a note. That is a finding, not a verdict; see Part 5 of the master review.

## Hand-offs the player can notice

- Elm's journal request → Field Book/Field Notes → Elm's Research Wall (works, paced by Elm's phone calls).
- Molly and Hale appear in Johto early; the later movie strand *Spell of the Unown* (post-Red) revisits them. Two sequences share two characters with no stated continuity between them.
- Celebi appears in three [AW] slips *and* in the [LE] *Voice of the Forest* campaign and [PC] Ilex shrine; the slip episodes are deliberately distinct from the movie, but nothing in the text tells the player which Celebi events are the same time-travel.
- Eusine's Awakening notebook page and his base-game encounters (Burned Tower, Cianwood, Tin Tower) have a tension discussed in Part 4.
