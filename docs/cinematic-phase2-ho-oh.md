# Cinematic Phase 2, Batch 1: Ho-Oh's dawn (Route 29)

**For the owner's artistic review.** Evidence is emulator-only (PyBoy 2.9, SameBoy CGB). Nothing here says how the scene looks or sounds on a physical Game Boy
Color, and I cannot hear it: the sound design below is judged from the music id and loudness traces and from the sounds' names, not by ear. Please listen.

| | |
|---|---|
| ROM | `polishedcrystal-3.2.3.gbc` (default build) |
| commit | `8d9432256` (the ROM is built from this tree; the later commits are documents and evidence only) |
| SHA-256 | `936fec17c45e3b4876f9d26d4b107c7a973b0266813d3b0048faf12eb6c18cb0` (SHA-1 `b72eead81f021b48a6e92216e1654dc55618419b`) |
| Faithful | builds from a clean worktree of the same tree |
| free ROM | 1,986,285 bytes (the work cost about 19 KB) |
| review package | `qa/cine/out/ho_oh_final` (every frame, audio, trace), `…_sameboy` (SameBoy); export with `python3 -m qa.cine export-av qa/cine/out/ho_oh_final OUT --full`. Committed: [`ho-oh-dawn-before.mp4`](cine-evidence/reviews/ho-oh-dawn/ho-oh-dawn-before.mp4), [`ho-oh-dawn-after.mp4`](cine-evidence/reviews/ho-oh-dawn/ho-oh-dawn-after.mp4), [`keyframes.png`](cine-evidence/reviews/ho-oh-dawn/keyframes.png), the two contact sheets beside them |

## 1. What was wrong (the baseline, reviewed in the workbench)

Phase 1's dawn was a tint cycle, then an 8-step camera pan with the player hidden and a **32 px black silhouette** (the Big Ho-Oh map object, 16 sprites) sliding over a
scrolling field, then a flash and the feather. Ho-Oh was a fifth of the screen wide, the same flat shape at the same height, with nothing to read around it: a small
sprite crossing a landscape, as the owner said. The rainbow was five quick tints; the feather appeared in place with a sparkle.

## 2. The sequence now (about 33 s from Lyra's first line)

| beat | what happens | how |
|---|---|---|
| A, something unusual (0 to 5 s) | the route's music falls away; Lyra turns, `!`, "…did it get brighter?"; the light turns gold; both look up | `Special_FadeOutMusic`, `showemote`, `scene_tint TINT_GOLD`, `turnobject` |
| B, the rainbow, on the road (4 to 6 s) | red, gold, green, blue, purple wash over the whole road one after another, bells under them; the player gasps | `scene_tint` and `scene_restore`, `SFX_HEAL_BELL` |
| cut to the sky (6 to 13 s) | the screen is taken over by a dawn sky of colored bands with stars and clouds; a speck climbs out of the horizon glow and grows; the camera tilts up after it; wind streaks sweep by; then the **sky itself runs through the spectrum** as a rainbow, the speck a black silhouette against it; the music enters with the rainbow | `scene_sky` steps BEGIN, APPROACH, RAINBOW; `SFX_WHIRLWIND`, `SFX_SHINE`, `MUSIC_TIN_TOWER` |
| C, the reveal (13 to 17 s) | white flash, and a **112 x 112 px Ho-Oh** (two thirds of the screen's height) fills the sky as a black shape; the cry; the sky trembles; the silhouette takes its colors (red and gold plumage, green and blue tail feathers) | `scene_sky SKY_FLASH`, `cry HO_OH`, `SKY_BLOOM` (a track of palettes plus a scroll tremor) |
| D, wonder and departure (17 to 23 s) | it hovers, wings beating, the camera rising and falling, glints twinkling round it; it leaves as a silhouette, climbing and shrinking to a speck over the top of the sky (a swoosh) | `SKY_HOVER`, `SFX_FLY`, `SKY_DEPART` |
| back on the road (23 to 33 s) | a flash of daylight; the first orange of sunrise; Lyra's `!`; **the feather drifts down out of the sky** and settles with a sparkle; Lyra's lines; she leaves; the route's music returns | `scene_tint`, `showemote`, `applymovement` (slow steps, facing fixed), `SFX_SHINE` |

Story outcome, flags (`ADVF_DAWN_SEEN`, `ADVF_NOTE_FIRST_LIGHT`, `ADVF_NOTE_LYRA_SAW`), Lyra's text and departure, and the feather's landing tile are unchanged. The old Ho-Oh map
object (`ROUTE29_HOOH`) is left in the map, hidden as before, unused.

## 3. The technique: one shot of the sky (`scene_sky`, `engine/events/sky_shot.asm`)

A cut to a **full-screen shot**, taken over the way a menu takes over the screen and given back the way `scene_title` gives it back (`ExitAllMenus`: the map, its palettes,
the sprites, the weather come back as they were). The overworld cannot show something taller than the player's surroundings; a cut can, and it is how film does it.

* **The big subject is BG tiles, not sprites.** Ho-Oh's own four-shade front animation frames (`gfx/pokemon/ho_oh/front.png`) are doubled with the Scale2x pixel-art rule (colors stay
  inside the four shades), so 112 x 112 px costs **0 OAM entries**. Two wing poses of 245 unique tiles in all, flips deduplicated.
* **Wing beats are a BG-map switch.** The second pose sits in BG map 1; flipping `LCDC` bit 3 swaps the whole picture at once. (Rewriting the tilemap through the engine's
  half-by-half transfer tore the picture for several frames; the switch is instant.)
* **Camera motion is hardware scroll.** The BG map's unused rows are filled with the sky's own rows, so `hSCY` can tilt the camera (rising on the approach, a slow bob on the hover, a
  decaying tremor on the cry) without ever showing the map's old tiles.
* **Light is palettes.** The sky is four color bands (BG palettes 0 to 3, the horizon band tall); tracks of precomputed palettes are played one set per few frames, so a rainbow
  sweep, a sunrise or a silhouette-to-color reveal is a few hundred bytes of ROM and no OAM, VRAM or CPU to speak of. Plumage color is assigned **by anatomy**, not by the band a tile
  happens to sit over (palettes 4 and 5 are the tail feathers over the horizon band's sky), so a dipping beak or wing tip never takes a sky band's color.
* **Scale grammar.** A far speck (16 x 16, 4 sprites), a mid flyer (32 x 32, 16 sprites) and the tile-built hero: the same art at three sizes, so the creature visibly arrives from far and
  leaves the same way.
* **Parallax.** Six wind-streak sprites and eight glints move independently of the BG.
* Everything is generated from the game's own art by `utils/cinematic/make_ho_oh_dawn.py` (tiles, the screen maps, palettes and tracks, flight paths); the engine side is about 600 lines
  and uses only existing routines (`FadeToBlack`, `FadePalettes`, `ApplyAttrAndTilemapInVBlank`, `ExitAllMenus`).

### Reusable for later cinematics
* `scene_sky SKY_*` is a sequence of steps the script interleaves with `cry`, `playmusic`, `playsound`: the plate, flyer sizes, paths and palette tracks are data. A new legend (Lugia's rise,
  Suicune over the water) is a generator run with other art and another script, not new engine code.
* Sprite tiles for a takeover go in **VRAM bank 1's sprite half**: the overworld keeps nothing there, so the map's own sprites (wild Pokémon included) are left alone. (Writing them into bank 0's sprite
  half corrupted a wild Pokémon's tiles permanently; found and fixed during this work.)
* Flip a picture with the BG-map switch, tilt it with `hSCY`, color it with a palette track, and keep OAM for the things that must move independently.

## 4. Hardware and validation (all emulator)

| | Phase 1 baseline | now (PyBoy) | now (SameBoy) |
|---|---|---|---|
| most sprites in the scene | 26 of 40 | 24 | 28 |
| most per scanline | 8 | 8 | 8 |
| frames missed | 0 | 3 of 2,089 (the return from the sky, an engine reload) | 0 |

The sky shot alone uses at most 22 sprites and 5 per scanline. VRAM: every tile slot the shot uses is restored by the engine's own reload on exit; the sprite half of bank 0 is never touched.

* **Starts through its real gameplay path** (New Game, the catching tutorial, then the dawn): yes, `route29.dawn`; Lyra present (`EVENT_LYRA_ROUTE_29` handled as in Phase 1).
* **Deterministic replay:** identical on every one of 4,906 frames.
* **After the scene:** player facing and tile identical to before, BG palettes identical to before (hash), music back to the route's, scroll registers back, the follower hidden under the player as before, the feather
  obtainable (`slice0_dawn_scene_feather_and_notes`), Lyra gone as before. Wild Pokémon move exactly as they did on the Phase 1 build in the same fixture (`route29.dawn.resume`, 25 s afterwards).
* **Focused regression:** `test_slice0` (8/8, dawn, feather, Field Notes), `test_static` (all), `test_scene_move`, `test_awakening` (3/3), `qa.cine selftest` (32/32), the Faithful variant builds. The `av`-tagged group is
  11 pass and 1 error (`test_save.corrupted_primary_save_recovers_from_backup`, ledger L92, also on the previous ROM); `utils/anime_events/run_checks.py` 26/27 (the same pre-existing `test_wild_mons`, L92). No whole-game run was made: no shared engine routine was changed.
* **Flash & Shake off:** the reveal and departure flashes and the cry's tremor are left out (`CALM_SCREEN_F`); captured as `engine.sky_shot.calm`.
* **Save compatibility:** the only RAM added is a 15-byte union member of the existing scratch region, used while the shot runs; no saved field moved. Multiplayer is not involved.

## 5. Known limits and open points (please weigh in)

1. **A short white blank at both ends of the shot** (about 4 frames at `SKY_BEGIN`, the engine's own on `SKY_END`): VRAM is rewritten with the LCD off, and an off LCD shows white. It is the same mechanism every
   full-screen menu return in the engine already has, but it is a flash, and it is present with Flash & Shake off. Removing it means streaming the tiles in during the black fade (about 0.4 s longer); I did not
   do that without asking.
2. **Two wing poses** only (the flap is a swap). A third pose would need a third BG map, which the window map would have to give up.
3. **The sky is banded** (four flat color bands, the look of a GBC dawn); the rainbow is the bands themselves cycling. A true curved arc would need more palettes than the hardware has for this layout.
4. **Sound is unheard by me.** The hush, the bells, the wind, the music's entry on the rainbow, the cry on the flash and the swoosh are choices; the music track (`MUSIC_TIN_TOWER`) is a proposal. Silence from 0.5 to 4 s and 5 to 10 s (with only the two effects) is deliberate: please say whether it is too long.
5. The mid flyer's silhouette is a recognisable shape but small; the hero is where the creature is legible.
6. Owner note recorded: Ho-Oh's beak and wing tips took the green of the lower sky bands; fixed by assigning plumage color by anatomy (section 3), re-captured and re-checked in both wing poses.

## 6. Cinematic quality standard (from this implementation)

* **Choreography:** reaction before cause (Lyra's `!` and the light turning before anything appears); both characters look where the audience will; the aftermath is shown in the characters (shock, a held beat) before the text; nothing a character does is left for text to explain.
* **Atmosphere:** light changes in steps the eye can follow (tints fade over 8 frames, palette tracks over 16 to 28 sets); color means something (gold sunrise, spectrum for the rainbow, warm plumage with a green-blue tail for Ho-Oh); a silhouette precedes every reveal.
* **Scale:** a subject that matters is shown larger than the overworld allows (a cut to a shot), arrives from far and leaves to far, and is flanked by parallax (wind, glints, camera tilt) so it reads as moving through air rather than being a picture.
* **Pacing:** each beat is 2 to 7 s and has something changing every second; one deliberate hush, then the music enters on the rainbow and peaks on the cry; the longest static hold is the 1.5 s of text-free hover after the reveal.
* **Sound:** every beat has a sound or a chosen silence; the cry lands on the flash, not before or after; the map's music returns at the end.
* **Hardware efficiency:** big things are tiles, motion is scroll, color is palette, OAM is for what moves on its own (at most 22 of 40 sprites, 5 per scanline in the shot); VRAM taken is VRAM given back; Flash & Shake off removes flashes and shakes.
* **Verification:** a scene counts as done when a frame-level capture exists for PyBoy and SameBoy, the replay is identical, the story flags and the end state are checked, and the owner has seen it.
