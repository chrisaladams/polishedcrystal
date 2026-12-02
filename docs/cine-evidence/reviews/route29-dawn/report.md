# Route 29: the catching tutorial ends in the dawn, the Ho-Oh shadow and Lyra leaving

`route29.dawn` — bundle for ROM `polishedcrystal-3.2.3.gbc`

## Provenance

| | |
|---|---|
| ROM SHA-1 | `68ae5a3121986507a0a38089b93932f4fcdbdb2a` |
| symbols SHA-1 | `0323eba66b45bd45a84222764b99e7640d59bbc5` |
| commit | `c88e0ded5` (working tree had uncommitted changes) |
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
| F12 | candidate | follower-absent | 513-743 | Route29TutorialScript | follower hidden/missing for 231 frames after the player had walked; the player moved |
| F16 | candidate | sprite-over-textbox | 609-624 | Route29TutorialScript | 4 sprites drawn over the open text box for 16 frames: WILD_MON |
| F17 | candidate | sprite-over-textbox | 630-645 | Route29TutorialScript | 4 sprites drawn over the open text box for 16 frames: WILD_MON |
| F18 | candidate | sprite-over-textbox | 651-666 | Route29TutorialScript | 4 sprites drawn over the open text box for 16 frames: WILD_MON |
| F01 | candidate | player-not-visible | 2234-2277 | Route29TutorialScript | player not drawn for 44 frames |
| F13 | candidate | follower-absent | 2234-4654 | Route29TutorialScript | follower hidden/missing/not drawn for 2421 frames after the player had walked; the player stayed |
| F14 | candidate | sprite-drawn-white | 2278-2280 | Route29TutorialScript | sprites LYRA, WILD_MON drawn with an almost white palette for 3 frames (palette mean 31 of 31) |
| F02 | candidate | player-not-visible | 3102-4099 | Route29DawnScene | player hidden/not drawn for 998 frames; the camera moved during it (241 scroll positions), so clipping is possible |
| F15 | candidate | sprite-drawn-white | 4070-4072 | Route29DawnScene | sprite LYRA drawn with an almost white palette for 3 frames (palette mean 31 of 31) |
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

## Artistic evidence (measured; not a rating)

Scene window: frames 2801-4654, 31.0 s. These are measurements with frame references; what only a person can judge is listed under each heading.

### Pacing

* the text box is open for 0.0 s and something on screen is changing for 19.6 s of the 31.0 s
* player presses during the scene: 245
* nothing on screen changes for 1.6 s, frames 4561-4654 (no text) (`None`)
* judge by eye: whether a still span is a held beat or dead air; whether the pace suits the music

### Atmosphere

* brightness 109 to 248 (start 154, end 155); 67 palette changes; music ids: 8@2801, 0@2823, 8@2884, 65@3034, 8@4198, 0@4437, 10@4531
* fade down over 0.1 s, frames 2928-2936 (brightness 154 to 117)
* fade down over 0.1 s, frames 2991-2999 (brightness 154 to 109)
* abrupt brightness steps (more than 20 in one frame) at frames: 2839, 2922, 4071, 4147, 4434
* audio: loudness 0 to 59; silent for 1 s or more: 2824-2884, 2896-3034, 3099-4198, 4427-4531
  * visual event at frame 2839, nearest change in loudness at 2823 (16 frames apart)
  * visual event at frame 2922, nearest change in loudness at 2885 (37 frames apart)
  * visual event at frame 2927, nearest change in loudness at 2885 (42 frames apart)
  * visual event at frame 2929, nearest change in loudness at 2885 (44 frames apart)
  * visual event at frame 2930, nearest change in loudness at 2885 (45 frames apart)
  * visual event at frame 2931, nearest change in loudness at 2885 (46 frames apart)
* judge by eye and ear: whether the colours and music suit the moment; whether a flash or fade lands on the sound as intended

### Composition at each beat

| frame | beat | visible | where (screen px) | outside the middle area |
|---|---|---|---|---|
| 2801 | Route29DawnScene | 5 | KRIS 64,64; LYRA 64,80; WILD_MON 96,80; WILD_MON 48,32 | none |
| 2802 | ShowEmoteScript | 6 | KRIS 64,64; LYRA 64,80; WILD_MON 96,80; WILD_MON 48,32 | none |
| 2835 | Route29DawnScene | 4 | KRIS 64,64; LYRA 64,80; WILD_MON 96,80; WILD_MON 48,32 | none |
| 4099 | ShowEmoteScript | 1 | LYRA 64,80 | none |
| 4143 | Route29DawnScene | 3 | KRIS 64,64; LYRA 64,80; SCENE_PROPS 32,80 | none |
| 4534 | dawn scene over | 2 | KRIS 64,64; SCENE_PROPS 32,80 | none |

* judge by eye: whether the framing directs the eye to the right subject; balance, negative space, depth between figures

### Choreography

| actor | tiles walked | relocations | turns | first move | last move | seconds from first to last move |
|---|---|---|---|---|---|---|
| LYRA | 5 | 0 | 13 | 4450 | 4514 | 1.07 |
| LINK_TRAINER | 5 | 1 | 20 | 4099 | 4514 | 6.95 |
| KRIS | 0 | 0 | 2 | None | None | 0 |
| WILD_MON | 0 | 0 | 0 | None | None | 0 |
| WILD_MON | 0 | 0 | 0 | None | None | 0 |
| WILD_MON | 0 | 0 | 2 | None | None | 0 |
| BIG_HO_OH | 0 | 0 | 4 | None | None | 0 |
| BALL_CUT_TREE | 0 | 0 | 1 | None | None | 0 |
| FOLLOWER_MON | 0 | 0 | 0 | None | None | 0 |
| SCENE_PROPS | 0 | 0 | 0 | None | None | 0 |

* most actors moving in one frame: 2; never move: WILD_MON, WILD_MON, FOLLOWER_MON, SCENE_PROPS
* judge by eye: whether the movement reads as intention (a gesture, a reaction) or as logistics; timing between a line of text and a movement


Open `review.html` for frame stepping.
