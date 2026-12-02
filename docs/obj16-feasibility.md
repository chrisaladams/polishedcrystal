# 8x16 OBJ mode for the overworld: feasibility and migration cost

Status: **limited prototype built and measured (emulator only).** It is behind `make obj16` (`-DOBJ16`); the default ROM is unchanged (byte-identical to the pre-change build, sha1 `9700cd2ebec1`). Nothing here is hardware evidence. Measurements are PyBoy; SameBoy was used for a partial pixel and pacing cross-check only. Prototype ROM: `polishedcrystal-obj16-3.2.3.gbc`, sha1 `6c2f377e7f25`, built on `05607b74b` plus the working-tree change.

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
- `adventure_older_saves_migrate`: **fails on obj16 only, and is a harness limit.** Just after Continue the scene is already near the CPU limit on the default ROM (about 5% missed frames). On obj16 the engine's own catch-up path skips `DelayFrame`, the one hook the injected-call helper `Game.call` needs. The game still runs one loop per frame (about 1.2% missed), so players see no slowdown. Not fixed; the helper needs a second trap point to cover saturated frames.

## Costs and risks

- **Per-object cost:** `InitSprites` gains a fixed pre-pass and per-object bookkeeping (about three scanlines of main-loop time in a heavy scene). In scenes already at the limit this can tip the engine into its catch-up mode. A CPU-limit scene on real hardware is unverified.
- **Mode flips:** a lag frame could flip the size and OAM non-atomically. Not observed in emulation.
- **Feet-priority approximation** in tight grass frames.
- **Effects:** tiles `$60`-`$7f` would need relocating to even-aligned blank-partner slots to become 8x16-capable.
- **Fallback frames lose the benefit** (grass, effects, weather, anim structs). The saving is highest on routes with a Charizard-class follower and wild actors, lowest in grass and rain.
- **Build isolation:** the `.o` files are shared, so `make clean` is required between the default and `obj16` builds.

## Migration cost of a full conversion (estimate, proposal)

Large: all legacy-layout sprites repacked, effect tiles relocated, weather redesigned (it cannot be 8x16), every direct OAM scene audited (cinematics, field moves, minigames), plus the full regression and SameBoy runs on both variants. The gain is OAM-only, so it matters only where OAM is the binding limit. The hybrid already captures most of it with the default untouched.

## Not done

Full SameBoy pixel comparison; weather, cinematic and field-move scene checks; a party-switch case with a large wild actor in span; any hardware test.
