# Shamouti Shrine: THE POWER OF ONE: the storm, the three guardians in the lightning, Melody's song, Lugia rising

`shamouti.power_of_one` — bundle for ROM `polishedcrystal-3.2.3.gbc`

## Provenance

| | |
|---|---|
| ROM SHA-1 | `68ae5a3121986507a0a38089b93932f4fcdbdb2a` |
| symbols SHA-1 | `0323eba66b45bd45a84222764b99e7640d59bbc5` |
| commit | `c88e0ded5` (working tree had uncommitted changes) |
| emulator | PyBoy (not cycle-exact; CGB), seed 1 |
| start state | `newgame_totodile` (cached) |
| frames | 2396 (scene window from frame 210) |
| inputs | 116 button presses (gameplay); 11 injections (listed below) |
| staging | a test staging recipe: this is **not** proof the scene is naturally reachable |
| attempts | 1 |
| unexpected battle | no |

Injections:

- frame 0: `{"op": "teleport", "map": "SHAMOUTI_SHRINE_RUINS", "x": 10, "y": 17, "settle": 150}`
- frame 150: `{"op": "write", "name": "wRepelEffect", "value": 250, "k": 0}`
- frame 150: `{"op": "event", "name": "EVENT_GOT_MYSTICTICKET_FROM_RED", "on": true}`
- frame 150: `{"op": "event", "name": "EVENT_RESTORED_SHAMOUTI_BEACONS", "on": false}`
- frame 150: `{"op": "event", "name": "EVENT_HEARD_SHAMOUTI_BEACONS", "on": true}`
- frame 150: `{"op": "event", "name": "EVENT_TUNED_FIRE_BEACON", "on": true}`
- frame 150: `{"op": "event", "name": "EVENT_TUNED_ICE_BEACON", "on": true}`
- frame 150: `{"op": "event", "name": "EVENT_TUNED_LIGHTNING_BEACON", "on": true}`
- frame 150: `{"op": "event", "name": "EVENT_BEAT_LAWRENCE", "on": true}`
- frame 150: `{"op": "teleport", "map": "SHAMOUTI_SHRINE_RUINS", "x": 10, "y": 18, "settle": 60}`
- frame 210: `{"op": "face", "direction": "up"}`

## Staging and checks (how this capture was reached, and whether it shows the scene)

Status **validated**; entry tier **interaction** (object at 10,17 on ShamoutiShrineRuins). Chain: ShamoutiShrineKeeper -> ShamoutiRestoreBeacons.

| check | result | detail |
|---|---|---|
| entered | pass | script labels seen: ShamoutiShrineKeeper, ShamoutiShrineKeeper.Check, ShamoutiCheckBeacons, ShamoutiRestoreBeacons, Script_earthquake.script, ShamoutiGiveSilverWing, GiveKeyItemScript |
| target-label | pass | ShamoutiRestoreBeacons ran |
| scene-commands | pass | ran: scene_begin, scene_weather, scene_tint, scene_pan, scene_place, scene_shadow, scene_flash, scene_pan_back, scene_restore, scene_unshadow, scene_end |
| completed | pass | the script ended before the capture ended |
| expected-actors | pass | all drawn at some frame |
| no-battle | pass | none |
| prerequisites | pass | all conditions found in the chain were staged |

Conditions staged by injection: EVENT_GOT_MYSTICTICKET_FROM_RED set, EVENT_RESTORED_SHAMOUTI_BEACONS clear, EVENT_HEARD_SHAMOUTI_BEACONS set, EVENT_TUNED_FIRE_BEACON set, EVENT_TUNED_ICE_BEACON set, EVENT_TUNED_LIGHTNING_BEACON set, EVENT_BEAT_LAWRENCE set.
Not staged (unresolved): none.

## Resources (scene window)

Sprites on screen at most 40 of 40; at most 9 on one scanline (limit 10); 0 of 2187 frames missed (0.0%).

## Beats

- frame 210, mark: beside the object
- frame 210, mark: interaction with ShamoutiRestoreBeacons
- frame 215, script: ShamoutiRestoreBeacons
- frame 229, script: Script_earthquake.script
- frame 290, script: ShamoutiRestoreBeacons
- frame 625, script: Script_earthquake.script
- frame 658, script: ShamoutiRestoreBeacons
- frame 1188, script: Script_earthquake.script
- frame 1236, script: ShamoutiRestoreBeacons
- frame 1937, script: GiveKeyItemScript
- frame 2142, script: ShamoutiGiveSilverWing
- frame 2284, script: ShamoutiRestoreBeacons
- frame 2306, mark: script ended

## Ledger observations this scene bears on

| Ledger | This run | Source |
|---|---|---|
| L79 | not seen in this run (artistic feedback: judged by the owner, not detected) | script text found |

## Source evidence (what the script text requests)

**maps/ShamoutiShrineRuins.asm:297** — the scene script

```
ShamoutiRestoreBeacons:
	setevent EVENT_RESTORED_SHAMOUTI_BEACONS
	; (a story scene: the storm at its height, the three guardians in the
	; lightning, Melody's song, Lugia rising from the dark, and the sky
	; clearing as the storm ends)
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_weather OW_WEATHER_THUNDERSTORM
	scene_tint TINT_DARK
	playsound SFX_THUNDER_OW
	earthquake 30
	; the camera rises into the storm: three shapes in the lightning
	scene_pan UP, 3
	playmusic MUSIC_SUMMONING_DANCE_HGSS
	scene_place SHAMOUTISHRINERUINS_ARTICUNO, -3, -1
	scene_place SHAMOUTISHRINERUINS_ZAPDOS, 0, -2
	scene_place SHAMOUTISHRINERUINS_MOLTRES, 3, -1
	appear SHAMOUTISHRINERUINS_ARTICUNO
	scene_shadow SHAMOUTISHRINERUINS_ARTICUNO
	playsound SFX_THUNDER_OW
	scene_flash 1
	scene_tint TINT_DARK ; (a flash comes back to the scene's own light)
	cry ARTICUNO
	waitsfx
	appear SHAMOUTISHRINERUINS_MOLTRES
	scene_shadow SHAMOUTISHRINERUINS_MOLTRES
	playsound SFX_THUNDER_OW
	scene_flash 1
	scene_tint TINT_DARK
	cry MOLTRES
	waitsfx
	appear SHAMOUTISHRINERUINS_ZAPDOS
	scene_shadow SHAMOUTISHRINERUINS_ZAPDOS
	playsound SFX_THUNDER_OW
	scene_flash 1
	scene_tint TINT_DARK
	cry ZAPDOS
	waitsfx
	earthquake 16
	showtext .Guardians
	playsound SFX_THUNDER_OW
	scene_flash 2
	disappear SHAMOUTISHRINERUINS_ARTICUNO
	disappear SHAMOUTISHRINERUINS_ZAPDOS
	disappear SHAMOUTISHRINERUINS_MOLTRES
	scene_pan_back UP, 3
	; Melody's song carries out where the lights meet
	playmusic MUSIC_LUGIAS_SONG_2000
	scene_restore
	scene_tint TINT_BLUE
	showtext .Song
	; and the guardian of the sea rises: the camera goes up to meet it
	scene_pan UP, 2
	scene_place SHAMOUTISHRINERUINS_LUGIA, -1, -3
	appear SHAMOUTISHRINERUINS_LUGIA
	scene_shadow SHAMOUTISHRINERUINS_LUGIA
	earthquake 24
	cry LUGIA
	waitsfx
	playsound SFX_THUNDER_OW
	scene_flash 2
	scene_unshadow SHAMOUTISHRINERUINS_LUGIA
	scene_weather OW_WEATHER_NONE ; (the storm breaks)
	scene_restore
	showtext .Lugia
	cry LUGIA
	waitsfx
	pause 30
	disappear SHAMOUTISHRINERUINS_LUGIA
	scene_pan_back UP, 2
	showtext .Calm
	opentext
	scall ShamoutiGiveSilverWing
	closetext
	scene_end ; (the map's music back, and its own weather: the storm is over)
	end

.Guardians:
	text "Three shapes wheel"
	line "through the storm,"
	cont "fire, ice and"
	cont "lightning."
	para "The sea itself"
	line "seems to answer."
	done

.Lugia:
	text "Lugia! The guard-"
	line "ian of the sea"
	cont "rises between the"
	cont "lights."
	para "The three calm as"
	line "it sings."
	done

.Song:
	text "Melody's song"
	line "carries out where"
	cont "the lights meet."
	para "Something huge"
	line "passes underneath."
	done
.Calm:
	text "The waves settle."
	para "A ferry sounds its"
	line "horn beyond the"
	cont "reef, then turns"
	cont "toward the lights."
	done

ShamoutiShrineRuinsGrampsText:
	text "This shrine was"
	line "magnificent when"
	cont "I was a child."

	para "But alas, it was"
	line "wrecked by a storm"
	cont "many years ago."

	para "The storm threat-"
	line "ened the entire"
	cont "island, but we"

	para "were protected by"
	line "the Guardian of"
	cont "the Seas."

	para "Every year, I give"
	line "thanks in honor"

	para "of the great"
	line "#mon who kept"
	cont "us safe."
	done

ShamoutiShrineRuinsLadyText:
	text "I simply had to"
	line "stop at Shamouti"

	para "Island on my"
	line "world tour."

	para "Apparently there's"
	line "a talking #mon"
	cont "here somewhere."
	done

```

## Detector findings (review candidates; none is a verdict)

| id | level | kind | frames | script | detail |
|---|---|---|---|---|---|
| F26 | candidate | follower-on-player | 229-289 | Script_earthquake.script | follower drawn on the player's own tile for 61 frames, both visible |
| F01 | candidate | player-not-visible | 290-985 | ShamoutiRestoreBeacons | player hidden/not drawn for 696 frames; the camera moved during it (99 scroll positions), so clipping is possible |
| F18 | candidate | follower-absent | 322-2396 | ShamoutiRestoreBeacons | follower hidden/missing/not drawn for 2075 frames after the player had walked; the player moved |
| F19 | candidate | sprite-drawn-white | 388-391 | ShamoutiRestoreBeacons | sprites GRAMPS, MELODY drawn with an almost white palette for 4 frames (palette mean 31 of 31) |
| F13 | candidate | screen-flash | 389-393 | ShamoutiRestoreBeacons | brightness 85 to a peak of 248 over 5 frames |
| F20 | candidate | sprite-drawn-white | 475-478 | ShamoutiRestoreBeacons | sprites GRAMPS, MELODY, MON_ICON drawn with an almost white palette for 4 frames (palette mean 31 of 31) |
| F14 | candidate | screen-flash | 476-480 | ShamoutiRestoreBeacons | brightness 84 to a peak of 248 over 5 frames |
| F21 | candidate | sprite-drawn-white | 562-565 | ShamoutiRestoreBeacons | sprites GRAMPS, MELODY, MON_ICON drawn with an almost white palette for 4 frames (palette mean 31 of 31) |
| F15 | candidate | screen-flash | 563-567 | ShamoutiRestoreBeacons | brightness 84 to a peak of 248 over 5 frames |
| F22 | candidate | sprite-drawn-white | 852-855 | ShamoutiRestoreBeacons | sprites GRAMPS, MELODY, MON_ICON drawn with an almost white palette for 4 frames (palette mean 31 of 31) |
| F16 | candidate | screen-flash | 853-867 | ShamoutiRestoreBeacons | brightness 83 to a peak of 248 over 15 frames |
| F23 | candidate | sprite-drawn-white | 862-865 | ShamoutiRestoreBeacons | sprites GRAMPS, MELODY, MON_ICON drawn with an almost white palette for 4 frames (palette mean 31 of 31) |
| F02 | candidate | player-not-visible | 1123-1772 | ShamoutiRestoreBeacons | player hidden/not drawn for 650 frames; the camera moved during it (66 scroll positions), so clipping is possible |
| F24 | candidate | sprite-drawn-white | 1345-1348 | ShamoutiRestoreBeacons | sprites BIG_LUGIA, GRAMPS, MELODY drawn with an almost white palette for 4 frames (palette mean 31 of 31) |
| F17 | candidate | screen-flash | 1346-1360 | ShamoutiRestoreBeacons | brightness 118 to a peak of 248 over 15 frames |
| F25 | candidate | sprite-drawn-white | 1355-1358 | ShamoutiRestoreBeacons | sprites BIG_LUGIA, GRAMPS, MELODY drawn with an almost white palette for 4 frames (palette mean 31 of 31) |
| F03 | context | actor-entrance | 211-211 |  | MELODY first appears in place at (14,14), 4 tiles from the player |
| F04 | context | actor-entrance | 474-474 | ShamoutiRestoreBeacons | MON_ICON first appears in place at (13,14), 3 tiles from the player |
| F05 | context | actor-entrance | 626-626 | Script_earthquake.script | MON_ICON first appears in place at (7,14), 3 tiles from the player |
| F06 | context | actor-entrance | 626-626 | Script_earthquake.script | MON_ICON first appears in place at (10,13), 2 tiles from the player |
| F07 | context | actor-exit | 657-658 | Script_earthquake.script | GRAMPS was last seen at (10,17) and vanishes in place |
| F08 | context | actor-exit | 871-872 | ShamoutiRestoreBeacons | MON_ICON was last seen at (13,14) and vanishes in place |
| F09 | context | actor-exit | 871-872 | ShamoutiRestoreBeacons | MON_ICON was last seen at (7,14) and vanishes in place |
| F10 | context | actor-exit | 871-872 | ShamoutiRestoreBeacons | MON_ICON was last seen at (10,13) and vanishes in place |
| F11 | context | actor-entrance | 1188-1188 | Script_earthquake.script | BIG_LUGIA first appears in place at (9,13), 3 tiles from the player |
| F12 | context | actor-exit | 1703-1704 | ShamoutiRestoreBeacons | BIG_LUGIA was last seen at (9,13) and vanishes in place |

## Annotations


## Artistic evidence (measured; not a rating)

Scene window: frames 210-2396, 36.6 s. These are measurements with frame references; what only a person can judge is listed under each heading.

### Pacing

* the text box is open for 0.0 s and something on screen is changing for 12.9 s of the 36.6 s
* player presses during the scene: 116
* judge by eye: whether a still span is a held beat or dead air; whether the pace suits the music

### Atmosphere

* brightness 83 to 248 (start 170, end 169); 92 palette changes; music ids: 148@210, 8@212, 37@229, 0@284, 165@387, 37@388, 9@406, 37@475
* fade down over 0.2 s, frames 392-406 (brightness 248 to 84)
* fade down over 0.2 s, frames 479-493 (brightness 248 to 84)
* fade down over 0.2 s, frames 566-580 (brightness 248 to 84)
* fade down over 0.1 s, frames 975-983 (brightness 172 to 119)
* abrupt brightness steps (more than 20 in one frame) at frames: 389, 476, 563, 662, 846, 853, 863, 987
* audio: loudness 0 to 52; silent for 1 s or more: 285-387
  * visual event at frame 216, nearest change in loudness at 213 (3 frames apart)
  * visual event at frame 218, nearest change in loudness at 213 (5 frames apart)
  * visual event at frame 219, nearest change in loudness at 213 (6 frames apart)
  * visual event at frame 220, nearest change in loudness at 213 (7 frames apart)
  * visual event at frame 221, nearest change in loudness at 227 (6 frames apart)
  * visual event at frame 222, nearest change in loudness at 227 (5 frames apart)
* judge by eye and ear: whether the colours and music suit the moment; whether a flash or fade lands on the sound as intended

### Composition at each beat

| frame | beat | visible | where (screen px) | outside the middle area |
|---|---|---|---|---|
| 210 | beside the object | 4 | KRIS 64,64; GRAMPS 64,48; WILD_MON 144,112; WILD_MON 64,112 | WILD_MON |
| 210 | interaction with ShamoutiRestoreBeacons | 4 | KRIS 64,64; GRAMPS 64,48; WILD_MON 144,112; WILD_MON 64,112 | WILD_MON |
| 215 | ShamoutiRestoreBeacons | 5 | KRIS 64,64; GRAMPS 64,48; MELODY 128,0; WILD_MON 144,112 | MELODY, WILD_MON |
| 229 | Script_earthquake.script | 8 | KRIS 64,64; GRAMPS 64,48; MELODY 128,0; FOLLOWER_MON 64,64 | MELODY |
| 290 | ShamoutiRestoreBeacons | 5 | GRAMPS 64,48; MELODY 128,0; WILD_MON 144,112 | MELODY, WILD_MON |
| 625 | Script_earthquake.script | 3 | GRAMPS 64,96; MELODY 128,48; MON_ICON 112,48 | none |
| 658 | ShamoutiRestoreBeacons | 4 | MELODY 128,48; MON_ICON 16,48; MON_ICON 112,48 | MON_ICON |
| 1188 | Script_earthquake.script | 4 | GRAMPS 64,80; MELODY 128,32; BIG_LUGIA 48,16 | BIG_LUGIA |
| 1236 | ShamoutiRestoreBeacons | 3 | GRAMPS 64,80; MELODY 128,32; BIG_LUGIA 48,16 | BIG_LUGIA |
| 1937 | GiveKeyItemScript | 4 | KRIS 64,64; GRAMPS 64,48; MELODY 128,0; LINK_TRAINER 64,64 | MELODY |
| 2142 | ShamoutiGiveSilverWing | 4 | KRIS 64,64; GRAMPS 64,48; MELODY 128,0; LINK_TRAINER 64,64 | MELODY |
| 2284 | ShamoutiRestoreBeacons | 4 | KRIS 64,64; GRAMPS 64,48; MELODY 128,0; LINK_TRAINER 64,64 | MELODY |
| 2306 | script ended | 6 | KRIS 64,64; GRAMPS 64,48; MELODY 128,0; WILD_MON 144,112 | MELODY, WILD_MON |

* judge by eye: whether the framing directs the eye to the right subject; balance, negative space, depth between figures

### Choreography

| actor | tiles walked | relocations | turns | first move | last move | seconds from first to last move |
|---|---|---|---|---|---|---|
| WILD_MON | 1 | 0 | 21 | 2315 | 2315 | 0.0 |
| KRIS | 0 | 0 | 5 | None | None | 0 |
| GRAMPS | 0 | 0 | 3 | None | None | 0 |
| MELODY | 0 | 0 | 1 | None | None | 0 |
| WILD_MON | 0 | 0 | 16 | None | None | 0 |
| WILD_MON | 0 | 0 | 17 | None | None | 0 |
| FOLLOWER_MON | 0 | 0 | 5 | None | None | 0 |
| LINK_TRAINER | 0 | 154 | 0 | 625 | 1233 | 10.18 |
| MON_ICON | 0 | 0 | 1 | None | None | 0 |
| MON_ICON | 0 | 0 | 1 | None | None | 0 |
| MON_ICON | 0 | 0 | 1 | None | None | 0 |
| BIG_LUGIA | 0 | 0 | 1 | None | None | 0 |

* most actors moving in one frame: 1; never move: none
* judge by eye: whether the movement reads as intention (a gesture, a reaction) or as logistics; timing between a line of text and a movement


Open `review.html` for frame stepping.
