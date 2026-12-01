# Cherrygrove: the third bottle, Lyra reads them and runs to the rock

`cherrygrove.bottle3` — bundle for ROM `polishedcrystal-3.2.3.gbc`

## Provenance

| | |
|---|---|
| ROM SHA-1 | `2dbf84cbd59fe91d03fc0000948e5b21c68a7e2c` |
| symbols SHA-1 | `248a17502ee8483c67adca26f943bb93db65f0cc` |
| commit | `5291713b8` (working tree had uncommitted changes) |
| emulator | PyBoy (not cycle-exact; CGB), seed 1 |
| start state | `newgame_totodile` (cached) |
| frames | 1111 (scene window from frame 213) |
| inputs | 44 button presses (gameplay); 7 injections (listed below) |
| staging | a test staging recipe: this is **not** proof the scene is naturally reachable |
| attempts | 1 |
| unexpected battle | no |

Injections:

- frame 0: `{"op": "call", "label": "RaiseAdventureCounter", "regs": {"bc": 256}}`
- frame 1: `{"op": "call", "label": "AdventureFlagAction", "regs": {"bc": 256, "de": 168}}`
- frame 2: `{"op": "call", "label": "AdventureFlagAction", "regs": {"bc": 256, "de": 169}}`
- frame 3: `{"op": "write", "name": "wRTCHours", "value": 6, "k": 0}`
- frame 3: `{"op": "teleport", "map": "NEW_BARK_TOWN", "x": 6, "y": 8, "settle": 60}`
- frame 63: `{"op": "teleport", "map": "CHERRYGROVE_CITY", "x": 14, "y": 10, "settle": 150}`
- frame 213: `{"op": "face", "direction": "up"}`

## Resources (scene window)

Sprites on screen at most 19 of 40; at most 5 on one scanline (limit 10); 0 of 899 frames missed (0.0%).

## Beats

- frame 213, mark: Cherrygrove, two bottles read
- frame 213, mark: the third bottle is read
- frame 218, script: BottleThreeFar
- frame 421, script: BottleCheck
- frame 1021, mark: scene over

## Ledger observations this scene bears on

| Ledger | This run | Source |
|---|---|---|
| L71 | reproduced as a review candidate: a watched actor appears, vanishes or is moved between places without a visible walk (3 findings; see the frames) | script text found |

## Source evidence (what the script text requests)

**data/events/bottles.asm:73** — Lyra placed, shown, hidden, moved and shown at the rock

```
BottleCheck:
	advflagset ADVF_NOTE_BOTTLES
	advflagcheck ADVF_BOTTLE_1
	iffalsefwd .More
	advflagcheck ADVF_BOTTLE_2
	iffalsefwd .More
	advflagcheck ADVF_BOTTLE_3
	iffalsefwd .More
	; all three: Lyra arrives, reads them aloud, and races to the rock
	scene_place 13, 2, 0
	appear 13
	showtext BottleLyraText1
	showtext BottleLyraText2
	showtext BottleLyraText3
	disappear 13
	moveobject 13, 21, 13
	pause 20
	appear 13
	advflagset ADVF_BOTTLE_LYRA
.More:
	end

BottleLyraGapFar:
	faceplayer
	opentext
	writetext BottleLyraGapText
	yesorno
	iffalse_jumpopenedtext BottleLyraGapLaterText
```

## Detector findings (review candidates; none is a verdict)

| id | level | kind | frames | script | detail |
|---|---|---|---|---|---|
| F04 | candidate | object-relocated | 978-979 | BottleCheck | LYRA (object 13) moved from (16,10) to (21,13) in one step: from on screen, to a place off screen |
| F01 | context | actor-exit | 420-421 | BottleThreeFar | BALL_CUT_TREE was last seen at (14,9) and vanishes in place |
| F02 | context | actor-entrance | 425-425 | BottleCheck | LYRA first appears in place at (16,10), 2 tiles from the player |
| F03 | context | actor-exit | 978-979 | BottleCheck | LYRA was last seen at (16,10) and vanishes in place |

## Annotations

- **N1** (owner, observation, open): Lyra appears to teleport in the third-bottle scene (owner playtest, Dec 1 2026).
- **N2** (owner, decision, approved): The three bottles appearing at once is intentional; it is not a defect and must not be flagged.

Open `review.html` for frame stepping.
