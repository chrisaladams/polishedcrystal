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

## Known limits
- A live sprite-animation struct forces 8x8 and is not capped by the population (draws could drop in a crowded frame).
- Tight 8x16 frames (estimate above 40) use uniform grass priority and skip effect objects (the jump shadow disappears there). Rare in measured runs; tightening the large-actor bound reduces it.
- Hybrid frames admit more actors, which costs main-loop time; in saturated scenes the engine catch-up path engages.
- Field moves were only exercised with a stand-in byte; cinematics see 8x8 (managed off).
- No hardware test.

## Cinematics and field moves (PyBoy via `qa.cine`, default vs hybrid)
route29.dawn, follower.connection, engine.fly_full and shamouti.power_of_one launched on both ROMs: same finding kinds, same frame counts (route29.dawn: 4258 vs 4286 frames from timing). Frames differ pixel-wise only from timing (NPC and animation phase); the fly frames show no mixed-size OAM. **One open finding:** route29.dawn frame 509 on the hybrid reports `oam-line-limit` (12 on a line) with the player not drawn for that one frame. Cause (hypothesis, not proven): a script step starts a sprite animation after InitSprites chose 8x16, so its 8x8 entries are shown for one frame at 8x16 size. A delay of the animation's first step is unsafe: the field-move loops (`field_moves.asm`, `celebi.asm`) draw animations without re-running InitSprites. Needs a proper fix (start-of-animation hook that re-decides the frame).

## Regression
`qa/run.py regression` (PyBoy, jobs 6): hybrid ROM 148/148; default ROM 147/148 (`wild_density_land`, ROUTE_36 grass share, the known flaky density test; jitter sweep shows 0.30 to 0.35 against a 0.35 threshold for every ROM).

## Not done

Cross-ROM pixel pairing on SameBoy (timing diverges between ROMs, so pairs rarely match; the same-ROM A/B is used instead); real field-move scenes; any hardware test.
