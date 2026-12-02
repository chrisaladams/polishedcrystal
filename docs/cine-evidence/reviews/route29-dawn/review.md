# Review: Route 29, the dawn (`route29.dawn`)

**Evidence level: emulator** (PyBoy 2.9 for the capture, SameBoy CGB-E for the cross-check). Nothing here says how the scene looks or sounds on a
physical Game Boy Color. Owner preference recorded for this scene (a direction to investigate, not blanket authorization): improve the camera
composition and pacing of the dawn.

## 1. Faithful baseline

| | |
|---|---|
| ROM | `polishedcrystal-3.2.3.gbc`, SHA-1 `68ae5a312198…`, workbench commit `c88e0ded5` |
| captures | `qa/cine/out/route29_dawn` (PyBoy, 3-frame shots, audio), `…-sameboy-save` (SameBoy CGB-E) |
| staging | **injected**: the tutorial scene id, Lyra's event flag (`EVENT_LYRA_ROUTE_29` cleared: Elm's Lab clears it, and a run without that has no Lyra) and the position; the catching tutorial and the dawn are then played by input (245 presses). The repository's older slice-0 test stages the dawn **without** Lyra, which is why the recipe checks for her |
| replay | identical on every one of 4,654 frames |
| cross-backend | the beats agree to within 4 frames over 4,654; resources match (30 of 40 sprites, 8 on a scanline, 0 frames missed on both) |
| scope of this review | from `Route29DawnScene` (frame 2801) to the end: 31.0 s |

Source: `maps/Route29.asm`, `Route29DawnScene` (a tint cycle, `scene_silhouette`, `scene_pan LEFT, 15`, `scene_pan_back LEFT, 15`, a flash, the feather).

## 2. What the rendered sequence shows

[`overview.png`](overview.png) (24 frames), [`rainbow.png`](rainbow.png), [`pan.png`](pan.png).

| time in scene | what is on screen |
|---|---|
| 0 to 2 s (2801 to 2927) | Lyra's shocked emote and her first line; the road in daylight |
| 2927 to ~3050 (2.1 s) | **the rainbow**: red, gold, green, blue, purple tints one after another, each with a fade in and out (brightness swings between 117 and 169 around the 183 of daylight). In the frames each colour reads clearly ([`rainbow.png`](rainbow.png)). This beat is well judged |
| ~3039 | `scene_silhouette`: **every object turns black at once**: the player, Lyra, the follower, the wild Pokémon |
| 3097 to 4198 (**18.4 s**) | the player object is hidden (3102 to 4099: 16.7 s) while the camera goes 15 tiles west and comes 15 tiles back. Ho-Oh, a black bird shape at a **constant height of 32 px** (the top fifth of the picture), crosses left to right on the way out (3229 to 3548, 5.3 s) and again on the way back (3617 to 3935, 5.3 s); 71% of its visible frames are in the middle of the picture. Lyra is off screen for 9.7 s of it (3292 to 3873). The map under the camera is grass, trees and a ledge: no sky |
| 4070 | a one-frame-class flash (brightness 156 to 248 over 4 frames), the sprites drawn white for 3 frames |
| 4100 to 4654 | the feather appears (a sparkle emote), Lyra's second and third lines, she leaves |

Measured **atmosphere**: during the pan the median brightness is 148.7 against 183 in the plain daylight before it (about 81%); the 06:00 variant (`route29.dawn.morning`) measured the same median, so the clock hour makes no visible difference to this scene.

Measured **sound** (PyBoy capture, 48 kHz): after Lyra's first line the music is faded out; the Ho-Oh cry is the only sound in the next stretch. **The capture is silent for 18.4 s (frames 3097 to 4198), which is the whole pan.** Music returns at 4230. **SameBoy's independent audio capture shows the same silent stretch** (frames 3098 to 4197, 18.4 s; `route29_dawn-sameboy-audio`). The source agrees: `Route29DawnScene` calls `special Special_FadeOutMusic` at the top and has no `playmusic` before `scene_end`, whose end restarts the map's music.

## 3. Confirmed technical findings (source and frames agree)

* **Follower and player are put away during the scene by design** (`scene_pan` hides the player and removes the follower; `scene_pan_back` restores them, facing as before since the L76 fix). The `follower-absent` candidates at the end of the capture are the follower resting hidden under the player until the first step after the scene, which is how `SpawnFollower` works (ledger L73): not a new defect.
* **A wild Pokémon is drawn over the text box** during the tutorial (frames 609 to 666, F16 to F18: four sprites of `WILD_MON` over the open box). The L85 observation, reproduced on the current ROM; the mechanism is still unconfirmed (ledger L85).
* The `player-not-visible`, `screen-flash` and `sprite-drawn-white` candidates are explained by the script text (`scene_pan`, `scene_pulse`/`scene_tint`, `scene_silhouette`/`scene_flash`): by design, kept in the report for the record.

No new defect in the dawn itself.

## 4. Artistic assessment (separated)

Measured:

* the middle 18 s of a 31 s scene is a camera move with **nothing to read**: no text, no sound, a bird shape as the only subject, the player and Lyra off screen;
* the subject (Ho-Oh) is the same flat black shape at the same height in both passes;
* brightness in the pan is a little darker than day, not dawn-coloured; the only coloured moment is the 2.1 s rainbow.

Judged from the frames (the owner's eye decides): the rainbow is the scene's strongest image; the pan is a long, quiet camera move whose drama depends on the sound, which is currently absent; the second pass of Ho-Oh repeats the first.

## 5. Proposals (AI, **not decisions**)

| # | Proposal | Expected visual/emotional impact | Cost and hardware limits | How to check |
|---|---|---|---|---|
| D1 | **Shorten the out-and-back pan** (for example LEFT 10 and back, about 11 s with the player hidden, instead of 16.7 s) and re-time Ho-Oh so a single crossing sits in the middle of the picture at the far end | the quiet stretch keeps its hush but stops before it drags; Ho-Oh is seen once, at the right moment | no new sprites; a few bytes (the pan steps and the Ho-Oh placement); OAM 30 of 40 at most, 8 per line, unchanged | the report's pacing (player hidden seconds, Ho-Oh visible seconds, share inside the middle area) before and after; `compare` of the two bundles |
| D2 | **Ease the daylight into a warm dawn while Ho-Oh passes** (`scene_tint TINT_GOLD` as a slow wash, reusing the tints already used in the rainbow) | the picture reads as sunrise, which the story says it is; the black bird stands against a warm field | palette only: no OAM, VRAM or sprite cost; a few script bytes | the atmosphere block: brightness and palette changes during the pan; frames at 3300 and 3800 compared |
| D3 | **Let sound carry the pan**: a soft music cue or held note under the pan (an existing track) rather than silence, and Ho-Oh's cry once as it crosses the middle | the long move gains a shape and Ho-Oh gains presence | ROM: only an existing track id; audio is a music-engine change, so check channel use on a real console | the audio block: silent spans; visual events against changes in loudness |
| D4 | **Keep Lyra on screen at the start of the pan** (let the camera start from the two of them) and cut the second Ho-Oh pass | the emotional centre (Lyra's awe) stays visible for longer | movement bytes only | actors per beat in `compare` |

D1 to D4 are camera, pacing and sound design decisions: **cinematic design changes** that the owner has to choose between. Nothing is implemented. D2 is the
cheapest and the least intrusive (palette only); D1 and D3 interact (a shorter pan needs a shorter cue).

## 6. Before/after workflow

1. The *before* is the `route29_dawn` bundle above. 2. Change `maps/Route29.asm` (one proposal at a time), `make`. 3. `launch route29.dawn --audio --shot-every 3 --out ...`, then `compare BEFORE AFTER out.md` and `replay` the new bundle. 4. Check the hardware numbers (sprites, scanline, frame misses) in the comparison table and record the owner's decision with `qa.cine note`.
