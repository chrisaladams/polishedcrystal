# Cinematic Phase 2, Batch 2: THE POWER OF ONE (Shamouti shrine climax)

Status: complete for the owner's artistic review, not signed off. **Evidence level: emulator** (PyBoy; SameBoy CGB-E cross-check). Nothing here says how it looks or sounds on a physical
Game Boy Color. Review media: `docs/cine-evidence/reviews/shamouti-power-of-one-phase2/` (video with audio, before and after, contact sheets, keyframes). The Phase 1 baseline review is
`docs/cine-evidence/reviews/shamouti-power-of-one/review.md`; the in-world principle and the Ho-Oh techniques this builds on are in `docs/cinematic-phase2-ho-oh.md` sections 7 to 10.

## 1. Baseline (the Phase 1 ROM, re-captured as `sham_base2`)

2490 frames (41.5 s). The player is hidden for 11.6 s while the camera rises into the storm; the three guardians are black silhouettes flashed in and out; Melody's song is a blue tint; Lugia is a
small figure (about 24 px wide, 14% of the picture) shown black and then white. The weather alone used about 20 of 40 sprites during the storm; 40 of 40 OAM entries were reached on 42 frames; the
per-scanline maximum was 10 (the hardware limit). Nothing moved through the world: everything was tint, silhouette and a static object.

## 2. The sequence now (about 77 s, the player on screen throughout, no camera pan)

| Beat | What happens |
|---|---|
| A. the gathering storm | a gust; the Keeper looks up; rain begins; the light darkens; thunder and a shock from Melody; the creatures of the plaza slip out of sight one at a time; the thunderstorm comes in; far cries (Articuno, then Moltres) with tremors and a flash |
| B. the three guardians, each crossing the real plaza in turn (the rain stops while one is overhead and the storm returns between passes) | **Articuno**: a high, graceful sine glide from the right in cold light, snow drifting from it. **Moltres**: a low, slow sweep in orange light, embers falling. **Zapdos**: fast zigzag with sharp turns in gold light, sparks around it, thunder at every corner. Each has its own colors, shadow, element sound and movement profile |
| C. Melody's song | she turns to face the sea; the music comes in; the storm eases to rain and the light lifts to a calm blue; the text; the world answers the song rather than switching off |
| D. Lugia | the plaza floods in three stages (the tileset's own animated water; blocks changed in RAM, put back at the end); Lugia, the game's own big Lugia map object, comes up out of the pond a step at a time, wings beating by themselves; ripples spread out from it, droplets are thrown up, it casts a shadow on the water; earthquakes at each step |
| E. balance | the three birds answer from far off, each fainter, with fading tremors; the light rises; the text; Lugia climbs away |
| F. aftermath | the pond goes back, the creatures return one at a time, the Keeper's lines, the Silver Wing (rewards and flags unchanged), the map's own weather and music |

## 3. How it is built (and what was reused)

* **`engine/events/flyby.asm`** (new, small): the Ho-Oh flight loop generalized to a pass read from ROM (header, palettes, tiles, then one 19-byte record per frame: actor, shadow, clip, events, four
  particles). Reuses `FlightPlace`, the borrowed sprite palettes, the VRAM bank-1 sprite tiles, the staggered creature hide and return. `scene_flyby N`.
* **The birds** are their followers' own side-facing wing frames (4 and 5), doubled with Scale2x, as Ho-Oh is (`utils/cinematic/make_flybys.py`); shadows from `ho_oh_flight_art.shadow`; the particles are small new tiles.
* **Lugia is the existing `SPRITE_BIG_LUGIA` object** (12 sprites, two poses that alternate by themselves). Its history, for the record: the follower's front frames stretched wide read as "a cloud with a face" (rejected by the owner);
  the follower's side frames doubled were small and sideways; a drawn front view (`utils/cinematic/lugia_flight_art.py`, kept, unused) was an alternative; the owner asked to evaluate the existing big object first,
  and it is what is used. One data line was missing: `dual_obj_pal SHAMOUTI_SHRINE_RUINS, ENV_WHITE, BLUE` (its second palette).
* **`ShamoutiPool`** (a temporary pond, in `flyby.asm`): six plaza blocks north of the player become the tileset's water block (53) in stages and are restored from `wPoolSaved`; collision follows the blocks.
* **Staging**: the weather is the existing system (rain, thunderstorm, none) switched in stages; tints are the existing `scene_tint`; objects hop with `disappear`, `scene_place`, `appear` (an object takes its place when it appears).
* **Shared fix found on the way** (documented in the Ho-Oh report): `CinematicFadeBack`'s no-apply flag ordering, so emotes after a tint draw correctly.

## 4. Resource measurements (PyBoy CGB-E unless stated; the whole scene)

| | Phase 1 baseline | now (PyBoy) | now (SameBoy CGB-E) | now, Flash & Shake off |
|---|---|---|---|---|
| frames | 2490 | 4970 | 4988 | 4916 |
| peak OAM entries (of 40) | 40 | 39 | 40 | 40 |
| peak sprites on one scanline (limit 10) | 10 | 10 | 10 | 10 |
| frames over 10 on a scanline | 0 | **0** | **0** | **0** |
| lag frames | 0 | 0 | 0 | 0 |

The budget came from not adding sprites: each pass owns 8 to 24 OAM slots only while it plays, the rain is stopped during a pass and cleared first (`pause 24` before each), the tiles are loaded into VRAM bank 1's sprite half
for the pass and left, and Lugia's 12-sprite object plus an effects-only pass (no actor) replaces a 16 to 30 sprite overlay. The first Lugia overlay design reached 11 to 12 sprites on a line and was changed
(its shadow hidden while it rises, Moltres's dip reduced) until none passed 10. CPU/VRAM: tile loads are one `Get2bpp` per pass (46 or fewer tiles); no lag frame in the scene.

## 5. Validation

* **Deterministic replay:** `qa.cine replay` IDENTICAL on all 4970 frames.
* **World state after the scene** (`shamouti.power_of_one.validate`, all PASS): the beacons flag set; no script running and the cinematic over; every object visible before the scene visible after it (a wild Pokemon may also have spawned);
  every block of the map is the original (the pond is gone); the weather is the map's own again.
* **Story and rewards:** the same flags and the Silver Wing as before (the script's non-presentation lines are unchanged: the Keeper's check, the flag, the key item, the texts).
* **Flash & Shake off** (`shamouti.power_of_one.calm`): the capture reports no `screen-flash` finding (9 findings against 18), and the scene runs without the flashes; the tremors follow the existing `earthquake` option handling.
* **Not run:** hardware; alternate campaign branches beyond the single scripted path the workbench can reach; the Lugia and birds on other emulator models than CGB-E.

## 6. Regression, reconciled against the baseline

* `qa.cine selftest` 32/32 earlier in this checkpoint; focused: dawn, scene, feather, follower pass (Ho-Oh batch); the Shamouti recipes above.
* **General suite** (`qa/run.py general`, PyBoy): 139 pass, 3 fail, 1 error, 1 skip, against the recorded baseline of 141 / 1 / 1 / 1. The failures: `test_save.corrupted_primary_save_recovers_from_backup` (error) and
  `test_wild_density.wild_density_habitats` are the established ledger entry **L92**, not new. `test_adventure_state.adventure_accessors_and_bounds` and `test_wild_density.wild_density_land` are **not regressions**: run alone on this ROM
  all ten adventure tests pass and all three wild-density tests pass; run alone on the pre-Shamouti ROM (`7f987e260`) `wild_density_land` itself fails and `habitats` passes (random-seed dependent), and the adventure
  test passes. They are flaky in the full run (the adventure one reported a stuck `RaiseAdventureCounter` call), recorded as such.
* **Faithful:** a clean build (`make faithful` from deleted objects) succeeds: `polishedcrystal-faithful-3.2.3.gbc`, SHA-256 `786d3e423708a5d767e964f85fb472babdffab3ba74a65b1e06265db5167cc11`, 46.50% free. (Note: `make faithful` on top of existing
  default objects only relinks the default objects under the Faithful name; delete the objects first.) The general suite was not re-run against the Faithful ROM.

## 7. Reusable capabilities (and limits)

| Capability | Where | Limits | Next uses |
|---|---|---|---|
| a data-driven pass: actor, shadow, particles and events per frame, own palettes, own tiles | `flyby.asm`, `make_flybys.py` | 8 to 24 sprites per pass, rain must be off while one plays, 16x16 art doubled | Whirl Islands Lugia flying, Dark Lugia, Entei, Raikou, Suicune passes |
| effects-only passes beside a real map object | `scene_flyby` with `cols=0` | the object cannot be moved by the pass; it hops by tile | any big object (Ho-Oh object, Lugia, Snorlax) with water, dust or fire around it |
| a temporary flood (RAM block changes with saved originals, redrawn) | `ShamoutiPool` | six blocks, restored before the scene ends; collision follows | Suicune purification, rising tide, Entei's scorched ground (same mechanism with another block) |
| movement profiles by waypoint list (glide, sweep, zigzag) | `make_flybys.py` | deterministic, no random numbers | all roaming legendaries |
| staggered creature hide/return with a guaranteed return-all | `scene_mobs_leave/return/return_all` | wild and follower objects only | every large scene |

## 8. Open points for the owner

1. **Lugia's scale and rise.** It is the game's own 32x24 big object, so it rises in 16 px hops (not smoothly) and cannot be clipped at the water line. It reads as a Lugia flapping over a new pond; whether that is "enormous" enough is your call.
   Larger or smoother would need new art or a BG-tile figure (the sky-shot technique), both architectural choices.
2. **The birds are sequential, not together.** Doubled follower art costs 16 sprites each; the alternative (follower frames as-is, 4 sprites each) would allow all three at once but at the player's size.
3. **The rain stops while a bird crosses** (its sprites are the rain's); the storm returns between passes.
4. The pond is a rectangle of plain water blocks.
5. Hardware not tested.

## 9. Build record

Default ROM `polishedcrystal-3.2.3.gbc`, SHA-256 `7680bfad07ba7d5e0677c7e917bef2cba1fd1cae7ebebfa16c8185412404cc0c` (46.50% free), built from the commit that precedes the documentation commit that records it
(see `git log` for `Shamouti`). Faithful: section 6.
