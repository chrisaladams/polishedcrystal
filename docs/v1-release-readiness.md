# Link Edition v1.0 release readiness

## Feature freeze

QA Phase 1 starts from `09ad50a03d371ef21bbcee1b2cc8cf1aaaff60f1` (Story Atlas Phase 3). The v1.0 scope is frozen. Existing Adventure Album and cinematics are covered by defect tests. Album integration, dedicated visual and cinematic passes, additional adventures and rewards, and all 2.1 work are deferred.

The release verdict is **hold**. Emulator tests reproduced a field sprite allocation defect and a virtual link battle setup stall. The sprite write defect has a tested fix in this checkpoint. The link result still needs an independent backend or physical cable check.

## Build and memory

RGBDS 1.0.4 produced two 4 MiB MBC5 ROMs from the frozen tree. The repeat release build matched the captured release hash.

| Image | SHA-1 | SHA-256 |
|---|---|---|
| Frozen release | `acfe31a9e09814294c54250e570fdd52e105be38` | `c94fdce3fcd5dd74d684835a25da03b66550d906f7f43bcd00e88e44ad646e3d` |
| Frozen debug | `6dbed3b8953a2396392408521bdd538071a01548` | `ced2a55aa8781a3f171b1bd4954e387f542dfc08427d6ca49d79e46486387e03` |
| QA fix release | `0485cf562d4a866716d285fa39aa9bde64259a5b` | `df2b0b620e7e930b4853b8d4c065228806b4d3c9e5c50134458b471ed0465bb6` |

| Linked resource | Frozen release used / free | Frozen debug used / free | QA fix release used / free |
|---|---:|---:|---:|
| ROM0 | 16,238 / 146 B | 16,238 / 146 B | 16,241 / 143 B |
| ROMX in 133 used banks | 2,172,364 / 6,708 B | 2,172,482 / 6,590 B | 2,172,391 / 6,681 B |
| WRAM0 | 4,092 / 4 B | 4,092 / 4 B | 4,092 / 4 B |
| WRAMX | 25,644 / 3,028 B | 25,644 / 3,028 B | 25,644 / 3,028 B |
| HRAM | 122 / 5 B | 122 / 5 B | 122 / 5 B |
| SRAM | 32,233 / 535 B | 32,233 / 535 B | 32,233 / 535 B |

PyBoy 2.9.0 and SameBoy `ea667ad` were the main backends. The debug build emits existing relative-jump suggestions. The save layout check found zero moved or removed symbols among 1,513 checked. The OAM fix uses no new RAM, save space, palettes or graphical slots.

## Test results

| Run | Result | Evidence |
|---|---|---|
| Frozen regression | 152 passed | PyBoy and SameBoy. The Route 43 to Lake of Rage walk and a forced replacement in Rising Star both passed on PyBoy, CGB-0, CGB-E and AGB. |
| Frozen general | 143 passed, 1 skipped | The Gearboy cartridge comparison skipped because its MCP backend is unavailable. |
| QA fix regression | 154 passed | Includes both backends of the new sprite regression and the revised Heracross fixture. |
| QA fix general | 145 passed, 1 skipped | Clean rerun after the Heracross fixture correction. The Gearboy comparison remains unavailable. |
| Direct ROM and static checks | Passed | Frozen debug far-call check, release save layout, text width, palettes, direct AI scoring, and 20 wild reachability cases. |
| Save-based postgame | 26 passed, 1 full-audit failure | Ten reachability warnings across four maps. Native Continue from a disposable six-member save, with stage flags or outcomes injected where each script specifies. |
| Story Atlas | Passed | Existing-save boot, region gates, chapter and reward hints, shared pins, Wall Map, Fly and SRAM preservation. The original Quest Map, Field Book and existing Album also ran. |
| Rock Run regression | Fails on frozen ROM, passes on the fix | Both PyBoy and SameBoy CGB-E, through a controller step into the Training Falls bend at (19,17). |

The original postgame runner stopped producing output during the shadow-encounter check. The isolated replay passed. The first ten checks covered reachability, main story, Quest Map, saves and clock, Orange League, cameos, Whirl Cup and movie/campaign routes. The resumed batch passed 16 more, including shadow encounters, cups, cinematics, team generation, reward persistence, link checks, and the full wild encounter sweep. The placement-only replay passed. The full `--wild` sweep exceeded the 360-second retry window while still making forward progress. Six parallel shards then finished all 199 map checks and reported ten aquatic reachability warnings across four maps. The result is 26 of 27 postgame checks passed, with the full auditor completed and its findings open.

## Gameplay analyzer coverage

| Run | Evidence |
|---|---|
| World scenarios | 129 attempts at seed 1 across 57 selected maps in Johto, Kanto, Orange and postgame. 125 clean scenarios, one sprite defect and three skips. The 126 completed runs exercised 41 walks, 21 transitions, 21 menu scenarios, 22 save cycles and 21 idle periods across morning, day and night. |
| Battle scenarios | 26 attempts at seed 4 over Violet, Olivine, Mahogany, Indigo and postgame fixtures. 13 clean, 20 battles executed across 13 species, 8 no encounter, 4 setup skips, 1 tool report. The Mt. Silver report was a blackout prompt. Replaying the saved emulator state with A continued to the bedroom and restored control. |
| Early input-only play | New Game exploration visited nine maps, recorded 68 interactions and 13 battles, and ended at Lv. 9 with no badges after 101 seconds. |
| Scripted routes | The save-based campaign cases exercised Johto and Kanto leads, Red, the four Orange Crew leaders, Drake, movie sequences, the Whirl Cup and the Pallet finale. The archive, rescue, training, reward retry and legendary migration regressions stage their own prerequisites. |

World scenario placements, follower species, starting save and optional event presets are injected. Navigation and interactions then use input. The three world skips were the Elm lab arrival and two Vermilion arrivals without their expected campaign state. These are coverage gaps in that pass, with the starter and ship scenes covered through separate route tests. The short input-only run supplements the injected scenarios. A complete natural playthrough remains open.

## Findings and reproduction

| Severity | Finding | Status and reproduction |
|---|---|---|
| P1 | **Training Falls player disappears and the shadow OAM allocator overruns WRAM (L65).** | Frozen world scenario `--seed 1 --start 23 --count 1` reports the missing player. In the Rock Run, follow the east side from (12,21) to (19,17). The regression approaches the last tile by input from (19,18). The frozen build reports 192 OAM bytes used against 160 and a player offset of 224 on PyBoy and SameBoy. |
| P2 | **Rock Run can still drop rock graphics at saturation (L66).** | Replay the same crowded bend with the fix. The player and allocation guards pass. The analyzer still sees an omitted rock at (18,19), a collision-carrying object. This is distinct from the resolved overflow. |
| P2 | **National Park cycling misses about one in three VBlanks (L67).** | Reproduced in the regular Park across morning, day and night. The timing is materially worse than walking or biking the control maps. Profiler results show missed frames even on steps with no spawn attempt or placement. |
| P2 | **A wild Pokémon can spawn in Fuchsia’s isolated pond (L68).** | On the QA fix ROM, Continue from the postgame fixture and use the audit’s land placement at Fuchsia City (10,20). A water resident was allocated at (6,17). A permissive collision scan confirms that the pond has no land, border or direct warp access. The audit also flagged Beautiful Beach, Olivine Port and Vermilion Port on both ROMs. Those coastal findings remain candidates until Surf and adjoining-map access are tested in play. |
| P0 candidate | **Virtual battle setup stalls after an asymmetric party exchange (L69).** | Both players enter the Colosseum. Side A reports a swap retry and receives a different header order, while B reaches the first battle action and waits. Reproduced with Standard rules on the frozen and prior release ROMs, and in the broad and dedicated World final on the frozen ROM. Neither build completed a shared action in these rehearsals. Both test peers still reached the Trade Center after World rules. |

### Fix applied

The overworld sprite allocator now checks the total OAM space for an entire facing before writing it and reserves room for the player while earlier priorities are drawn. Fly’s player-hide helper accepts valid player slot ranges before writing. The old bound compared a wrapped byte rather than the end of the sprite buffer. Overflow therefore wrote into the adjacent sprite-animation workspace, which begins at `$C1A0`. The fix keeps the hardware cap at 40 entries and the six-slot wild Pokémon system intact. A SameBoy CGB-E write watchpoint counted 4,032 writes from the facing loop into the adjacent page range during the frozen replay and zero with the fix. The candidate used 144 OAM bytes and the player was at offset 16.

The Park Heracross fixture now uses a held Smoke Ball to guarantee its intended successful escape. The first candidate suite run failed when a level-10 lead lost the ordinary random flee roll. Escape, re-entry, one-time capture and duplicate prevention still use the real game path. The broad link runner now stops at a failed first final. A simulated replay of the observed timeout verified the fail-fast path. Later prize and reconnect cases need results from both finalists.

### Performance measurements

The existing wild profiler used real controller movement from injected map, riding state and time of day. These are PyBoy VBlank measurements.

| Map and movement | Seed | Missed VBlanks | Peak visible OAM / scanline |
|---|---:|---:|---:|
| National Park bike | 7 | 33.32% | 32 / 10 |
| National Park bike | 29 | 37.47% | 36 / 10 |
| National Park walk | 29 | 9.67% | 30 / 10 |
| Route 29 bike | 29 | 20.04% | 30 / 8 |
| Route 29 walk | 29 | 4.88% | 30 / 10 |
| Goldenrod City bike | 29 | 8.57% | 20 / 8 |

The OAM fix release measured 36.55% missed VBlanks at National Park seed 29, with 34 visible OAM entries and 10 on a scanline. The bike runs used 180 planned samples per time of day in National Park and 160 on the control maps. Across the measured walks and rides there were zero visible spawns or removals. Park seed 29 missed 34.4% even in the idle profiler bucket and 54.5% when a spawn attempt and placement both ran. The next performance pass should isolate Park object and map work before narrowing the wild-spawn contribution.

### Carry-forward review

The new suites cover the earlier Lake of Rage and Rising Star fixes, bag-full claims, fossil restoration, Sammy's reward retry, and the legendary migration and recovery paths. The synthetic Cinnabar avatar case (L36), alternate Radio Tower entrances (L37), early roamer timing (L45) and older audiovisual observations (L51, L57–L58) still lack a new grounded hardware or normal-play reproduction. The mixed-terrain encounter discrepancy (L38) remains a separate audit item from the shore-placement question. Existing cinematic lifecycle and campaign regressions ran as part of defect coverage.

### Virtual cable and other limitations

The first cable invocation found source files for an unbuilt serial extension. The reruns used the available compiled lockstep cable. It emits a PyBoy binary-layout warning for `SerialSharedMemory`. The same setup passed the dedicated Championship desk disconnect/retry, all seven quick byte-cut and reconnect cases, and post-Championship Trade Center entry. Stock and World battles reproduced the asymmetric setup issue. Save-based Championship prize and bracket checks passed. This evidence leaves the serial backend and the game's synchronization logic as separate suspects. Earlier dedicated linked finals are recorded in the [rewards implementation](v1-rewards-implementation.md#championship-evidence).

## Remaining release work

1. Reproduce Standard and World final setup with an independent accurate cable backend or two physical consoles. Verify shared actions, retries, disconnects, prize claim and reconnect before signing off on multiplayer.
2. Repeat the Training Falls approach, Lake of Rage and Rising Star on original GBC hardware. Check the remaining Rock Run graphics saturation and inspect OAM priority under real scanline limits.
3. Profile National Park cycling on hardware. Reproduce the Fuchsia pond from a normal approach and check the three coastal candidates by Surf across connections, preserving the six graphical wild slots.
4. Play through New Bark, Johto, Kanto, the four movies, the Orange Islands and Pallet on a normal save. Include repeat captures and release/trade cases for the legendary ledger, an older-save upgrade, reward pickup with full inventory and an actual linked tournament prize save. Confirm cart save/reset, backup recovery, clock, sprites, and scene handoff on the target cartridge.

To reproduce the confirmed sprite defect, run the world scenario above or `python3 qa/run.py regression --only mortar_rock_run_preserves_player_sprite --rom PATH` against the frozen ROM. For the Park result, run `python3 utils/wild/measure.py ROM OUT.json 180 NATIONAL_PARK --seed 29 --mode bike` with `WILD_PROBES=1`. The aquatic replay uses `python3 utils/audit/audit_reachability.py SAVE --wild` with the same disposable postgame fixture. The matching cable and save fixtures use the commands in the [link harness instructions](../utils/linktest/README.md).
