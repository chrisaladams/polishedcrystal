# Link Edition v1.0 release readiness

## Feature freeze

QA Phase 1 starts from `09ad50a03d371ef21bbcee1b2cc8cf1aaaff60f1` (Story Atlas Phase 3). The v1.0 scope is frozen. Existing Adventure Album and cinematics are covered by defect tests. Album integration, dedicated visual and cinematic passes, additional adventures and rewards, and all 2.1 work are deferred.

The [Phase 3 hardware playtest candidate](#qa-phase-3--hardware-playtest-candidate) remains the tagged fallback. The [adaptive and experimental habitat-first builds](adaptive-wild-population.md) are the later population checkpoints and were scoped exceptions to the freeze. The owner has reported [visual playtest observations](issue-ledger.md#visual-playtest-observations). Public v1.0 sign-off still requires the physical hardware, link and comprehensive natural-play checks. The [cinematic tooling milestone](cinematic-workbench.md) is the next development task.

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
| P2 | **Rock Run drops fixed obstacle graphics at saturation (L66).** | Reproduced after the Phase 1 overflow fix. The Phase 3 build draws those rocks as Cave terrain, preserving collision and inspection. |
| P2 | **National Park cycling misses about one in three VBlanks (L67).** | Reproduced in the regular Park across morning, day and night. The timing is materially worse than walking or biking the control maps. Profiler results show missed frames even on steps with no spawn attempt or placement. |
| P2 | **A wild Pokémon can spawn in Fuchsia’s isolated pond (L68).** | On the QA fix ROM, Continue from the postgame fixture and use the audit’s land placement at Fuchsia City (10,20). A water resident was allocated at (6,17). A permissive collision scan confirms that the pond has no land, border or direct warp access. The audit also flagged Beautiful Beach, Olivine Port and Vermilion Port on both ROMs. Those coastal findings remain candidates until Surf and adjoining-map access are tested in play. |
| P1 | **One console retries battle setup while the other enters the battle (L69).** | Phase 1 reproduced this in Standard and World. Phase 2 traced the split to the verdict parser after a successful party exchange. The corrected reader accepts the observed framing and both consoles complete the battle in emulator tests. Physical cable verification remains open. |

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

Phase 1 used the compiled PyBoy lockstep cable. Championship desk disconnect and reconnect, all seven quick byte cuts, and post-Championship Trade Center entry passed. Stock and World battles reproduced the asymmetric setup issue. Earlier successful linked finals are recorded in the [rewards implementation](v1-rewards-implementation.md#championship-evidence).

## QA Phase 2 — multiplayer synchronization

The comparison starts at `640b875f84bdbef1d79cefaeb632aa0dd4bd2b13`, which includes the Phase 1 sprite correction. Both builds use RGBDS 1.0.4 and produce 4 MiB MBC5 ROMs.

| Image | SHA-1 | SHA-256 |
|---|---|---|
| `640b875` release | `0485cf562d4a866716d285fa39aa9bde64259a5b` | `df2b0b620e7e930b4853b8d4c065228806b4d3c9e5c50134458b471ed0465bb6` |
| `640b875` debug | `aedbfe6ddd2d7ace66b4827a3ed2ab7bf6310e35` | `08697ced354097db5a158acc6b72828de46b73c44ad7d73d4d733daf66ef9e9a` |
| Phase 2 release | `3de70249371615a1f1e79e18361b92ab19aa8992` | `fe902b2bc4d45f57d7abe2bdb3b64b4fc58fbfe7e4271361f209c9da6ee90e1c` |
| Phase 2 debug | `1ee934e87c316e35fa5c204832531da281ec9850` | `3c0e969e0f84b8c5d71136be60f5382588ba44ff97c782d54b4184129de7510d` |

ROMX grows by 24 bytes in both variants. Free space across the 133 occupied ROMX banks is 6,657 B in release and 6,539 B in debug. ROM0 has 143 B free, WRAM0 4 B, WRAMX 3,028 B, HRAM 5 B and SRAM 535 B. All RAM allocations are unchanged. The change runs once per setup attempt and adds no work to the battle turn or overworld loops. The existing same-build battle check still applies. Plan to update both cartridges together for battles. The packet format and trade version are unchanged.

### First divergence and correction

`LINKTEST_TRACE_SETUP=1` reproduced the `640b875` stall in Standard and World under PyBoy 2.9.0. Side A drove the clock (`hSerialConnectionStatus=$02`), side B listened (`$01`). Registration and the party swap completed. Each side received the other's sent-party and received-party fingerprints in the expected mirrored order. Both random-number fingerprints matched and both local verdicts were `$1A`.

| `640b875` Standard verdict | Side A, clock | Side B, external |
|---|---|---|
| Sent after framing | `1a 1a 1a 1a` | `1a 1a 1a 1a` |
| Received prefix and verdict | `fe fd fd fd fd fd fd 1a 1a 1a 1a` | `fd fd fd fd fd fd 1a 1a 1a 1a` |
| First byte examined by old parser | `fe` | `1a` |
| Setup outcome | Zero approvals, one swap retry | Four approvals, enters battle |
| Action exchange entered | 0 | 1 |

The title used `$FE` as the serial no-data value. `LinkFailsafe_VerifySetup` skipped only `$FD` preambles before counting four verdict copies. An `$FE` at the start made it count the framing instead of the approvals. Both sides had switched from serial-only interrupts to serial and VBlank by the count. A retried the initial exchange while B waited in the first action. The Phase 2 reader skips leading `$FD` and `$FE` only while four verdict bytes still fit in the received buffer. It still requires at least three approvals and a successful local verdict. Send bytes, interrupt handling, retries and timeouts retain their existing rules.

The PyBoy cable build imports a `SerialSharedMemory` object of 144 bytes where some compiled modules expect 112. The extension adds lockstep fields after the original fields. The warning and the leading `$FE` both remain on the successful PyBoy comparison, isolating the ROM's response to the byte. A separate SameBoy `ea667ad` CGB-E run interleaved two cores by instruction and clocked the cable one bit at a time through its serial callbacks. Both ROMs passed clean Standard setup in that run. Injecting the observed prefix into the clock side's receive buffer reproduced the retry/action split on `640b875` and passed with the correction, without PyBoy or its ABI warning. This isolates the parser defect. The origin and frequency of an unsolicited `$FE` on a physical cable remain unmeasured.

### Focused results

| Check | Result |
|---|---|
| Before and after, PyBoy | `640b875` Standard and World each stalled at 0/1 action entries. The corrected ROM received the same prefix and reached 2/2 in both short replays. Adding another `$FE` with the harness hook reproduced the split on the baseline and passed on the fix. Standard on `3a63118` reached 1/1 in one control and stalled at 0/1 in another. |
| Complete battles, PyBoy | Standard 29, Random 33, Rising Star 19, Unrestricted 43, World 35 matched action exchanges. Both parties restored in every run. Normal, Rising Star, Unrestricted and World kept the other player's team under the correct Friend Battle rules. Random kept neither team. |
| Timing and reconnect, PyBoy | Standard resumed with 7, 5 and 7 mirrored exchanges after 12-, 240- and 1,100-frame cuts. The long cut produced a cable-out notice on the clock side and a waiting notice on the peer. Both resumed after reconnection. Both desks refused a format mismatch and a mixed-build battle. Standard paired actions passed with different previous formats (`world,random`). |
| Championship, PyBoy | The full suite and all seven quick cuts finished with zero reported problems. The full suite used Cable Club registration, a linked final, prize claim and reload, linked plaque, duplicate prevention and reconnects. It also exercised offline and mismatched opponents, one-sided record copies and a noisy desk session followed by a clean one. The prize test passed on first-career and established saves, including solo/linked plaque distinction, dirty or interrupted save scenarios, full Bag retry and backup recovery. |
| Trade and prior saves, PyBoy | Squirtle and Totodile swapped through the real trade menu on first-career saves and on linked finalists with different previous formats (`world,normal`). Both parties matched the expected primary and backup save data. The established-career fixtures include a linked winner with an open prize claim. A third trade completed with one console on `640b875` and one on Phase 2. |
| Direct ROM and save checks | All `make test` checks passed. Nine verdict packets passed on release and debug, including the observed framing, a damaged verdict copy, rejected verdicts, truncation and the buffer boundary. Desk link checks, options, format rules, Friend records and battles, cup eligibility, bracket and World plan checks passed. The Random generator passed 300 teams. Three legendary tests passed, including the real trade save routine with staged ownership. The layout check found zero moved or removed symbols in 1,513 checks. |
| Independent emulator, SameBoy CGB-E | Clean Standard reached two mirrored actions on each build, and the fixed World final reached 2/2. With the prefix injected in Standard, `640b875` stalled at 0/1 and Phase 2 reached 2/2. This was a receive-buffer injection after the serial transfer. |

Linked desk, trade and battle inputs run against the actual UI. The test saves use injected teams and progression gates. Friend Battle and offline Championship tests stage teams or battle outcomes. Direct packet and power-loss tests stage data at the affected boundaries. The harness now releases its lockstep wait if a worker fails. With a missing save on A, B exited and the runner reported the error. Mid-battle waiting is the existing design after a sustained cable disconnection. The native action exchange resumes when the line returns and has no automatic exit. See [link harness commands and the physical cable procedure](../utils/linktest/README.md).

## QA Phase 3 — hardware playtest candidate

Build from `6dd68b9314824ad087ed519e0dffc7a21a29cc1b` or the documentation and test checkpoint that follows it. With RGBDS 1.0.4, run `make tidy && make -j8 crystal`. Flash the resulting release file, `polishedcrystal-3.2.3.gbc`.

| Cartridge check | Verified value |
|---|---|
| SHA-256 | `2bc9723ca3f836385e57b05304a6f80366e7e7bc341ee1de247878462900ae1c` |
| SHA-1 | `76e97c1dcfd71a2c52d3d9fb07f27e6da827b597` |
| ROM and SRAM | 4,194,304 bytes, 256 ROM banks, 32 KiB battery-backed SRAM in four banks |
| Header | `PKPCRYSTAL`, CGB flag `$80`, MBC5+RAM+BATTERY `$1B`, ROM size `$07`, SRAM size `$03` |
| Integrity | Nintendo logo matches, header checksum `$3D`, global checksum `$F695`; both recomputed from the file |
| RTC | Software clock. The cartridge needs no RTC. Save in-game to retain the time. |

Use a cartridge or flash-cart configuration that supports the full 4 MiB MBC5 image and 32 KiB persistent SRAM. The ROM's physical banking and saving remain to be verified on the actual cartridge. Phase 3 uses 157 extra bytes of banked ROM against Phase 2, with 6,500 bytes free in the occupied ROMX banks and 143 free in ROM0. RAM and save allocations match Phase 2. Six existing Cave BG tile slots hold the rock art.

### Sprite findings and regression evidence

| Check | Phase 2 baseline | Phase 3 result |
|---|---|---|
| Training Falls at (19,17) | At the east bend, shadow allocation rejected three rock facings. A fully off-screen facing cost four entries. The visible facings still needed 44 entries. Hardware OAM held 32 visible entries with six sprites on the busiest line. | The fixed rocks use background terrain. OAM fell from 144 to 64 allocated bytes, with 16 visible DMA entries and four per scanline. The eight blocked tiles and their inspection text remain. The three Strength boulders still move and retain their saved positions. |
| Original Rock Run overflow (L65) | Phase 2 already guards the writer and Fly's hide range. | Player visibility passed in PyBoy, SameBoy CGB-0 and CGB-E. A SameBoy write watch on the sprite writer found zero writes beyond `$C1A0` during Continue and movement on an earlier Training Falls save. |
| Full OAM during weather | The direct empty-slot scan could return `$C1A0` when all 40 entries were assigned. | The scan rejects a full table and confines weather allocation to its own slots. Direct tests also check the last free weather slot, full walking and fishing facings, and Fly. |
| Targeted world analyzer | 33 clean of 35 scenarios over 17 maps. Both failures were Training Falls, at night with Totodile and at morning with Abra. | 35 clean, zero skips. The comparison includes crowded town and indoor scenes, forests, caves, shorelines, Orange Islands, menus and map transitions. Placement, follower and some progression states were staged. |
| Existing scenes | Staged Raikou storm peaked at 39 DMA entries and eight per line. | 40 entries and eight per line, with the same 2.2% missed VBlanks. The staged legendary and adventure probes finished 10 of 11 on each build. The Echoes timing driver stopped short on both. The separate campaign test passed native Ilex time-travel entry. Cinematic lifecycle, movie events and Orange League checks passed. |

The [before](qa-screens/rock-run-before.png) and [after](qa-screens/rock-run-after.png) captures show the same PyBoy bend with Totodile and default progression. Reproduce the placement with `python3 -m qa.gb.world_scenarios --seed 1 --start 23 --count 1 --jobs 1 --rom ROM --out DIR`. The input regression starts at (19,18) and steps north. The [sprite checks](qa-av.md#sprite-allocation-and-training-falls) cover general OAM behavior as well.

Two-seed field walks recorded 0 visible spawns and 0 removals on both builds. Retried residents restored exactly in 45/45 baseline and 51/51 Phase 3 returns. Average active wild occupancy was 2.07 → 2.01 and visible density was 1.35 → 1.09 across the wild maps, with differing RNG draws and route interruptions. A separate matched-RNG renderer control over 576 walking samples in Ilex Forest, Union Cave, and Route 32 matched both builds at 1.70 active and 1.23 visible. Missed VBlanks in that control matched at 3.29%. The two-seed aggregate moved from 4.79% to 4.71%, and DMA peaked at 34 entries and ten per scanline in both. Surf samples also showed zero visible spawn or removal events. These are emulator samples of the existing six-slot system.

The rebuilt release passed all 11 supported Mortar regressions, the direct OAM and nine link-verdict cases, and the Story Atlas input test with an existing save. The input-only smoke reached starter selection, three battles and eight maps. A Start-menu save from that run survived an emulator power reset and loaded the same starter, level and location. The Standard virtual cable smoke reached two paired actions. Lake of Rage, Rising Star, menu and door restoration, and wild presence checks passed during Phase 3. The SRAM audit checked 1,513 labels with zero moved or removed.

### Tonight's physical cartridge checklist

1. Back up the cart's existing save. Select 4 MiB MBC5 with 32 KiB persistent save RAM in the flasher. If it supports ROM readback, compare that file's SHA-256 with the value above.
2. Boot on the GBC, start a disposable New Game and choose a starter. Walk to another map, finish a battle, and open and close Start. Save, power off, then Continue. Verify the starter, map, and saved time.
3. On a disposable copy of an existing save, Continue, open the Town Map and toggle Story Atlas. Check that progress, party and map return correctly. If the save is in Training Falls, approach (19,17), inspect the rock at (18,19), test a blocked step and push one Strength boulder. Save and Continue again.
4. Walk through a crowded map and an active weather area. Check the player and follower while moving, then recheck after closing a menu. With two cartridges on the same build, follow the [physical cable procedure](../utils/linktest/README.md#physical-gbc-cable-sign-off).

National Park cycling (L67), aquatic placement (L68), the natural campaign playthrough, and original hardware checks are still open. They do not prevent an ordinary supervised playtest. Stop and preserve the save copy if physical testing finds corruption or a repeatable crash.

### Hardware playtest sign-off — 2026-11-30

The source for this candidate is tagged `v1.0-hardware-playtest-2026-11-30`. Two clean builds from `004b711a6b3b2100bc9aa5c59d1067b24b655ba3` produced the Phase 3 SHA-256 above byte for byte. The sign-off commit changes documentation only. The exact local copy is `polishedcrystal-3.2.3-hardware-playtest-2026-11-30.gbc`.

Build with RGBDS 1.0.4. Pin the title-screen copyright year so the hash remains reproducible after 2026.

```sh
make tidy && make -j8 crystal 'COPYRIGHT=@2026 RANGI42 v3.2.3'
shasum -a 256 polishedcrystal-3.2.3.gbc
```

- **Release configuration.** The clean build used the standard `crystal` assembler flags. The release symbols and data confirmed normal options and bedroom radio behavior and exclusion of the debug walk-through-walls branch. Debug grants and battle diagnostics are assembly-time gated. Wild profiling, serial fault injection and scenario staging run in host-side test tools.
- **Cartridge and clock.** The header and checksums matched the table above. Direct PyBoy mapper checks selected five ROM banks including `$80` and `$FF` and independently wrote and read all four SRAM banks. The legacy hardware-clock, software-clock and backup-save fixtures passed the software clock test.
- **Save continuity.** The SRAM audit found zero moved or removed labels. A Phase 2 save at the Training Falls bend passed button-driven Continue, Start-menu Save, power cycle and Continue with the same player ID, party size, lead species and level, and position. The candidate's input-only starter save also loaded at Elm's Lab with its level 5 Cyndaquil. Three targeted legendary migration, recovery and acquisition-history regressions passed, including simulated backup recovery. Keep an untouched copy of the 32 KiB save before flashing or upgrading.
- **Known issues.** Cycling can stutter in National Park (L67). Wild Pokémon can appear in an isolated Fuchsia pond (L68). The Tide Run Lugia scene and Dance Theatre performance can reach the scanline sprite limit (L57, L58). Cutting power during a Friend Team update can lose that cached opponent team (L3); battling that friend again restores the cache.

The focused review found no known open issue that invalidates ordinary solo progress. Original GBC cartridge retention, actual cable behavior and a full natural campaign remain release validation gates. This checkpoint is the hardware playtest candidate.

### Targeted follow-up to the hardware playtest

The original `v1.0-hardware-playtest-2026-11-30` tag and its ROM remain the fallback. The follow-up fixes L68 by checking shoreline candidates against the existing local reach grid in a combined walk-and-Surf mode. Shore placement previously skipped the grid, so ordinary water collision alone could let a candidate through. The check runs on spawn searches, reuses the grid across compatible map-entry attempts, and preserves the six active slots and sixteen dormant records. Water reachable only by leaving the local window may be skipped until the player approaches by a valid route.

PyBoy passed all 21 direct wild reach tests and the targeted map audit on Fuchsia City, Route 32 and Lake of Rage. A direct placement check on the loaded Fuchsia map at (10,20) accepted the pond tile (6,17) on the fallback and rejected it on the follow-up. Route 32 retained aquatic residents on foot and while Surfing. The Route 32 and Lake of Rage samples logged zero visible spawns or removals. Original cartridge validation is pending.

The Friend Team power-cut test (L3) compared all four SRAM banks. The interrupted write changed only the cached record being replaced and the normal SRAM access counter, which is reset at boot. Both campaign save copies and the other Friend Team remained byte-identical. A fresh emulator boot from the interrupted image successfully continued the same campaign. The existing marker still makes the interrupted cache slot read as empty. Preserving the previous copy would require reserved SRAM and a recovery transaction, so this checkpoint adds coverage and defers that change.

**Known issues on the follow-up ROM.** National Park cycling can stutter. Crowded Tide Run and Dance Theatre scenes can reach the scanline sprite limit. Power loss while replacing a Friend Team can discard that cached opponent. Battling the friend again restores it. Cartridge save retention and cable operation still need physical validation.

The follow-up file is `polishedcrystal-3.2.3-hardware-playtest-followup.gbc`. Use the same pinned release command and cartridge configuration above. Its SHA-256 is `cc524668f529b44aef1a769e2ce854d296b41528d5cd25ef8056db8f8462c955`.

### National Park performance checkpoint

Baseline `098598f`. In PyBoy, the detailed Park cycling sample attributed about 40,200 CPU clocks per overworld loop to object processing, including 17,000 for full palette scans. Sprite construction took about 21,500 clocks, player-step map preparation 4,500, and per-frame glow checks 6,500. The object phase includes NPC and resident processing. The palette scan was measured inside that phase. The baseline missed 32.1–32.9% of VBlanks on sampled steps without a spawn attempt or placement.

Glow lookup now indexes a collision table directly. Palette matching reuses each slot's bit for both type comparison and marking the slot in use. It retains the same scan order, type and glow matches, weather reservation and allocation policy. The detailed Park replay measured about 15,100 clocks per loop for full palette scans and 3,300 for glow checks. These approximate timings use PyBoy hooks at phase boundaries and the divider and scanline registers. They include interrupt time.

The [wild profiler](../utils/wild/measure.py) used seeds 7 and 29, the same movement mode and starting fixture per pair, and up to 90 samples per seed at each of three times of day. Differences in execution timing can change route interruptions and later encounter draws. Missed-VBlank rates pool measured frames. Population values average the two seed means.

| Route and mode | Missed VBlanks | Longest miss streak | Mean active / visible | Peak shadow OAM / scanline |
|---|---|---|---|---|
| National Park bike | 36.08% → 33.82% | 13 → 13 | 3.83 / 2.10 → 3.77 / 2.22 | 36 / 10 → 36 / 10 |
| National Park walk | 11.60% → 9.21% | 7 → 6 | 3.75 / 2.11 → 3.82 / 1.99 | 34 / 10 → 30 / 10 |
| Route 29 bike | 19.20% → 18.18% | 9 → 7 | 3.12 / 1.56 → 3.04 / 1.46 | 26 / 8 → 28 / 8 |
| Goldenrod bike | 9.00% → 7.77% | 3 → 3 | 0 / 0 → 0 / 0 | 20 / 8 → 20 / 8 |
| Ilex Forest walk | 1.42% → 1.17% | 4 → 3 | 1.27 / 0.60 → 1.93 / 1.46 | 16 / 6 → 16 / 6 |
| Route 32 walk | 7.60% → 6.23% | 5 → 6 | 2.52 / 1.35 → 2.71 / 1.77 | 30 / 10 → 28 / 10 |
| Route 32 Surf | 0.45% → 0.44% | 6 → 4 | 2.65 / 1.48 → 2.29 / 1.50 | 22 / 6 → 22 / 4 |

Park cycling by seed was 35.65% → 30.83% and 36.52% → 36.67%. The worst sampled Park bike spawn attempt took 4 → 5 VBlanks. Graphics activation peaked at 2 on both builds. Across the seven scenarios neither build logged a visible spawn or removal. Completed Park bike retraces saw 4 → 4 reactivations, with 4 → 6 residents found on their last cached tile. Residents can also return while dormant, so these two counters count different events. The direct wild tests also passed exact identity and position restoration and the six-slot check.

Passed three direct palette tests (all 256 collision values, type/glow/weather matching, new slot allocation), 21 wild tests, the direct OAM and weather test, and the software clock and legacy-save test. Staged Tuesday entry followed by officer interaction through buttons enrolled the player, gave 20 Park Balls, started the timer and allowed movement in the contest map. Normal exploration was exercised by the profiler.

The release adds 220 bytes of banked ROM and uses the same WRAM and SRAM layouts. The exact file is `polishedcrystal-3.2.3-hardware-playtest-national-park.gbc`, SHA-256 `26364a128440919f27a23f62ba485c64b371b455873e79c4e0733f665331db1c`. Use the pinned release command and cartridge configuration above. The `098598f` follow-up ROM remains the immediate fallback. L67 remains open above the 15% target. Original GBC timing and cable validation are pending.

### Adaptive wild population playtest

The [adaptive population checkpoint](adaptive-wild-population.md) increased pooled visible density in the focused walking, cycling and surfing samples with zero visible lifecycle events or DMA scanlines over ten. Walking missed VBlanks rose from 4.16% to 4.63%. Park cycling stayed above 30%. The National Park candidate and the original hardware tag remain fallbacks. Physical cartridge and link-cable validation are pending.

## Remaining release work

1. Run the physical GBC cable procedure. L69 is fixed in the emulator cases and remains a physical release validation gate. Confirm two-sided exit and reconnect after a sustained cable interruption and validate save and prize behavior on the target cartridge.
2. Repeat the Training Falls approach, Lake of Rage and Rising Star on original GBC hardware. Verify the Phase 3 sprite and weather corrections at physical scanline limits.
3. Profile National Park cycling on hardware. Spot-check Fuchsia and the remaining coastal audit candidates by Surf across connections.
4. Play through New Bark, Johto, Kanto, the four movies, the Orange Islands and Pallet on a normal save. Include repeat captures and release/trade cases for the legendary ledger, an older-save upgrade, reward pickup with full inventory and an actual linked tournament prize save. Confirm cart save/reset, backup recovery, clock, sprites, and scene handoff on the target cartridge.

To reproduce the confirmed sprite defect, run the world scenario above or `python3 qa/run.py regression --only mortar_rock_run_preserves_player_sprite --rom PATH` against the frozen ROM. For the Park result, run `python3 utils/wild/measure.py ROM OUT.json 180 NATIONAL_PARK --seed 29 --mode bike` with `WILD_PROBES=1`. The aquatic replay uses `python3 utils/audit/audit_reachability.py SAVE --wild` with the same disposable postgame fixture. The matching cable and save fixtures use the commands in the [link harness instructions](../utils/linktest/README.md).
