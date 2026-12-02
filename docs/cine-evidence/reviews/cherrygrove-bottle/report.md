# Cherrygrove: the third bottle, Lyra reads them and runs to the rock

`cherrygrove.bottle3` — bundle for ROM `polishedcrystal-3.2.3.gbc`

## Provenance

| | |
|---|---|
| ROM SHA-1 | `68ae5a3121986507a0a38089b93932f4fcdbdb2a` |
| symbols SHA-1 | `0323eba66b45bd45a84222764b99e7640d59bbc5` |
| commit | `c88e0ded5` (working tree had uncommitted changes) |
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

## Artistic evidence (measured; not a rating)

Scene window: frames 213-1111, 15.1 s. These are measurements with frame references; what only a person can judge is listed under each heading.

### Pacing

* the text box is open for 0.0 s and something on screen is changing for 2.0 s of the 15.1 s
* player presses during the scene: 44
* judge by eye: whether a still span is a held beat or dead air; whether the pace suits the music

### Atmosphere

* brightness 165 to 198 (start 166, end 166); 0 palette changes; music ids: 14@213, 8@215
* abrupt brightness steps (more than 20 in one frame) at frames: 222, 417, 426, 543, 551, 813, 821, 975
* audio: loudness 21 to 50; silent for 1 s or more: never
  * visual event at frame 222, nearest change in loudness at 225 (3 frames apart)
  * visual event at frame 417, nearest change in loudness at 410 (7 frames apart)
  * visual event at frame 426, nearest change in loudness at 425 (1 frames apart)
  * visual event at frame 543, nearest change in loudness at 539 (4 frames apart)
  * visual event at frame 551, nearest change in loudness at 539 (12 frames apart)
  * visual event at frame 813, nearest change in loudness at 809 (4 frames apart)
* judge by eye and ear: whether the colours and music suit the moment; whether a flash or fade lands on the sound as intended

### Composition at each beat

| frame | beat | visible | where (screen px) | outside the middle area |
|---|---|---|---|---|
| 213 | Cherrygrove, two bottles read | 4 | KRIS 64,64; BALL_CUT_TREE 64,48; WILD_MON 16,128; WILD_MON 0,80 | WILD_MON, WILD_MON |
| 213 | the third bottle is read | 4 | KRIS 64,64; BALL_CUT_TREE 64,48; WILD_MON 16,128; WILD_MON 0,80 | WILD_MON, WILD_MON |
| 218 | BottleThreeFar | 3 | KRIS 64,64; BALL_CUT_TREE 64,48; WILD_MON 0,80 | WILD_MON |
| 421 | BottleCheck | 3 | KRIS 64,64; WILD_MON 16,128; WILD_MON 0,80 | WILD_MON, WILD_MON |
| 1021 | scene over | 3 | KRIS 64,64; WILD_MON 16,128; WILD_MON 0,80 | WILD_MON, WILD_MON |

* judge by eye: whether the framing directs the eye to the right subject; balance, negative space, depth between figures

### Choreography

| actor | tiles walked | relocations | turns | first move | last move | seconds from first to last move |
|---|---|---|---|---|---|---|
| KRIS | 0 | 0 | 1 | None | None | 0 |
| BALL_CUT_TREE | 0 | 0 | 0 | None | None | 0 |
| WILD_MON | 0 | 0 | 15 | None | None | 0 |
| WILD_MON | 0 | 0 | 8 | None | None | 0 |
| LYRA | 0 | 0 | 1 | None | None | 0 |

* most actors moving in one frame: 0; never move: BALL_CUT_TREE
* judge by eye: whether the movement reads as intention (a gesture, a reaction) or as logistics; timing between a line of text and a movement


Open `review.html` for frame stepping.
