; Beneath the Whirl Islands, part 2 (The Awakening of Johto): the gap at low tide, the tide cave and the sealed hall.
; Reached once the lookout has shown the shadow (ADVC_SEA 3). Map-local scripts reach these through a one-line farsjump.

WhirlGapFar:
; the wall at the end of Whirl Islands B2F's landing: stone, or at low tide a gap
	advatleast ADVC_SEA, 3
	iffalse_jumptext WhirlWallText
	callasm GetTide
	ifnotequal TIDE_LOW, .High
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_BLUE
	earthquake 12
	pause 10
	scene_flash 1
	scene_end
	showtext WhirlGapText
	warp WHIRL_ISLAND_TIDE_CAVE, 4, 5
	end
.High:
	jumptext WhirlGapHighText

WhirlHallDoorFar:
; the door in the tide cave: opened for the first time with an earthquake and light
	advflagcheck ADVF_HALL_OPENED
	iftruefwd .Open
	scene_begin
	musicfadeout MUSIC_NONE, 8
	earthquake 30
	scene_tint TINT_DARK
	pause 20
	scene_flash 3
	scene_end
	showtext WhirlDoorFirstText
	advflagset ADVF_HALL_OPENED
.Open:
	warp WHIRL_ISLAND_SEALED_HALL, 9, 16
	end

WhirlHallPoolFar:
; the sealed hall's pool: disturb it, leave it, or listen. Once.
	advflagcheck ADVF_HALL_DISTURBED
	iftruefwd .Down
	advflagcheck ADVF_HALL_LEFT
	iftruefwd .Down
	advflagcheck ADVF_HALL_LISTENED
	iffalsefwd .Ask
.Down:
; decided: the pool is a stair to the Tide Run (data/events/tide_run.asm)
	farsjump TideRunDownFar
.Ask:
	opentext
	writetext WhirlPoolText
	promptbutton
	loadmenu .Menu
	verticalmenu
	closewindow
	ifequalfwd 1, .Disturb
	ifequalfwd 2, .Leave
	ifequalfwd 3, .Listen
	closetext
	end
.Disturb:
	closetext
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_BLUE
	earthquake 30
	scene_flash 2
	scene_pan UP, 8
	appear 1
	cry LUGIA
	scene_pulse TINT_WHITE
	showtext WhirlDisturbedText
	scene_flash 3
	disappear 1
	scene_pan_back UP, 8
	scene_end
	advflagset ADVF_HALL_DISTURBED
	advflagset ADVF_NOTE_HALL_DISTURBED
	advraise ADVC_SEA, 4
	end
.Leave:
	writetext WhirlLeaveText
	waitbutton
	closetext
	advflagset ADVF_HALL_LEFT
	advflagset ADVF_NOTE_HALL_LEFT
	advraise ADVC_SEA, 4
	end
.Listen:
	closetext
	scene_begin
	scene_tint TINT_BLUE
	pause 40
	scene_pulse TINT_BLUE
	pause 30
	scene_pulse TINT_BLUE
	scene_end
	showtext WhirlListenText
	advflagset ADVF_HALL_LISTENED
	advflagset ADVF_NOTE_HALL_LISTENED
	advraise ADVC_SEA, 4
	end
.Menu:
	db MENU_BACKUP_TILES
	menu_coords 0, 0, 14, 7
	dw .Choices
	db 1
.Choices:
	db STATICMENU_CURSOR
	db 3
	db "Disturb it@"
	db "Leave it@"
	db "Listen@"

WhirlWallText:
	text "Wet stone, black"
	line "with age."
	done

WhirlGapHighText:
	text "The wall is wet to"
	line "here. Something"
	cont "dark shows under"
	cont "the water: not"
	cont "now."
	done

WhirlGapText:
	text "The water draws"
	line "back from the wall"
	cont "and a gap shows,"
	cont "just wide enough."
	done

WhirlDoorFirstText:
	text "A slab of stone"
	line "that was never a"
	cont "door slides aside."
	cont "Light spills out."
	done

WhirlPoolText:
	text "A pool, black and"
	line "still, in a hall"
	cont "that has been"
	cont "shut a long time."

	para "Something sleeps"
	line "under it."
	done

WhirlDisturbedText:
	text "Something vast"
	line "rises, white and"
	cont "silver. It looks"
	cont "at you, not"
	cont "unkindly, and"
	cont "leaves."
	done

WhirlLeaveText:
	text "You turn away and"
	line "let it sleep."
	done

WhirlListenText:
	text "Far below, a slow"
	line "breath, in time"
	cont "with the tide."
	done

WhirlPoolEmptyText:
	text "The pool is empty"
	line "and still."
	done

WhirlPoolSleepingText:
	text "The pool, black"
	line "and still. It"
	cont "sleeps."
	done
