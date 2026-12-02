# Review: Shamouti Shrine, THE POWER OF ONE (`shamouti.power_of_one`)

The storm at its height, the three guardians in the lightning, Melody's song, Lugia rising and the sky clearing: the repository's most complex legendary
cinematic (`ShamoutiRestoreBeacons`, `maps/ShamoutiShrineRuins.asm`). **Evidence level: emulator** (PyBoy 2.9, SameBoy CGB-E cross-check). Nothing here
says how it looks or sounds on a physical Game Boy Color.

## 1. Faithful baseline

| | |
|---|---|
| ROM | `polishedcrystal-3.2.3.gbc`, SHA-1 `68ae5a312198…`, workbench commit `c88e0ded5` |
| captures | `qa/cine/out/shamouti_power_of_one` (PyBoy, 3-frame shots, 40.1 s of audio), `…-sameboy-save` (SameBoy CGB-E) |
| entry | the scene is started by talking to the Shrine Keeper (`ShamoutiShrineKeeper.Check`, tier *interaction*): the generated launcher found him as the trigger and checked that the scene's commands ran |
| staging | **injected**: six story flags are placed directly (the three beacons tuned, Lawrence beaten, the Mystic Ticket held, the Keeper's first words heard); the Keeper is then talked to by button input (116 presses). A player reaches this by tuning the beacons and beating Lawrence; the workbench does not play that |
| staging checks | validated: the target script ran, every scene command ran (`scene_begin`, `scene_weather`, `scene_tint`, `scene_pan`, `scene_place`, `scene_shadow`, `scene_flash`, …), all four legendary objects were drawn, no battle, the script ended |
| replay | identical on every one of 2,396 frames |
| cross-backend | beats within 1 frame on both emulators up to the key-item text, then 36 frames later on SameBoy (text-skipping timing). Resources: both reach 40 of 40 sprites; the per-scanline maximum is **9 on PyBoy and 10 on SameBoy**, the hardware limit |

## 2. What the rendered sequence shows

[`overview.png`](overview.png), [`storm-and-guardians.png`](storm-and-guardians.png), [`lugia.png`](lugia.png). Frames are absolute; the scene starts at 210.

| time (s from start) | frames | what happens |
|---|---|---|
| 0 to 0.3 | 210 to 229 | the Keeper speaks; the light drops from 170 to 84 and an earthquake shakes the screen (frames 229 to 289). The thunderstorm weather is **already on** (weather state 3 from before the scene) |
| 1.3 to 12 | 290 to ~985 | the player object is hidden for 11.6 s while the camera rises three tiles into the storm. **Three flashes, each with one guardian's cry, at 389, 476 and 563**: a 5-frame flash (brightness 85 to 248) and a black silhouette that stays after it, at a regular 87-frame (1.45 s) rhythm |
| 7 to 10 | 625 to 852 | "Three shapes wheel through the storm…" with an earthquake; the three black shapes hang over the field; a 15-frame flash at 853 and all three vanish |
| 11.7 to 13 | ~893 to ~975 | **full daylight (brightness 172) with the thunderstorm's rain still falling**, about 1.4 s, before the blue tint of Melody's song fades in at 975 to 983 |
| 13 to 15 | 1020 to 1140 | Melody's song, in blue (brightness 152 to 157); the camera rises two tiles |
| 16 to 23 | 1188 to 1345 | Lugia appears as a **black silhouette** (an earthquake and its cry), 2.6 s, in a dark blue light (118) |
| 22 to 23 | 1345 to 1365 | a 15-frame flash; the weather clears at 1365; the light jumps to 182 (daylight) |
| 23 to 28 | 1380 to 1703 | Lugia in colour (white and purple, about 23 px wide: 14% of the picture) over the shrine, in daylight, with the text "Lugia! The guardian of the sea rises between the lights." and a second cry; it vanishes at 1703 |
| 29 to 36 | 1772 to 2284 | the camera returns; the waves settle; the Silver Wing is given; **the light is 192 to 196** |
| 36 | 2284 to 2292 | `scene_end`: the light steps **from 192 down to 170** and the map's music returns |

Measured **sound** (48 kHz): one silent stretch of 1.7 s (frames 285 to 387) between the earthquake and the summoning music, then music throughout. The three guardian flashes (389, 476, 563) each coincide with a rise in loudness within 8 frames (the cries); the large flash at 853 shows no change in loudness; at the Lugia flash (1346) the loudness rises about 10 frames after it. **Resources**: 40 of 40 sprites for 34 frames at most; during the storm the weather alone uses
about 20 sprites (25 to 35 in use for most of frames 210 to 1365), leaving room for only four or five scene sprites at once.

## 3. Technical findings (separated from the artistic ones)

* No defect confirmed in the scene itself: no sprite over the text box, no palette left changed, no frame missed, the player's facing before and after each pan is the same (facing 4 before and after, the L76 fix).
* The candidates reported (`player-not-visible` twice, five `screen-flash`, seven `sprite-drawn-white`) are all explained by the script text (`scene_pan`, `scene_flash`) and by the intended white flash of each cry.
* `follower-on-player` (frames 229 to 289): reviewed in the frames, the follower is on the player's tile and is **not visible** behind the player's sprite ([the frames](../shamouti-power-of-one/overview.png), first row). Benign.
* **Open, unexplained: the final light step 192 to 170 at `scene_end`** (the sky has cleared but the scene returns to the darker light the capture shows at its start). A one-line prototype was tried, `scene_reload_map` after the weather clears: the brightness series is **identical** to the baseline ([`compare-before-after-reload-prototype.md`](compare-before-after-reload-prototype.md)), so that hypothesis is rejected and the cause is not known. The prototype was reverted; nothing was committed. Whether 170 is the map's proper light in this weather, or the scene should end brighter, is for the owner to say by looking.

## 4. Artistic assessment (separated)

Measured: the scene is 36.6 s; the text box is open 16.3 s and something on screen changes for 12.9 s; the guardians and Lugia are each shown as black shapes first and coloured only once (Lugia) or never (the three guardians); the flash-and-cry beats are regular.

Judged from the frames (the owner's eye decides): the build-up is the strongest part: dark light, the rhythm of three flashes and cries, black shapes in the storm. The **tone breaks twice**: the 1.4 s of bright daylight with rain between the guardians and the song, and the end of the storm arriving as a flat jump to full daylight. The three guardians never get a coloured moment; Lugia, the climax, is about a seventh of the picture's width and appears in plain daylight.

## 5. Proposals (AI, **not decisions**)

| # | Proposal | Expected visual/emotional impact | Cost and hardware limits | How to check |
|---|---|---|---|---|
| S1 | Fade **straight from the storm into the song's blue** instead of passing through daylight (replace the `scene_restore` between the guardians and the song by `scene_tint TINT_BLUE`) | keeps the tension unbroken: the storm turns to the song's blue, then to the rise | palette only: no OAM, VRAM or ROM-bank cost (a script byte or two) | the atmosphere block: no brightness above about 120 between frames 893 and 1020; frames at 900 and 945 |
| S2 | A **held beat** (`pause 30`) at the Lugia reveal, after the flash and before the text opens, with the screen at the revealed brightness | the climax is seen cleanly for half a second before the text covers the lower part of the picture | no cost; the scene is 0.5 s longer | the frame strip at 1380 to 1410; the pacing block |
| S3 | **Soften the clearing**: let the light rise over about a second rather than at one flash (a second `scene_tint` step between the dark blue and daylight) | the storm "ends" instead of switching off; the sunlight on Lugia feels earned | palette only | the fades list and the brightness steps in the report (no step above 20 in one frame at 1365) |
| S4 | Show the guardians **once in colour**, at the final flash (853), instead of only black (`scene_unshadow` on each before they vanish) | the three have a face as they leave; the black shapes become a reveal | the objects already exist (`MON_ICON` objects); OAM headroom in the storm is only four or five sprites, so check the budget | OAM and per-line numbers in the comparison table |
| S5 | **Resolve the `scene_end` light step** (192 to 170): decide which light the map should end in | removes a visible brightness drop at the very end | unknown until the cause is found | the same brightness series; the prototype above shows what does *not* fix it |

S1 to S4 are cinematic-design changes the owner has to choose between; S5 needs a cause first. None is implemented. S1 and S3 are the cheapest (palette only).

## 6. Before/after workflow (demonstrated once here)

The prototype in section 3 followed the workflow: baseline bundle, one source edit, `make` (32 s), `launch … --out …_experiment_reload`, `compare`, read the brightness series, **revert and rebuild** (the committed ROM `68ae5a312198…` was restored and checked). For a real change: edit one proposal at a time, `compare` the pair, `replay` the new bundle, check the resources table (sprites, scanline, missed frames), then record the owner's decision with `qa.cine note --author owner --kind decision`.
