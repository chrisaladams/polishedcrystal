# Route 29: picking up the Rainbow Feather with the follower beside you

`route29.feather` — bundle for ROM `polishedcrystal-3.2.3.gbc`

## Provenance

| | |
|---|---|
| ROM SHA-1 | `2dbf84cbd59fe91d03fc0000948e5b21c68a7e2c` |
| symbols SHA-1 | `248a17502ee8483c67adca26f943bb93db65f0cc` |
| commit | `5291713b8` (working tree had uncommitted changes) |
| emulator | PyBoy (not cycle-exact; CGB), seed 1 |
| start state | `newgame_totodile` (cached) |
| frames | 757 (scene window from frame 151) |
| inputs | 26 button presses (gameplay); 5 injections (listed below) |
| staging | a test staging recipe: this is **not** proof the scene is naturally reachable |
| attempts | 1 |
| unexpected battle | no |

Injections:

- frame 0: `{"op": "call", "label": "AdventureFlagAction", "regs": {"bc": 256, "de": 0}}`
- frame 1: `{"op": "write", "name": "wRTCHours", "value": 6, "k": 0}`
- frame 1: `{"op": "teleport", "map": "ROUTE_29", "x": 52, "y": 10, "settle": 150}`
- frame 151: `{"op": "write", "name": "wRepelEffect", "value": 250, "k": 0}`
- frame 211: `{"op": "face", "direction": "left"}`

## Resources (scene window)

Sprites on screen at most 28 of 40; at most 6 on one scanline (limit 10); 0 of 607 frames missed (0.0%).

## Beats

- frame 151, mark: three steps from the feather
- frame 151, mark: walking to the feather
- frame 153, script: ChangeDirectionScript
- frame 216, script: Route29FeatherScript
- frame 437, script: ShowEmoteScript
- frame 471, script: Route29FeatherScript
- frame 637, mark: feather taken

## Ledger observations this scene bears on

| Ledger | This run | Source |
|---|---|---|
| L78 | reproduced as a review candidate: the follower is absent, behind, or drawn on someone (1 finding; see the frames) | script text found |

## Source evidence (what the script text requests)

**maps/Route29.asm:110** — the feather pickup script

```
Route29FeatherScript:
	opentext
	writetext Route29FeatherText
	playsound SFX_KEY_ITEM
	waitsfx
	showemote EMOTE_SPARKLE, PLAYER, 15
	writetext Route29FeatherGotText
	waitbutton
	closetext
	advraise ADVC_FEATHER, 1
	advflagset ADVF_NOTE_FEATHER
	disappear ROUTE29_FEATHER
	end
```

## Detector findings (review candidates; none is a verdict)

| id | level | kind | frames | script | detail |
|---|---|---|---|---|---|
| F03 | candidate | follower-on-player | 437-757 | ShowEmoteScript | follower drawn on the player's own tile for 321 frames, both visible |
| F02 | candidate | sprite-over-textbox | 438-470 | ShowEmoteScript | 4 sprites drawn over the open text box for 33 frames: WILD_MON |
| F01 | context | actor-exit | 635-636 | Route29FeatherScript | SCENE_PROPS was last seen at (48,10) and vanishes in place |

## Annotations

- **N1** (owner, observation, open): The follower behaves abnormally during Rainbow Feather collection (owner playtest, Dec 1 2026; precise trigger unknown).

Open `review.html` for frame stepping.
