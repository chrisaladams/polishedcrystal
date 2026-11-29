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

## Remaining checkpoints

| Order | Work remaining |
|---|---|
| 2 | E1 legendary migration and persistent per-identity claims. Preserve separate capture and story predicates. Cover trade-in, backup recovery, exact bird forms, Mewtwo's echo, Celebi retry, lure recovery and the original beasts. |
| 3–4 | Approved Johto rewards, tutors and permanent services. Bells lesson, Alph exhibit and discovery, kiln upgrade, Fire Night find, inherited-move Slowpoke, dance lesson, coastal discovery, park catching area, Agility Chinchou Egg, Kiyo training, Rocket rescue Pokémon, fishing benefit, Dragon Clan lesson and Tide Run chamber or treasure. |
| 5 | Distinct local and linked trophy records and permanent merchant unlocks using existing currencies and controlled stock. E2 requires real registration and a prize/save/reconnect sequence before any save protocol change. |
| 6–7 | H5 narrative and progression fixes, E3 verified blockers, and Story Atlas data only. Complete existing scene and location recognition and document stable predicates. |
| 8 | Full suites for the completed milestone, natural campaigns across regions, original GBC and physical cable validation. |

Carry aquatic spawn reachability, National Park cycling cost and natural encounter-frequency measurements into final stabilization. Keep the six graphical slots and sixteen dormant records. The [roadmap](roadmap-2.1.md) tracks Story Atlas separately and keeps roaming expansion, Shadow Lugia, manifestations, capacity growth, the audiovisual overhaul, clock changes and ecology in 2.1.
