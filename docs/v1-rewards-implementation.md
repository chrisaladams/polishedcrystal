# v1.0 rewards and progression implementation

Baseline `c0a5cb4`. The [accepted technical review](v1-rewards-progression-review.md), [decision register](creative-decisions-2.1.md) and this record track the approved phase. Physical release validation remains open.

## Checkpoint 1 — reward claims and retries

Existing reward scripts now use the same success-only claim macro. The macro uses existing commands and claim flags. The script bytecode, item quantities, gates, save layouts and memory requirements are unchanged.

| Reward | Progression | Result and balance |
|---|---|---|
| Kurt's Charcoal | Inspect the troubled oven and Ilex charcoal pit, then restore the oven. The restored oven is still the pickup location. | A full regular item pocket keeps Kurt's thanks pending. One Charcoal is awarded once, preserving its existing early type-boost role. |
| Goldenrod Silk Scarf | Collect the three Goldenrod clues and resolve the station trolley investigation. Revisit the trolley for a pending pickup. | The resolution remains credited on a full Bag. The existing one-time Normal-type booster is available after freeing a slot, including after Continue. |

The crystal ROM built successfully. Focused PyBoy tests passed all four cases for the two affected story suites. Both exercise full-pocket failure and retry through player interaction. Goldenrod also saves the failed attempt and continues. Test prerequisites include injected map and Bag setup. This verifies an existing behavior and closes the coverage gap in L48. No new reward or permanent service is active in this checkpoint.

Crystal memory footprint is unchanged. ROM0 has 146 bytes free, WRAM0 has four bytes free and SRAM has 535 bytes free across four banks. This does not measure physical hardware.

## Checkpoint 2 — legendary acquisition

One acquisition record covers each of the 14 identities already available. Kantonian and Galarian birds have separate bits, Armored Mewtwo and Mewtwo share an identity, and Celebi's historical and movie appearances remain part of the same story. The original exact catch flags remain valid history. One-time migration also reads exact party, Day Care and PC Pokémon without changing their data. Species-only Pokédex bits provide no migration evidence.

Completed trades add acquisition evidence to the two existing save copies before the corresponding checksums. The trade writes touch only the acquisition bits in the adventure record. A trade-out or release leaves that history intact. A save that lacks both an exact historic catch flag and any remaining ownership evidence cannot recover an earlier unrecorded trade.

The encounter scripts and Hall of Fame recovery use the combined history. The original Ho-Oh and Lugia story and Wing gates still apply. A legally received original beast counts toward the existing trio condition, because that save can no longer catch it again. Mewtwo's echo offers the clone story after acquisition. At Ilex Shrine a failed attempt can return after the next Hall of Fame, including an earlier save with evidence that its GS Ball was used. The shrine still plays the initial Kurt sequence if the player legally received Celebi first. All three Cherrygrove lures are reusable Key Items in the existing engine. The original Hall of Fame gate reopens a failed regional encounter if the identity remains unclaimed.

Focused PyBoy tests cover exact-form migration from party, Day Care and PC, legacy Raikou capture, regional recovery and reusable lures, a completed trade save, trade-out, interrupted main/backup writes, and the Celebi battle and retry. The trade tests inject the post-exchange party and execute the game's normal trade save, and the Shrine tests inject the Hall of Fame recovery call. Physical cable validation and end-to-end link exchange remain open.

The acquisition build at `285cf8120` uses 2,157,318 bytes in used ROMX banks, up 724 from the first checkpoint. ROM0, WRAM0, WRAMX, HRAM and SRAM allocations are unchanged. The claim bits and one-time migration marker live in the existing Adventure record, with no layout or version increase.

## Checkpoint 3 — first Johto rewards and lesson

| Adventure | Exact reward and gate | Balance and follow-up |
|---|---|---|
| Sprout Tower | Sage Ume teaches Protect once after the bell sequence. Use the existing tutor and normal TM-compatible species. | Offers a defensive choice early and preserves the tower's battle and Flash rewards. The single claim records a successful lesson only. |
| Fire Night | Inspect the present-day scorched beam after rescuing the three people. The trainer's pouch contains one Smoke Ball. | The keepsake helps disengage from ordinary wild battles. The rescue and Field Note remain distinct from the pickup. |
| Well Before the Well | Return to the well's smooth stone after the historical visit. Take in an optional Lv. 10 Kantonian Slowpoke with Safeguard. | A legal inherited support move, with ordinary gift stats and shiny handling. Declining or filling the party leaves it at the well. |
| Cherrygrove bottles | Send the last bottle or speak to Lyra in the cove after a prior completion. Discover a Lv. 5 Horsea with Disable. | Gives an early Water team option and a legal utility move. Kingdra still requires its usual evolution progression. |
| Olivine wreck | Rescue Staryu, Shellder and Lanturn. Jasmine offers the Lv. 1 Chinchou Egg with Agility at the finale or later in the cabin. | A legal setup move, normal Egg generation and hatching, and a mandatory open party slot for the transfer. |
| Charcoal Seasons and Ilex kiln | Complete the past episode and its present-day bell, restore Kurt's oven, report the kiln ring, and have the Apricorn Box. The oven then offers instant Dive Ball crafting. | Each Dive Ball consumes two Blu Apricorns after the Ball fits in the Bag. The recipe adds a Surf/fishing option and keeps the existing Lure Ball recipe and traditional order system. |

All six retain their original conclusions. The five one-time rewards use claim bits 544–548 in the existing Adventure record. Kurt's service derives access from existing progress. Saves with earlier completions are eligible. The normal inventory handles all six rewards.

The crystal build with these rewards uses 2,158,071 bytes in used ROMX banks, up 753 from the acquisition build. The ROM remains 4 MiB. ROM0 has 146 bytes free, WRAM0 has four bytes free and SRAM has 535 bytes free.

### Atlas handoff

Stable story identities follow the reward review's inventory. These additional predicates describe what the reward scripts use. Known destinations use the map IDs below and the existing landmark mapping. Hints become available only after the corresponding discovery or completion.

| Story ID | Discovery and progress | Completion and separate claim | Destination and hint |
|---|---|---|---|
| A-01 Sprout bells | `ADVC_SPROUT_BELLS`, from the sages' clues to restoring all three bells | Counter ≥ 3, then `ADVF_SPROUT_LESSON_CLAIMED` | `SPROUT_TOWER_1F` at `SPROUT_TOWER` ($08). Return to Sage Ume. |
| A-05 Fire Night | `ADVF_ECHO2_ENTERED`, `ADVC_ECHO_FIRE` | `ADVF_ECHO2_PRESENT`; `ADVF_FIRE_KEEPSAKE_CLAIMED` | `BURNED_TOWER_B1F` at `BURNED_TOWER` ($22). Inspect the scorched beam. |
| A-06 Well Before the Well | `ADVF_ECHO3_ENTERED`, `ADVC_ECHO_WELL` | `ADVF_ECHO3_PRESENT`; `ADVF_WELL_SLOWPOKE_CLAIMED` | `SLOWPOKE_WELL_B2F` at `SLOWPOKE_WELL` ($10). Check the smooth lip. |
| A-22 Bottles | First bottle, Lyra's clue, `ADVF_COVE_OLD_SEEN` | `ADVF_BOTTLES_DONE`; `ADVF_COVE_HORSEA_CLAIMED` | `CHERRYGROVE_COVE` at `CHERRYGROVE_CITY` ($03). Speak to Lyra once the story reveals the cove. |
| A-24 Wreck | Relit beacon, `ADVF_WRECK_ASKED`, two plates and three rescues | `ADVF_WRECK_DONE`; `ADVF_WRECK_EGG_CLAIMED` | `OLIVINE_WRECK` at `OLIVINE_CITY` ($27) after the invitation. Return to Jasmine in the cabin with room. |
| A-04/A-07/A-26 Charcoal, oven and kiln | `ADVC_ECHOES`, `ADVF_KURT_FIXED`, `ADVF_RING_SEEN` and `ADVF_RING_KURT` | Historical stage ≥ 3 and kiln reported, with the existing Apricorn Box. Repeatable service has no claim flag. | `KURTS_HOUSE` at `AZALEA_TOWN` ($0f). Kurt can make a Dive Ball at the oven from two Blu Apricorns. |

## Checkpoint 4 — Johto rewards and services

| Adventure | Exact reward and gate | Balance and retries |
|---|---|---|
| Secrets of Alph | Hale's public exhibit opens at the Research Center after all three Archive questions. Read the result, consult a guide to chambers whose walls have already opened, and claim one Helix Fossil from the drawer. | The existing puzzles still control access. Revival gives a Lv. 20 Omanyte through the existing lab service. The fossil remains claimable with a full Bag, and both labs now retain every supported fossil if revival fails for lack of room. |
| Ecruteak Dance Theatre | Speak to any sister after the first performance for one free Encore lesson. The performance remains repeatable. | Legal inherited-move families drawn from this game's learnsets: Psyduck, Poliwag, Ledyba, Pichu and Hoppip. The lesson is consumed only on learning. |
| Mt. Mortar | Return to Kiyo after completing the training and receiving the original Tyrogue. The first Mach Punch lesson is free, with further lessons costing one Silver Leaf each. | Eligibility covers the Machop, Tyrogue and Magby lines. A missed, canceled or already-known lesson spends neither the free claim nor a leaf. |
| National Park | After the cartographer corrects his map, inspect the marked roots near the north meadow's Pidgey. A Lv. 12 Heracross can be caught once. | Uses regular battle, capture and shiny rolls. Players can try again on a later visit after a failed encounter. Uses existing scenery and leaves the contest and Park encounter tables intact. |
| Rocket Research Station | Revisit Lance on 2F after shutting down the signal and speaking to him about the tanks. He offers a Lv. 15 Alolan Grimer with Haze from the filters. | Every records choice has the same reward. The original Lance and Silver outcomes remain. Decline or return with a free party slot. |
| Lake of Rage outlet | After opening all three rescue tanks, use an ordinary rod at the outlet with the existing lake fishing pool. | Adds a permanent fishing location, including Goldeen and Seaking, with ordinary rod checks. The main Lake of Rage keeps its own encounters. |
| Whirl Islands Tide Run | After Lugia's appearance, inspect the tide gauge by the north pool for one Damp Rock. | A rain team option available only after the full tide adventure. All decisions lead to the same stone. A full Bag leaves it in place, and Lugia's capture location and progression are unchanged. |
| First Scale and Dragon Legacy | After seeing the scale-shaped stone in the present, passing the Trial of Breath and completing the festival, return to the Elder for one DragonBreath lesson. | Horsea and Charmander families have legal compatibility. Paralysis support complements the existing Dratini gift and Dragon Pulse tutor. Clan choices still shape the festival. |

Previous completions unlock the same rewards. Claims use existing Adventure flags 549–555. Fishing access uses the existing rescue gates. The move tutor uses the existing party and move-replacement flow, with three move-specific species lists in ROM.

The crystal ROM uses 2,159,833 bytes in used ROMX banks, up 1,762 from checkpoint 3. Those banks have 2,855 bytes free. ROM0 has 146 bytes free, WRAM0 has four, WRAMX has 3,028 and SRAM has 535. The Adventure record layout and RAM allocations are unchanged. The local ROM SHA-1 is `1123ee025dc30f98e2fe71ae7414525f53d29de0`.

### Validation

PyBoy and SameBoy passed all 148 regression runs, including the seamless field population tests. General QA passed 139 runs, with one optional Gearboy run skipped because its backend was unavailable. `make test` passed the debug build, far-call checks and static checks. All 20 direct ROM tests passed. The targeted reward tests exercise player-facing claims and lessons with injected prerequisites and include full Bag or party, cancellation, compatible and incompatible selections, repeat lessons, and the Park battle's flee, revisit and capture paths. The original Tin Tower and Awakening regression tests still pass. Original Game Boy Color and physical Cable Club testing remain pending.

The standalone World Championship prize tests passed with both a first-save fixture created through the in-game Save menu and an established career fixture. They stage bracket records to exercise pending prizes, duplicate prevention, interrupted-save recovery and the backup. A separate run using the two working Cable Club fixtures completed registration and the linked final through game input. Full reconnect and prize checks continue in the next checkpoint.

### Atlas handoff

Expose the following predicates from the existing saved state. Discovery controls when the corresponding destination or hint first appears.

| Story ID | Discovery and stages | Completion and claim | Destination and hint |
|---|---|---|---|
| A-15 Archive | `ADVF_NOTE_ARCHIVE`, `ADVF_ARCHIVE_ROAD`, `ADVF_ARCHIVE_HUM`, `ADVF_ARCHIVE_LETTER` | `ADVF_ARCHIVE_DONE`, `ADVF_ARCHIVE_FOSSIL_CLAIMED` | `RUINS_OF_ALPH_RESEARCH_CENTER` at `RUINS_OF_ALPH` ($0a). Check Hale's terminal. The chamber guide derives its entries from individual opened-wall flags. |
| A-21 Dance Theatre | `ADVF_THEATRE_ASKED`, seating puzzle | `ADVF_THEATRE_DONE`, `ADVF_THEATRE_LESSON_CLAIMED` | `DANCE_STAGE` at `ECRUTEAK_CITY` ($1f). Ask a sister to perform or teach. |
| A-25 Mortar | `ADVF_MORTAR_ASKED`, three stone flags, `ADVF_MORTAR_SPAR` | `ADVF_MORTAR_DONE`, `ADVF_MORTAR_LESSON_CLAIMED` | `TRAINING_FALLS` at `MT_MORTAR` ($35). Revisit Kiyo after graduating. |
| A-23 Park | `ADVF_NOTE_PARK`, `ADVF_PARK_1` through `ADVF_PARK_3` | `ADVF_PARK_DONE`, `ADVF_PARK_HERACROSS_CAUGHT` | `NATIONAL_PARK` ($1c). Inspect the roots beside the Pidgey at the marked north meadow. |
| A-14/A-18 Station | Records choice and signal stages, then `ADVF_LANCE_STATION` | `ADVF_SIGNAL_OFF`, `ADVF_STATION_GRIMER_CLAIMED` | `ROCKET_STATION_2F` at `LAKE_OF_RAGE` ($38). Speak to Lance with room in the party. |
| A-19 Lake rescue | `ADVF_NOTE_STATION_TANKS`, `ADVF_TANK_1` through `ADVF_TANK_3` | Three tanks unlock the outlet. `ADVF_OUTLET_SEEN` credits seeing the release. Fishing has no claim flag. | `LAKE_OF_RAGE_OUTLET` at `LAKE_OF_RAGE` ($38). Bring a rod to the restored outlet. |
| A-20 Tide Run | `ADVF_NOTE_TIDE_RUN`, tide and three rescue flags, `ADVF_RUN_PARTED` | `ADVF_RUN_DONE`, `ADVF_TIDE_CACHE_CLAIMED` | `WHIRL_ISLAND_TIDE_RUN` at `WHIRL_ISLANDS` ($2b). Inspect the north pool's gauge. |
| A-13/A-16/A-17 Dragon Clan | Track Trial, First Scale and festival separately. `ADVF_ECHO4_ENTERED`, `ADVF_ECHO4_DONE`, `ADVF_LEGACY_TALKED`, `ADVF_LEGACY_PUZZLE`, `ADVF_LEGACY_DUEL` | `ADVF_BREATH_DONE`, `ADVF_ECHO4_PRESENT`, `ADVF_LEGACY_DONE`; then `ADVF_DRAGON_LESSON_CLAIMED` | `ELDERS_HALL` at `DRAGONS_DEN` ($3c). After the festival, see the scale-stone if needed and speak to the Elder. |

## Checkpoint 5 — tournament trophies and winner orders

Check the directory on Goldenrod Department Store 6F to open the trophy case. Each existing championship win unlocks a distinctive trophy and a one-time order at the item's ordinary price. Orange League and Pallet recognition use the same display. The existing Orange League Winner's Trophy and Pallet finale remain in their original scenes.

| Trophy | Existing win used as the gate | Winner order and balance |
|---|---|---|
| Rising Star Trophy | `CUPWON_RISING_STAR_F` | Zoom Lens for ¥4,000. Accuracy support for a slower early team. |
| Kimono Cup Fan | Any of the 18 recorded Kimono Cup types | White Herb for ¥4,000. One opportunity to experiment with stat drops and setup. |
| Rental Cup Medal | `CUPWON_RENTAL_F` | Macho Brace for ¥3,000. A portable training option with a Speed tradeoff. |
| Dragon Cup Crest | `CUPWON_DRAGON_F` | Power Herb for ¥4,000. Supports charge moves and keeps the original Dragon Scale prize distinct. |
| Whirl Cup Shell | `EVENT_WON_WHIRL_CUP` | Eject Button for ¥4,000. A pivot tool for post-Red Water teams. |
| World Cup Trophy | `CUPWON_WORLD_F` | Covert Cloak for ¥4,000. One order shared across solo and linked formats. |
| Orange League and Pallet | `EVENT_BEAT_DRAKE` and `EVENT_WON_PALLET_INVITATIONAL` | Existing wins earn recognition in the case. The practical prizes stay with their events. |

Past champions qualify as soon as they visit. Magic-checked Cup records determine eligibility, and each purchase flag is set after the item fits and the price is paid. A declined visit, full Bag or short funds leaves the order open. Standard merchants, existing first-win prizes, repeat payouts and bracket formats stay in place.

The Indigo desk records a new solo or linked World win in the existing Adventure record. A saved Championship prize receipt also supports a linked plaque for an older save. An earlier shared World Cup win with no format evidence is identified as **Format unrecorded**. These claims use Adventure flags 556–563 and the existing save checksum. The link packets, receipt format, save copy order and SRAM allocation are unchanged.

### Championship evidence

`utils/linktest/make_championship_fixtures.py` creates three disposable careers by playing New Game, Save and Continue. It injects the six healthy team members, Pokédex access and progression gates before making the first save. No bracket or receipt is written by the fixture builder. The existing link suite drives both players through Cable Club registration, controls offline round outcomes with battle hooks, plays the linked final using input, and drives the Indigo prize and reconnect paths. The single-cart test stages records to exercise a full Bag, duplicate prevention, reset and corrupt-primary recovery. See the [harness instructions](../utils/linktest/README.md).

The reported synthetic failures were reproduced by staging a finished bracket on a first-save file still carrying `WORLD_LINK_NEW_GAME_MARK`. The single-cart fixture now saves before staging a finished bracket for the current career. Cases deliberately modeling a previous trainer retain the marker.

The actual linked sequence exposed a separate defect. First-time careers could finish a linked final with an earlier New Game marker still in the saved player data. After a reset before claiming, Indigo treated the new win as a bracket from the previous trainer and withheld the prize. The fix drops the marker before writing the player copies when there is no open finished bracket to protect. If a previous trainer has an open finished bracket, the original post-save cleanup still closes it after the save is durable. A save already holding both the marker and an open finished bracket has no evidence of which career earned it. Existing previous-trainer protection still applies to that ambiguous state.

The single-cart tests report zero problems on both an earlier first save and an established career. Coverage includes a save before the final, a native linked battle result, resetting before the claim, getting the prize and linked trophy, and retaining both through backup recovery. A fresh in-game Save and Continue on each of the three new fixtures also confirms that a blank bracket no longer leaves the New Game marker in the saved data.

Two fresh careers registered and qualified in the virtual Cable Club suite. In a dedicated replay of their finals save, the linked battle stayed in sync through all 29 action exchanges and restored both original parties. Resetting before the claim kept the Ability Patch and linked trophy available. A second reset after claiming but before saving left the prize retryable. After Save and Continue, the award stayed claimed. Reconnecting with the runner-up kept the same bracket and the champion's closed record. The dedicated interruption suite passed both exchange cuts and their reconnects. Its host timeout now allows for slower emulator runs. The broader virtual cable runner also stalled during link-battle setup, so use the dedicated runs as the evidence for these paths pending physical testing.

## Checkpoint 6 — story completion and retry

Oak now records Sammy's reveal before attempting the original Master Ball gift in Voice of the Forest. A full Ball Pocket keeps a separate pending claim. The Field Book directs the player back to Oak, and the next visit offers the gift without replaying the scene. Existing saves that received the gift stay complete. The targeted PyBoy run exercised a full pocket, Save and Continue, retry and duplicate prevention. No levels, teams, campaign gates or standard prices were changed.

## Checkpoint 7 — postgame Atlas data

The existing Field Book and Quest Map already supply hints and regional leads. Keep the inventory's movie IDs distinct. A completed capture should only affect an encounter reward. Use each movie's actual scene and progression evidence for story state. Show the next learned location on the appropriate landmark and retain the map group and number for that location.

| Story ID | Availability and activity | Completion and separate reward | Learned destination |
|---|---|---|---|
| P-01 Spell of the Unown | `EVENT_GOT_MYSTICTICKET_FROM_RED` unlocks Molly's movie dialogue. `EVENT_BEAT_MOLLY` opens the search, with the inner chamber's existing statue puzzle. | `EVENT_RESCUED_PROF_HALE` completes the rescue. `EVENT_MOLLY_PATCH_PENDING` independently tracks her Ability Patch. | `RUINS_OF_ALPH_RESEARCH_CENTER` at `RUINS_OF_ALPH` ($0a). After Molly's clue, reveal `RUINS_OF_ALPH_INNER_CHAMBER` and the knocking. |
| P-02 Celebi: Voice of the Forest | Red opens the movie after `EVENT_TIME_TRAVEL_FINISHED`. Use `EVENT_BEAT_IRON_MASK_MARAUDER` to advance from Ilex to the Sammy lead. | `EVENT_OAK_WAS_SAMMY` completes the reveal. `EVENT_MARAUDER_REWARD_PENDING` tracks the original Big Nugget and `ADVF_SAMMY_PRIZE_PENDING` tracks Oak's pending Master Ball. | `ILEX_FOREST` ($11), then `OAKS_LAB` in `PALLET_TOWN` ($44) after Sammy speaks. The Field Book's prize hint becomes available when Oak holds the gift. |
| P-03 Mewtwo Strikes Back | Red's ticket opens the investigation. `EVENT_READ_CINNABAR_CLONE_REPORT` opens the clone challenge. | `EVENT_BEAT_MEWTWO_CLONES` closes the film. The canonical Mewtwo ledger separately controls its battle and capture. | `POKEMON_MANSION_B1F` at `POKEMON_MANSION` ($75), `CINNABAR_LAB` ($81), then `CERULEAN_CAVE_B1F` at `CERULEAN_CAVE` ($4e) after the report. |
| P-04 The Power of One | Red's ticket and travel to Shamouti. `EVENT_HEARD_SHAMOUTI_BEACONS` records the keeper's briefing. The Fire, Ice and Lightning `EVENT_TUNED_*_BEACON` flags can fill in any order. | `EVENT_RESTORED_SHAMOUTI_BEACONS` records the finale. The existing Silver Wing check stays separate from Lugia's encounter and acquisition record. | `SHAMOUTI_SHRINE_RUINS` at `SHRINE_RUINS` ($86); after the briefing, `FIRE_ISLAND_ROOF` ($8a), `ICE_ISLAND_ROOF` ($8b), `LIGHTNING_ISLAND_ROOF` ($8c), then return to the keeper. |
| P-05 Orange League | Use Red's permanent ticket flag and the four `EVENT_BEAT_ORANGE_CREW_*` flags. The four victories unlock Drake. | `EVENT_BEAT_DRAKE` records the title. Preserve the individual ceremony rewards. | Follow the existing Crew leads. Drake waits at `SHAMOUTI_HOUSE` in `SHAMOUTI_ISLAND` ($82). |
| P-06 Whirl and Pallet | Maintain separate `EVENT_WON_WHIRL_CUP` and Pallet states. Pallet's battle invitation requires Red, Drake, rescued Hale, the defeated Marauder, completed Mewtwo clones and a Whirl Cup win. The beacon film has its own progression. | `EVENT_WON_PALLET_INVITATIONAL` records the finals. Tracey's sketch in Oak's Lab uses that flag. | `OLIVINE_PORT` at `OLIVINE_CITY` ($27); once Ash's invitation is available, `PALLET_TOWN` ($44). |
| A-00/A-27 Awakening | The dawn sighting and Elm's research establish discovery. `ADVF_VIGIL_DONE` allows the Album presentation. Existing story flags select Elm's recognition and Ho-Oh's vigil dialogue. | `ADVF_NOTE_AWAKENING` records Elm's conclusion. Individual Johto rewards retain their own claims. | `ELMS_LAB` in `NEW_BARK_TOWN` ($01) after the vigil. |
| Tournament record | Preserve each venue's existing eligibility and result predicates. A World bracket in progress and a World win are separate records. | Use the cup win gates above. Read the individual order flags for purchase state, and the existing pending event or receipt for the original prize. | `GOLDENROD_DEPT_STORE_6F` in `GOLDENROD_CITY` ($16) for earned trophies and orders. Keep the original desks as the lead to entering cups. |

## Checkpoint 8 — release build and emulator checks

The 4 MiB crystal ROM has SHA-1 `3a1ab5a886ecd5608845484c42f6d502e8e5bdc0`. It uses 2,161,030 bytes in ROMX, with 1,658 bytes free in its used banks. ROM0 has 146 bytes free. WRAM0 has four bytes free, WRAMX has 3,028, HRAM has five and SRAM has 535. The rewards, tournament records and Championship fix add no RAM allocations or overlays.

| Check | Result |
|---|---|
| Regression | 152 passed, including wild density and seamless population persistence. |
| General | 143 passed on PyBoy and SameBoy. One optional Gearboy check was skipped because its backend was unavailable. |
| Direct ROM | `make test` passed, including the debug build, far-call, save-layout, palette and text-width checks. All 20 direct ROM tests passed. |
| Save-based postgame | All 27 checks passed, including natural script input for the campaigns, Orange League, cups, and the ordinary wild and reachability sweeps. Battle fixtures set some outcomes directly. |
| Championship prize | Zero problems in the earlier first-save and established career cases. |
| Championship trophies | The Indigo solo bracket awarded the original prize and the solo trophy alone. The linked final awarded only the linked trophy. |
| Virtual cable | Dedicated Championship final, reset, prize and reconnect cases passed. The interruption suite passed. Both players also entered the Trade Center with different last-used battle formats. |

## Remaining checkpoints

| Order | Work remaining |
|---|---|
| 2 | E1 hardware and actual link-exchange verification, plus natural check of the Mewtwo echo, original beasts and Wing routes. The core ledger and recovery are implemented. |
| 5 | Validate physical Cable Club reconnects, first-save Championship wins, and reward recovery following a power cut. |
| 6 | Evaluate the region-to-region level curve and revised adventure rewards through natural play. Pay particular attention to Whitney, the Radio Tower, the League, Red and the Orange Islands. |
| 8 | Original GBC and physical cable validation remain release blockers. Complete natural campaigns across regions and review any new evidence of progression defects before 1.0. |

Carry aquatic spawn reachability, National Park cycling cost and natural encounter-frequency measurements into final stabilization. Keep the six graphical slots and sixteen dormant records. The [roadmap](roadmap-2.1.md) tracks Story Atlas separately and keeps roaming expansion, Shadow Lugia, manifestations, capacity growth, the audiovisual overhaul, clock changes and ecology in 2.1.
