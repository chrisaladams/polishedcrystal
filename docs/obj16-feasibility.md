# 8x16 OBJ mode for the overworld: hybrid renderer (retained, owner-approved)

Status: **hybrid 8x8/8x16 renderer retained and being refined (emulator evidence only).** Owner decision: keep and develop the hybrid; no full 8x16 conversion. It is behind `make obj16` (`-DOBJ16`). The default ROM keeps the 8x8 renderer; it is no longer byte-identical to the pre-hybrid build because the position-dependent priority and follow-distance code is shared (not OBJ16-gated). Nothing here is hardware evidence. Measurements are PyBoy; SameBoy gives the OAM/LCDC consistency, scanline and A/B pixel results below.

## Recommendation (proposal)

Do **not** convert the whole engine to 8x16. Keep the per-frame hybrid, which already works, as an optional build, and decide whether the gain justifies its permanent cost after the owner has seen the numbers below.

- OAM entries halve for every ordinary actor and for large followers, and that raises how many large Pokémon fit on screen when OAM is the limit.
- Scanline load is **not** reduced: an 8x16 OBJ costs 16 lines even when half is blank, so the 10-per-line cap binds exactly as before.
- VRAM is **not** reduced: standard sprites need the same tiles; large-species pools grow 10% to 29%.
- Grass priority, weather and effect objects cannot be done natively in 8x16, so those frames fall back to 8x8 and lose the saving.

## Audit

- **LCDC bit 2:** the engine never set it. Only the prototype writes it, in VBlank0 right after `PushOAM`, so the size changes in the same VBlank as the OAM it describes. `ClearSprites` and every non-overworld scene see 8x8.
- **Layout:** standard sprites are stored TL, BL, TR, BR per 4-tile group, which is already vertically paired in each column. Using it in 8x16 needs only the right column to start at an even tile, so tiles 1 and 2 are swapped at load (`RepackColumns`, applied at both sprite loaders), and 8x8 frames remap the relative tile back. Sprites with legacy layouts are excluded.
- **Facing tables:** `Facings16` has 16 entries of two OBJs. Legacy facings (effects, big dolls, boats, Ho-Oh, Lugia, fruit trees and so on) have no 8x16 form.
- **Palette and priority:** attributes carry over. One OAM priority bit covers the whole 16 px column, so the feet-only grass priority cannot be independent.
- **Weather and cinematics:** each rain or snow drop would cost 16 lines, so weather frames stay 8x8. Live sprite-animation structs force 8x8. Field-move and custom-OAM scenes were not individually checked.

## Prototype design

Per frame, `InitSprites` picks 8x16 or 8x8 and publishes the choice in `hOBJ16`. It falls back to 8x8 when any of these holds: weather or its cooldown is active; any sprite-animation struct is live; a grass or effect object is on screen and the 8x8 count fits (at most `OBJ16_EXACT_MAX`, 32 entries), so priority stays exact. When the frame is tight and effects are present, 8x16 stays on and effect objects are skipped. When only grass is present it stays on with uniform priority (a feet-priority approximation). Large species carry a second pair-packed pool, with pairs deduplicated under flips. `maxents` is the 8x16 count. The wild-presence manager counts two entries per wild actor, so admission gains headroom automatically.

## Results

Sources: `/home/user/private_footage/obj16/` (private, not committed). Scripts: `qa/obj16_*.py`.

| Question | Result |
|---|---|
| Visual correctness, ordinary actors | pixel-identical in paired states |
| Charizard follower | identical across 283 paired states; 576 of 576 frames used 8x16 |
| Menus, party, battle | identical; no 8x16 frame during battle |
| OAM entries | halved for actors and large followers |
| Scanline pressure | unchanged; still caps at 10 |
| VRAM | standard unchanged; large pools +10% to +29% |
| CPU / lag | about equal in the walking and turning benchmarks (no gain, no loss) |
| Density, OAM-limited | Charizard follower visible 1.85 to 2.46; with three large wild species 1.72 to 2.32; small followers no regression |
| 8x16 coverage | fruit tree is the top blocker; 95.1% of frames across the 638-map survey were 8x16-capable |

## Regression on the prototype ROM

`qa/run.py regression` on PyBoy: 145 of 148 passed, then re-checked.

- `wild_density_habitats`: Route 36 habitat check, a known flaky test, failed again.
- `mortar_rock_run_preserves_player_sprite`: the test assumed four player OAM entries. It is now mode-aware and passes on both ROMs.
- `adventure_older_saves_migrate`: failed on obj16 only; a harness limit, now fixed without changing the test. In a saturated scene the engine's catch-up path skips `DelayFrame`, the only hook `Game.call` used to start an injected call. `qa/gb/emu.py` now also hooks `NextOverworldFrame`, and the test passes on both ROMs.

## Costs and risks

- **Per-object cost:** `InitSprites` gains a fixed pre-pass and per-object bookkeeping (about three scanlines of main-loop time in a heavy scene). In scenes already at the limit this can tip the engine into its catch-up mode. A CPU-limit scene on real hardware is unverified.
- **Mode flips:** a lag frame could flip the size and OAM non-atomically. Not observed in emulation.
- **Feet-priority approximation** in tight grass frames.
- **Effects:** tiles `$60`-`$7f` would need relocating to even-aligned blank-partner slots to become 8x16-capable.
- **Fallback frames lose the benefit** (grass, effects, weather, anim structs). The saving is highest on routes with a Charizard-class follower and wild actors, lowest in grass and rain.
- **Build isolation:** the `.o` files are shared, so `make clean` is required between the default and `obj16` builds.

## Migration cost of a full conversion (estimate, proposal)

Large: all legacy-layout sprites repacked, effect tiles relocated, weather redesigned (it cannot be 8x16), every direct OAM scene audited (cinematics, field moves, minigames), plus the full regression and SameBoy runs on both variants. The gain is OAM-only, so it matters only where OAM is the binding limit. The hybrid already captures most of it with the default untouched.

## Refinement (this checkpoint)

- **Mode switch tied to the OAM push.** The OBJ size (LCDC bit 2) is now written inside `PushOAM`/`ForcePushOAM` (`home/video.asm`), after the DMA, so it changes in the same VBlank, whichever VBlank routine pushed (VBlank0 and VBlank1, the latter used while the hybrid runs, previously left a stale size: 68 mismatching frames in the bike run, now 0). `PushOAM` is skipped while `hOAMUpdate` is set, so the size and its OAM stay together. `ClearSprites` sets the managed 8x8 state instead of writing LCDC.
- **8x8 frames pay no per-tile remap.** Column-order tables `Facings8C` (generated in `data/sprites/facings.asm`) replace the old remap block.
- **Exact 8x8 whenever it fits.** `OBJ16_EXACT_MAX` raised from 32 to 40. The object estimate is an upper bound (4 per actor, 16 per large), so a frame with an estimate of at most 40 is exact 8x8 and cannot drop an object. The SameBoy A/B (same ROM and state, 8x8 forced vs automatic) had 40 of 57 8x16 frames differ at 32 (jump shadow skipped, grass priority); at 40, 18 of 21 differ, because most frames are exact now. Estimates of 44 to 48 had real counts of 28 to 36 entries: the 16-per-large bound is loose, and tightening it from the species record (at most `2 * maxents`) is open work.
- **Weather versus population.** Weather forces 8x8 only when the estimate is at most the exact threshold; otherwise the frame stays 8x16 and the particles are left out (`hOBJ16` bit 2), so rain never removes a Pokémon.
- **Position-dependent priority.** Large actors north of the player are drawn behind it (Y-sort via `PRIORITY_LOW`); both ROMs.
- **Following distance.** Large followers are drawn `LARGE_FOLLOW_SHIFT` (4) pixels further back.

## Validation (PyBoy, `qa/obj16_validate.py`; default vs hybrid)

Walk, turns, bike, real weather transitions, live-animation stand-in, connection, party swap, crowded, multi, surf.

| Scenario | wild mean std / hybrid | dropped draw frames (hybrid) | sync_bad | drops on a flip |
|---|---|---|---|---|
| multi ROUTE_29 | 3.04 / 2.91 to 4.7 | 0 | 0 | 0 |
| Goldenrod crowded | 0.94 / 2.21 | 0 | 0 | 0 |
| New Bark | 0 / 1.9 | 0 | 0 | 0 |
| bike | 2.03 / 3.5 | 0 | 0 | 0 |
| weather (real map moves) | 1.14 / 1.9 | 0 | 0 | 0 |
| party swap | 2.12 / 4.39 | 0 | 0 | 0 |

OAM mean roughly halves; up to 3 to 4 large actors at once (1 to 2 on the default). Frame pacing is similar (bike lag share 31% default, 27% to 37% hybrid; both are heavy scenes). Mode flips: 5 to 17 per 900 frames when walking with wilds, 0 in towns.

SameBoy (`qa/obj16_sameboy.py`, CGB-E): LCDC bit 2 matches the committed mode on all 768 frames of a planted-wild run (1 flip); VBlank-end scanline distribution matches the default ROM within noise.

## Correctness and allocation (checkpoint after `73d3774a0`; PyBoy and SameBoy, emulator evidence only)

Final builds: hybrid `polishedcrystal-obj16-3.2.3.gbc` SHA-256 `758b5d4722f4b236d5fbe8476a4b2354f1b3bca10bba8c7c9609a7b106a86313`, default `polishedcrystal-3.2.3.gbc` SHA-256 `fce27f6bfb136f78677479222a501d94da5607648dc0adc426ce4674aedf15c4`; both built from the tree of the commit that carries this text. Raw results are kept outside the repository (`/home/user/private_footage/obj16/`).

**Route 29 dawn frame 509 (root cause).** It was a measurement artefact, not a renderer fault. The cinematic tracer and `oam_budget` read *shadow* OAM and applied the live LCDC OBJ size to it; on a hybrid ROM the shadow OAM of the next frame is paired with the previous frame's size, so an 8x8 frame was scored as 8x16 (and the player "disappeared" only in that pairing). `qa/cine/core.py` now reads hardware OAM for hybrid ROMs. The same investigation found two real faults that the artefact had hidden: (1) a sprite animation started *after* `InitSprites` committed 8x16 (trade animation, cups, effects) drew 8x8 entries into an 8x16 frame; (2) scenes that write 8x8 OAM themselves (Fly, flyby, heal machine) were drawn at 8x16 size with the objects around them.

**Safe animation start.** `_InitSpriteAnimStruct` now ends with `OBJ16Recompose8` (`home/sprite_updates.asm`): if the frame is 8x16 it redraws the map objects as 8x8 immediately, with `hOAMUpdate` held so `PushOAM` (which also commits the OBJ size) cannot push a half-built frame. It uses `_UpdateSpritesNow`, the unconditional entry of `_UpdateSprites`, because scripts clear the sprite-updates flag. Field-move loops that draw animations without re-running `InitSprites` therefore never share a frame with 8x16 objects, and nothing is delayed (a first-step delay was tried and rejected: it freezes those loops). Scenes with their own 8x8 OAM bracket themselves with `OBJ16BeginDirect`/`OBJ16EndDirect` (`hOBJ16Force`, which makes `InitSprites` pick 8x8): `CinematicFlight`, `CinematicFlyby`, the heal machine. Any other direct-OAM scene is covered by the "live animation struct forces 8x8" rule.

**Mode flip versus a Pokémon disappearing.** A tracer that classifies every on-screen wild actor that leaves view found three causes, none caused by the mode: `WildMonEncounter.runs_off` (a Repel-flee on contact), `ArchiveWildMon` (the actor left the retention band), and map load (`ClearObjectStructs` and connection crossing). All of these also exist on the default ROM. Over all scenarios every vanish has a classified cause and none came from a flip (the "drops on a flip" column of the earlier table counts coincidence in time, not causality; the validator now records the caller).

**A real bug found and fixed while validating.** The new per-facing estimate (`LargeEntries8x8`, called in the middle of `DeterminePriorities`) clobbered `de`; `d` is that loop's priority-table index, so after a large actor the priority list was rebuilt from index 0 and the player's entries were drawn up to 5 times (identical entries at the player's position; 12 on a line with a second actor). It was invisible to `sync_bad`. The validator now counts frames with 4 or more identical entries (`dup_frames`) and the routine preserves `de`.

**Exact large-actor entry counts.** The 16-per-actor estimate is replaced by the entries of the facing the actor draws now (`LargeEntries8x8` reads the 8x8 block set of the species record; the 8x16 pairs stay as they were). `LargeReserveBytes` still reserves capacity for the next pose. `make_large.py` also emits `LargeMax8Table` (maximum entries per species; unused by the engine yet, private output only).

**Main-loop cost.** SameBoy instruction profile (`qa/obj16_profile.py`, bike, 908 frames, same inputs): the dominant costs are shared by both ROMs: `InitSprites` 20 to 22 %, `WeatherSpriteLimitCheck` 9 to 11 %, `CheckCurSpriteCoveredByTextbox` 7 to 9 %, `_RstFarCall` 6 %. Two optimizations apply to both ROMs and leave behaviour unchanged: (1) `CheckCurSpriteCoveredByTextbox` computed each tile address with `AddNTimes` (about 10 % of the frame in crowded scenes through `Coord2Absolute`), now an inline `y * 20 + x`; (2) `WeatherSpriteLimitCheck` skips the scratch fill and counter walk when 10 or fewer OAM entries are on screen. The hybrid's own overhead is `LargeEntries8x8` (3 %) and more actors; mean main-loop end line 95.1 (hybrid, mean 1.76 large actors, max 3) versus 88.3 (default, 1.0 large actor). Population density was not reduced anywhere.

**Weather particles in 8x16 frames.** Rain, snow and the splash use tiles `$6d` and `$6e`; their even-aligned partners `$6c` and `$6f` are sprite tiles. A particle in 8x16 mode needs an even-aligned tile with a blank partner, i.e. relocating the weather tiles and the sprite tiles around them in VRAM, which is part of the full conversion that is not being done. Crowded hybrid frames therefore keep omitting particles (`hOBJ16` bit 2); no Pokémon is removed for them. Proposal, not implemented: reserve one blank odd tile at a VRAM position next to the weather tile so particles can use 8x16 entries.

## Targeted validation (final builds)

`qa/obj16_validate.py` (15 scenarios, hybrid): `sync_bad` 0, `dropped_draw_frames` 0, `dup_frames` 0, frames over 10 OBJs on a hardware line 0, in every scenario. Wild means: multi ROUTE_29 3.36, party 3.72, crowded Goldenrod 2.21, New Bark 1.91, weather 1.94, bike 3.43, anim stand-in 3.49; `large_max` up to 4.

`qa/obj16_cine_sweep.py` (every `qa.cine` recipe, hardware OAM, 25 scenes including Fly, the four flybys, the Route 29 dawn and rainbow, Shamouti): odd tiles in 8x16 frames 0, frames over 10 per line 0, frames mixing a live animation with 8x16 0, in all of them.

`qa/obj16_field_moves.py` runs the repository's own scripts (`Script_CutFromMenu` with the block it would replace, `HeadbuttScript` (including `ShakeHeadbuttTree`), `RockSmashScript`, `Script_UseFlash`, `Script_UsedStrength`, `Script_UsedWhirlpool`, `Script_UsedWaterfall`, `UsedSurfScript`) on a crowded Route 29 with the lead a native-size species, starting each from a crowded 8x16 frame: every move flips once (to 8x8 when its animation starts), with `sync_bad`, dropped draws, duplicates and per-line violations all 0 on the hybrid and the default ROM. Headbutt ends in the script's own wild battle in some runs. Not exercised: Teleport, Dig, Sweet Scent (menu-only functions without a staged map target), Fly beyond the cinematic recipe. Rock Smash uses a map object as the rock.

SameBoy A/B at the 40-entry threshold (`qa/obj16_sameboy.py`, same ROM and state, automatic versus forced 8x8): New Bark 60 of 60 and Goldenrod 60 of 60 samples identical; Route 29 15 samples in 8x16, 6 identical, 9 different. The 9 differ by the two documented approximations of a tight (above-40) frame: a skipped effect object (the jump or ledge shadow) and uniform grass priority.

Regression (`qa/run.py regression --backend pyboy`): hybrid 148 of 148, default 148 of 148.

## Final validation and the scanline limiter (December 3, 2026)

**Cause of the over-ten scanline in Venusaur Route 36.** `WeatherSpriteLimitCheck` counted every OAM entry as 8 lines tall, so in an 8x16 frame an entry covering 16 lines let an eleventh overlap. It also never ran for frames composed by `_UpdateSpritesNow` (animation start, `OBJ16Recompose8`), and entries wholly off-screen sideways still consume hardware slots (the hardware selects by Y only) but were counted as normal.

**Corrections (all in `weather.asm` unless noted).** (1) The limiter is size-aware (`weather_limit_check` instantiated for 8-line and 16-line entries, chosen from `hOBJ16`). (2) `_UpdateSpritesNow` now calls it (`map_objects.asm`). (3) Entries with X=0 or X>=168 are hidden before counting. (4) It admits in hardware priority order (lowest OAM index first) in **two passes: bodies and effects first, weather particles last**, so when a line is full a particle is hidden before any actor. (5) Wild admission (`wild_mons.asm`, `CheckWildMonRoom` and `CheckWildMonMotionRow`) counts per-row entries: 2 per body, +2 in tall grass for the grass effect, **+3 for a large actor** (up to five entries on a line). Population density was not reduced globally; only rows that already carry a large follower or a large wild actor refuse a further spawn. (`WILD_ROW_ENTRIES`, `WILD_ROW_RESIDENT_LIMIT` unchanged.)

**Result (validator, PyBoy, hardware OAM; Venusaur, Steelix and Dragonite leads; walk Route 29/Route 36/Ilex Forest, turns, bike):** frames with more than ten OBJs on a hardware line: **0 in every scenario**. The limiter still runs in some Route 36 and turn frames, but in the final ROM **every hidden entry is a weather particle** (`limiter_hidden_by_class`: Venusaur Route 36 weather 91, Steelix Route 36 weather 220, turns weather 11); no player, NPC, follower, wild-Pokémon or grass-effect entry was hidden. Before the admission fix the same scenarios hid 80 body entries over 44 frames (Venusaur Route 36: large follower 5 entries, the player 2, an NPC 2 and a large wild actor 4 on one line). The synthetic `limiter` scenario (an injected overload) hides entries by design and is not a game measurement. Wild actors that leave view are classified (flee, archive, map load) and are not the limiter.

**Known limitations.** Weather particles are dropped in the densest rows (by design, before any actor). Tight frames still omit effect objects as described above. `qa.obj16_validate` `vanish` counts wild actors leaving view for classified causes, not limiter hides. `test_wild_density.wild_density_habitats` (a 7-sample check that Water types met on land stand by the water, 1 of 7 in the failing runs) is the one regression failure on both final overlay ROMs (147 of 148). Its outcome depends on the exact ROM: it also fails on the clean no-overlay *hybrid* build and on the intermediate limiter-only ROM, and passes on the clean standard build and on earlier overlay candidates. It is therefore a small-sample, build-sensitive test, not shown to be caused by the admission change; it stays open and is recorded here rather than relaxed. Physical Game Boy Color validation has not been done.

**Performance (PyBoy, final overlay ROMs; `lag_pct` = frames over the main-loop budget, validator definition):** standard overlay, Venusaur lead: Route 29 28.4 %, Route 36 29.6 %, Ilex Forest 18.1 %, turns 18.2 %, bike 49.4 %, hardware line maximum 9 or 10, OAM maximum 22 to 32. Hybrid overlay, Dragonite lead: 40.2 %, 41.4 %, 25.5 %, 25.4 %, bike 74.6 %, line maximum 6 to 10, OAM maximum 16 to 38. `sync_bad`, dropped draw frames and duplicate frames are 0 everywhere; the hybrid carries more large actors per frame, which is the cost recorded earlier. Raw output is kept outside the repository.

**Physical playtest candidate (private, never publish).** Overlay ROMs built from this tree plus the git-ignored overlay: hybrid `9bf7fc2d45a9a27aad0c1686a1ae72c4fd5043541eb1c035aa41761f72e3534f` (symbols `988489f80d794d9093e23e7ec9c9d46e88358ebdc90d496f55860b8d4caa96a0`), standard `6a239f37fd1eba47c043059559fb9bb8c423e8f7ef4545aec70de97f8668a6cb` (symbols `008bfcf5233dd6f1d645bef3e30d2a792792d826699269f5768b99392449f20b`). The overlay carries licensed artwork: keep both ROMs private. For a hardware pass on the hybrid candidate, check on a real GBC: (1) Route 36 and Route 29 walking with a large and a regular follower (no body or follower flicker; rain/snow may thin), (2) turning in place and the bike near several wild Pokémon, (3) a rain map, (4) a Fly, Surf and Cut/Strength use, (5) save and reload with the follower on. Record the result separately; nothing here is hardware evidence.

**Clean no-overlay builds (public tree, commit `53898a451`).** Built from `git ls-files` only, standard twice and hybrid once, standard byte-identical across rebuilds: standard `abb792d1e7ae5b0c49e0fddf794be794b0d56dc3969b12335e4ddcff439298f4`, hybrid `f3840219046bce8e1d8c09baa047670bc79aa0c0e50b1ad6672c363238e66edb`. Both retain both rendering variants.

**Binding ROMs to symbols.** Each ROM is tested with its own `.sym`; `qa/gb/pin.py` writes and checks `<rom>.pin` (ROM and symbol SHA-256).

## Performance and correctness pass (December 3, 2026)

Scope: one bounded pass after the artwork milestone (`2cd17e472`); no engine redesign, no density change, no feature removed. All numbers are emulator evidence (PyBoy, SameBoy); nothing here is hardware validation.

**Candidates** (built from the working tree of this pass; overlay ROM is private): standard `q_std` SHA-256 `ae9cfb0006372305e3adbdd624a8f339c1b031db98117f35ae31aebd40d05166` (sym `bbd00723d2f238350352363e1b39fbeed13f18126d17eeca43a0aa95041e848a`); hybrid `q_o16` `d448339ec7121abdb31566419f385f171c8b4b353cfca07a0189f303a141f058` (sym `d531af6aec86513e80bdffca5841eeb98b541c95c46091997482524b6e3daf9e`). Clean no-overlay builds from the committed tree `a105a2ad2` (built twice for the standard variant, identical): standard `polishedcrystal-3.2.3.gbc` `5f8d5e7b48b9597b64615c1570996ee590dc62ed50c2054aa6f98653b49bd29f`; hybrid `polishedcrystal-obj16-3.2.3.gbc` `fb69e0d77932be71fcb96245bb82b319b5cd2166ee1c833189c6a8179b57cf66`. The overlay candidates above are private and not reproducible from git.

### 1. `wild_density_habitats`: not a migration regression
`QA_HAB_SEED` and `QA_HAB_SCALE` (new, default 11 and 1) control the test; thresholds are unchanged. 48 runs over seeds and scales on `base` (pre-migration), `i_std`, `i_o16`, `cf_std`: the **baseline fails too** at larger samples (about 13% of shore spawns near water against a 50% threshold). Strict (`strictness`) placements were 100% near water; the test only passes when the shore sample is below 5 (it is gated on `len(shore) >= 5`). Conclusion: statistical/threshold instability of a sample-gated check, not a habitat regression. The test is left for the owner to re-specify.

### 2. `wild_density_land`: a genuine, modest change (measured, not fixed)
Route 36 grass-first share over 18 seeds: base 43%, `i_std` 31%, `q_o16` 35%, `q_std` 24% (threshold 35%). Route 29 is fine and population density is unchanged. Cause (source finding): admission now weights large actors (+3) and a freshly allocated large wild actor lacks `LARGE_ACTOR_F` until after allocation, so grass and large-actor weighting interact. Proposal (not implemented, owner decision): weight the grass term per scanline half, or identify large wild species at admission. The hybrid candidate fails this one test in the regression run (147/148); standard passes 148/148.

### 3. Profile and optimization of `WeatherSpriteLimitCheck`
Profile (instructions per frame, walk and bike on Route 29/36, same maps and inputs): the two-pass limiter was the dominant new cost (`i_std` walk 4163 instr/frame, 35% of the frame's instructions); InitSprites, large-facing lookups and textbox checks were 1.5-2.1k, 0.9k and 0.9k.

Changes (`engine/overworld/weather.asm`):
- Y-bucket histogram prefilter with window sums; if no scanline window can reach 11 entries the limiter returns without walking.
- Walk restricted to the crowded Y range (stored in two counter bytes no line can reach).
- Second (weather-particle) pass skipped when no particle was seen.
- Particle classification by tile and palette (`PAL_OW_WEATHER`), cheaper and exact.
- Pre-existing bug fixed: a particle left over after its slot was dropped could be drawn orphaned (a mode mismatch); `ClearWeather.HideWeatherSprites` now hides it, and the hybrid no-weather path calls it.
Equivalence: `python3 -m qa.obj16_limiter_model 200000` (pure Python, same hidden-entry sets as the committed full walk) and the SameBoy limiter bench below record identical hidden Y values.

Controlled microbench (`qa/obj16_limiter_bench.py`: 300 identical synthetic OAM frames injected at the game's own call; instructions per call; `BENCH_SPREAD=1` spreads the actors):

| ROM, mode | before (avg / max) | after (avg / max) |
|---|---|---|
| standard, 8x8, clustered | 2487 / 3481 | 2431 / 4533 |
| standard, 8x8, spread | 2632 / 3481 | 1838 / 4317 |
| hybrid, 8x16, clustered | 2322 / 4072 | 1957 / 4617 |
| hybrid, 8x16, spread | 2380 / 4433 | 1266 / 5104 |

The average falls by 2% to 47%; **the worst case rises** (about 1.1k to 1.3k instructions) when a crowded frame needs the prefilter and then the walk. Recommendation unchanged: worst-case frames are what the hardware playtest should watch.

Scenario profile (instructions per frame, 1805-1808 frames; populations differ between ROMs because spawning is random, so only the limiter column is directly comparable to the bench):

| ROM | scenario | instr/frame | limiter |
|---|---|---|---|
| base | walk / bike | 8084 / 5337 | 663 / 292 |
| i_std | walk / bike | 11866 / 5566 | 4163 / 1262 |
| q_std | walk / bike | 9070 / 9422 | 2119 / 1879 |
| i_o16 | walk / bike | 11544 / 8592 | 3307 / 2284 |
| q_o16 | walk / bike | 7634 / 8633 | 1390 / 1497 |

### 4. Validation of the candidates
Targeted validator on Route 29 / 36 / turns / bike (lead VENUSAUR, per-line maximum, lines over 10 sprites, OAM maximum): `q_o16` line max 9/9/8/9, over-10 0, OAM max 30/28/19/30; `q_std` line max 10/9/9/9, over-10 0. Zero actor loss, scanline violations, mode mismatches and graphical corruption observed; 20-seed surf sweep clean (20/20). Regression: `q_std` 148/148; `q_o16` 147/148 (land, section 2).

### 5. Known limits (unchanged or new)
- Standard `walk_ROUTE_29`: 17 frames where a large wild actor's edge entries are hidden (under-weighted at admission, see section 2). Documented, not fixed.
- Not done: `CheckCurSpriteCoveredByTextbox` fast path (risky, ledger L85 history); an exact per-line pre-check before the walk (estimated about 6%, judged too complex).
- Tools: `qa/obj16_limiter_bench.py`, `qa/obj16_limiter_model.py`; `QA_HAB_SEED`, `QA_HAB_SCALE`.
- Hardware checklist (owner, physical GBC): worst-case crowded frames (Route 29/36 with weather), bike, surf, large wild actors at the edge, and any flicker or slowdown against the previous candidate.

## Large wild actors at admission: investigated, not adopted (December 3, 2026)

Owner request: identify large wild Pokemon at graphical admission from species metadata instead of `LARGE_ACTOR_F`. Implemented (`WildStructIsLarge` in `large_actor.asm`, `WildMonStructIsLarge` in `wild_mons.asm`, using `GetWildMonSpriteSpecies` and `FindLargeRecord`, the same test `AllocateObjectStruct` makes) and measured, then **reverted from the engine**; it is kept in history as commit `eb0748797` (`git show eb0748797 -- engine`). Emulator evidence only.

Controlled comparison: `QA_VAL_SEED` (new; offsets the validator's planter seed) walk sweeps, Venusaur lead, per seed "any limiter hide frame":

| Build | Route 29 | Route 36 |
|---|---|---|
| standard before / after | 3 of 7 / 0 of 9 | 2 of 7 / 2 of 9 |
| hybrid before / after | 3 of 7 / 3 of 7 | 5 of 13 / 13 of 13 |

- Standard Route 29 actor-edge hiding: resolved by the change (the cause was the missing flag on a freshly allocated large actor).
- Route 36 grass-first share: **not** resolved (about 22% after, 24% before, 43% pre-migration; threshold 35%). Removing the grass weight entirely did not change it (about 20%), so the grass accounting is not the cause; the drop comes from another admission change since the baseline and is still unexplained.
- Hybrid: more hide frames on Route 36 in every seed (13 of 13 against 5 of 13), with long static crowds on one map row (the player, a large follower, fixed NPCs and a wild actor). Cause not established (hypothesis, untested: heavier weights stop wild actors from stepping, which freezes a crowd). The default-size regression passed 148/148 on both builds with the change, so the density tests do not see this.
- Graphical safety held throughout: at most 10 sprites on a line, no dropped draws, no duplicates; the synthetic limiter scenario reports the same 120 mismatches as before the change.

Decision: the playtest candidate stays on the previous engine (rebuilt from this tree, byte-identical to the earlier candidates). Owner decision needed: adopt `eb0748797` for the standard build's Route 29 gain at the cost of the hybrid's Route 36 crowding, or look for the Route 36 cause first.

### `wild_density_habitats`
The test now separates strict placement (the habitat rule, held to at least 90% when 3 or more samples) from permissive fallback (reported, not judged); thresholds were not lowered and the overall Flying check (60%) stays. Measured at scale 4, 6 seeds: Flying strict 41/41 and 47/47 by habitat; Water types on land strict 1-2 per run, all by the water, fallback 0 of 4 to 13 by the water (the pre-migration baseline's fallback shows the same). The shore strict gate is rarely reached at the default sample size.

### Final checksums (private overlay candidates, reproduced from the tree of this commit)
Hybrid `d448339ec7121abdb31566419f385f171c8b4b353cfca07a0189f303a141f058` (sym `d531af6aec86513e80bdffca5841eeb98b541c95c46091997482524b6e3daf9e`); standard `ae9cfb0006372305e3adbdd624a8f339c1b031db98117f35ae31aebd40d05166`. With the strict/fallback test: habitats passes on both; `wild_density_land` still fails on the hybrid at the default sample (Route 36) and passes on the standard build. Experimental `eb0748797` builds: hybrid `4a251ff8e73c1180aa8c7131ba7f505eab53208b1535b2ac840da54f2af10827`, standard `b71dfea21b3beec5de0c1f9a5476bc2b1aab3809676c7909c825fdfb9104d87a` (148/148 each).

## Route 36 crowding and grass distribution: root-cause investigation (December 3, 2026)

Bounded investigation after the species-admission experiment was reverted. Tool: `qa/obj16_crowd_trace.py` (the regression's own walk and boot, `SMOKE`, seeds and scale controlled; execution hooks at the game's spawn/step rejection labels, shadow-OAM demand at the limiter call). Emulator evidence only; no engine change was made, the hybrid candidate is unchanged (`d448339e...`, see above).

**1. Natural crowding is not the problem; planted crowding is.** With the natural population (nothing planted, regression boot), 24 seeds on Route 36: no frame asked for more than 10 entries on a line in any of the three builds (baseline, standard, hybrid; most demand 10). (An earlier 6-seed run on the validator's Venusaur boot saw 42 such frames on the hybrid, 0 on the others: that boot's follower and fixed NPCs share the rows.) The long limiter episodes seen by `obj16_validate` come from its planter offering the large species, together with the player, a large follower and fixed NPCs sharing one map row (a static crowd; admission never gets to refuse the player walking into a row).

**2. Movement restrictions are not trapping Pokemon.** `CheckWildMonMotionRow` only judges vertical steps, and a refusal just makes that Pokemon stand for the turn; each decision picks a random direction again (`WildMonWander`), so alternatives are tried naturally. Measured over 24 seeds: horizontal steps are never refused; vertical steps refused 16.0% (baseline), 11.8% (standard), 14.3% (hybrid). No difference that could explain a freeze.

**3. Grass-first share** (Route 36, land class, 24 seeds, regression boot): baseline 43% (95/223), hybrid 38% (91/239, within noise of the baseline), standard 22% (49/220). The hybrid has no regression; the earlier default-size failure was a small sample (about 10 land placements). In the standard overlay build the share declined across builds (12 seeds each): migration start 40%, after the grass-aware row admission and limiter commit `8ff3c8163` 30%, then 26%, 23%, 22%. Where grass candidates are refused (12 seeds, strict phase, candidates on grass): baseline 117 refused / 44 placed (row 13, neighbour 42, spacing 42, object 20); standard 114 / 20 (row 27, neighbour 51, spacing 32, object 4); hybrid 97 / 32 (row 79, neighbour 14, spacing 3, object 1). The standard build refuses grass candidates by the row rule about twice as often as the baseline and accepts about half as many, but the same admission code runs in the hybrid with a different outcome, so the rule alone does not explain it and a build-dependent factor is still unidentified. No straightforward correction was demonstrated; no weights were changed.

**Remaining limitations:** the standard overlay build's Route 36 grass-first share (22% against a 35% test threshold; `wild_density_land` passes at its default size on the standard build only because of sample size); static crowds of player, large follower and NPCs on one map row, where the limiter hides the lowest-priority entries (never more than 10 on a line); a build-dependent factor behind the standard build's grass decline, for a future investigation if the standard renderer becomes a shipping target. Remaining minor graphical issues are left to physical playtesting.

### Strict Water-type placement validation
`wild_density_habitats` keeps the strict/fallback split and adds a targeted pass: a Water type (Psyduck) is offered for every land spawn on Routes 32, 30 and 35 (the species is the test's; the place, strictness and habitat rule are the game's), repeated with new seeds until at least 8 strict placements exist (never more than 4 passes). Result: hybrid 8 strict, all by the water (fallback 3 of 42); standard 15 strict, all by the water (2 of 95); baseline 10 strict, all by the water (2 of 48). Strict placements must be at least 90% by the water once there are 5; fewer withdraws the `wild.habitat` coverage tag instead of passing silently.

## Known limits
- A tight 8x16 frame (estimate above 40) uses uniform grass priority and omits effect objects (shadows) and weather particles. Tight frames are the minority in measured runs; relocating effect and weather tiles (see above) is the way to remove the limit and is not part of this work.
- Hybrid frames admit more actors, which costs main-loop time; in saturated scenes the engine catch-up path engages (frames over budget 22.7 % hybrid versus 15.1 % default on the bike scene, with 1.76 versus 1.0 large actors on screen).
- Teleport, Dig and Sweet Scent were not exercised; Rock Smash used a stand-in object for the rock.
- No hardware test. All measurements are PyBoy and SameBoy.
