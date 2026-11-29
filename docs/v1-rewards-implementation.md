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

## Remaining checkpoints

| Order | Work remaining |
|---|---|
| 2 | E1 hardware and actual link-exchange verification, plus natural check of the Mewtwo echo, original beasts and Wing routes. The core ledger and recovery are implemented. |
| 3–4 | Alph exhibit and discovery, dance lesson, Park catching area, Kiyo's martial arts training, Rocket rescue Pokémon, fishing benefit, Dragon Clan training tied to First Scale and the festival, and a Tide Run chamber or treasure. |
| 5 | Distinct local and linked trophy records and permanent merchant unlocks using existing currencies and controlled stock. E2 requires real registration and a prize/save/reconnect sequence before any save protocol change. |
| 6–7 | H5 narrative and progression fixes, E3 verified blockers, and Story Atlas data only. Complete existing scene and location recognition and document stable predicates. |
| 8 | Full suites for the completed milestone, natural campaigns across regions, original GBC and physical cable validation. |

Carry aquatic spawn reachability, National Park cycling cost and natural encounter-frequency measurements into final stabilization. Keep the six graphical slots and sixteen dormant records. The [roadmap](roadmap-2.1.md) tracks Story Atlas separately and keeps roaming expansion, Shadow Lugia, manifestations, capacity growth, the audiovisual overhaul, clock changes and ecology in 2.1.
