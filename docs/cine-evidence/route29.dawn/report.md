# Route 29: the catching tutorial ends in the dawn, the Ho-Oh shadow and Lyra leaving

`route29.dawn` — bundle for ROM `polishedcrystal-3.2.3.gbc`

## Provenance

| | |
|---|---|
| ROM SHA-1 | `2dbf84cbd59fe91d03fc0000948e5b21c68a7e2c` |
| symbols SHA-1 | `248a17502ee8483c67adca26f943bb93db65f0cc` |
| commit | `5291713b8` (working tree had uncommitted changes) |
| emulator | PyBoy (not cycle-exact; CGB), seed 1 |
| start state | `newgame_totodile` (cached) |
| frames | 4654 (scene window from frame 120) |
| inputs | 245 button presses (gameplay); 3 injections (listed below) |
| staging | a test staging recipe: this is **not** proof the scene is naturally reachable |
| attempts | 1 |
| unexpected battle | no |

Injections:

- frame 0: `{"op": "write", "name": "wRoute29SceneID", "value": 1, "k": 0}`
- frame 0: `{"op": "event", "name": "EVENT_LYRA_ROUTE_29", "on": false}`
- frame 0: `{"op": "teleport", "map": "ROUTE_29", "x": 55, "y": 9, "settle": 120}`

## Resources (scene window)

Sprites on screen at most 30 of 40; at most 8 on one scanline (limit 10); 0 of 4535 frames missed (0.0%).

## Beats

- frame 120, mark: Route 29, tutorial armed
- frame 120, mark: walking into the tutorial trigger
- frame 122, script: ChangeDirectionScript
- frame 160, mark: walked into the tutorial trigger
- frame 161, script: Route29Tutorial2
- frame 162, script: ShowEmoteScript
- frame 195, script: Route29Tutorial2
- frame 513, script: Route29TutorialScript
- frame 2296, script: Route29FinishTutorial
- frame 2488, script: GiveItemScript
- frame 2518, script: GiveItemScript.FinishGiveItem
- frame 2760, script: Route29FinishTutorial
- frame 2801, script: Route29DawnScene
- frame 2802, script: ShowEmoteScript
- frame 2835, script: Route29DawnScene
- frame 4099, script: ShowEmoteScript
- frame 4143, script: Route29DawnScene
- frame 4534, mark: dawn scene over

## Ledger observations this scene bears on

| Ledger | This run | Source |
|---|---|---|
| L76 | reproduced as a review candidate: the player is hidden, off screen or not drawn while the screen is lit (2 findings; see the frames) | script text found |
| L77 | reproduced as a review candidate: the screen flashes, or a sprite (such as the grass effect under Lyra) is drawn white (3 findings; see the frames) | script text found |
| L79 | artistic feedback (owner); not a defect, review the frames | script text found |

## Source evidence (what the script text requests)

**maps/Route29.asm:63** — the dawn scene: tints, pan, shadow, flash, Lyra departs

```
Route29DawnScene:
	; Lyra was about to leave. A rainbow, a shadow, a feather.
	scene_begin
	special Special_FadeOutMusic
	turnobject ROUTE29_LYRA, UP
	showemote EMOTE_SHOCK, ROUTE29_LYRA, 15
	showtext Route29DawnLyraText1
	; the light turns through its colors
	scene_tint TINT_RED
	pause 4
	scene_restore
	scene_tint TINT_GOLD
	pause 4
	scene_restore
	scene_tint TINT_GREEN
	pause 4
	scene_restore
	scene_tint TINT_BLUE
	pause 4
	scene_restore
	scene_tint TINT_PURPLE
	pause 4
	scene_restore
	; something huge crosses the sky: the camera follows the road west so the shape slides by
	scene_place ROUTE29_HOOH, -8, -2
	appear ROUTE29_HOOH
	scene_silhouette
	cry HO_OH
	scene_pan LEFT, 15
	scene_pan_back LEFT, 15
	disappear ROUTE29_HOOH
	scene_restore
	scene_flash 1
	pause 10
	scene_place ROUTE29_FEATHER, -2, 1
	appear ROUTE29_FEATHER
	showemote EMOTE_SPARKLE, ROUTE29_FEATHER, 20
	turnobject ROUTE29_LYRA, DOWN
	showtext Route29DawnLyraText2
	advflagset ADVF_DAWN_SEEN
	advflagset ADVF_NOTE_FIRST_LIGHT
	advflagset ADVF_NOTE_LYRA_SAW
	scene_end
	applymovement ROUTE29_LYRA, LyraMovementData3
	disappear ROUTE29_LYRA
	sjumpfwd Route29DawnDone
```

## Detector findings (review candidates; none is a verdict)

| id | level | kind | frames | script | detail |
|---|---|---|---|---|---|
| F14 | candidate | follower-behind | 529-592 | Route29TutorialScript | follower more than 2 tiles from the player for 64 frames |
| F12 | candidate | follower-absent | 593-743 | Route29TutorialScript | follower hidden/missing for 151 frames after the player had walked; the player stayed |
| F17 | candidate | sprite-over-textbox | 609-624 | Route29TutorialScript | 4 sprites drawn over the open text box for 16 frames: WILD_MON |
| F18 | candidate | sprite-over-textbox | 630-645 | Route29TutorialScript | 4 sprites drawn over the open text box for 16 frames: WILD_MON |
| F19 | candidate | sprite-over-textbox | 651-666 | Route29TutorialScript | 4 sprites drawn over the open text box for 16 frames: WILD_MON |
| F01 | candidate | player-not-visible | 2234-2277 | Route29TutorialScript | player not drawn for 44 frames |
| F13 | candidate | follower-absent | 2234-4654 | Route29TutorialScript | follower hidden/missing/not drawn for 2421 frames after the player had walked; the player stayed |
| F15 | candidate | sprite-drawn-white | 2278-2280 | Route29TutorialScript | sprites LYRA, WILD_MON drawn with an almost white palette for 3 frames (palette mean 31 of 31) |
| F02 | candidate | player-not-visible | 3102-4099 | Route29DawnScene | player hidden/not drawn for 998 frames; facing changed down to right; the camera moved during it (241 scroll positions), so clipping is possible |
| F16 | candidate | sprite-drawn-white | 4070-4072 | Route29DawnScene | sprite LYRA drawn with an almost white palette for 3 frames (palette mean 31 of 31) |
| F11 | candidate | screen-flash | 4071-4074 | Route29DawnScene | brightness 156 to a peak of 248 over 4 frames |
| F03 | context | actor-entrance | 144-144 |  | LYRA first appears in place at (50,12), 4 tiles from the player |
| F04 | context | actor-exit | 737-738 | Route29TutorialScript | LYRA was last seen at (50,12) and vanishes in place |
| F05 | context | actor-entrance | 3229-3229 | Route29DawnScene | BIG_HO_OH first appears in place at (42,9), 4 tiles from the player |
| F06 | context | actor-exit | 3292-3293 | Route29DawnScene | LYRA was last seen at (50,12) and vanishes in place |
| F07 | context | actor-exit | 3548-3549 | Route29DawnScene | BIG_HO_OH was last seen at (42,9) and vanishes in place |
| F08 | context | actor-exit | 3935-3936 | Route29DawnScene | BIG_HO_OH was last seen at (42,9) and vanishes in place |
| F09 | context | actor-entrance | 4100-4100 | ShowEmoteScript | SCENE_PROPS first appears in place at (48,12), 2 tiles from the player |
| F10 | context | actor-exit | 4513-4514 | Route29DawnScene | LYRA was last seen at (46,12) and vanishes in place |

## Annotations

- **N1** (owner, observation, open): The player disappears during the first Ho-Oh cinematic and returns facing the wrong direction (owner playtest, Dec 1 2026).
- **N2** (owner, observation, open): Grass flashes white under Lyra as she departs after Ho-Oh (owner playtest, Dec 1 2026).
- **N3** (owner, artistic, open): Ho-Oh's overhead flight lacks impact (owner artistic feedback, Dec 1 2026). Not a defect; compare timing and framing options.

Open `review.html` for frame stepping.
