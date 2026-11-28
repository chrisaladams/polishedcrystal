; The Rocket Research Station, part 1 (The Awakening of Johto, section 6.F): a hidden Rocket facility behind the Lake of Rage. Rocket made the
; Lake's forced Gyarados and worsened what it did not cause. Found only in a thunderstorm (Raikou's static reveals the door); power is routed by
; throwing three switches in the order a log gives; the second floor shows tanks, what each executive left behind, and the records, which the
; player can hand to Elm, delete or leave. No corridors of trainers: nothing here is a battle. Map-local scripts reach these through farsjump.

DEF STATION_SWITCH_ORDER_1 EQU 2 ; B, then A, then C
DEF STATION_SWITCH_ORDER_2 EQU 1
DEF STATION_SWITCH_ORDER_3 EQU 3

StationSwitchThrow:
; hScriptVar = the switch thrown (1 A, 2 B, 3 C): 0 wrong (starts over), 1 or 2 right so far, 3 complete
	ld a, BANK(wPowerSeq)
	call StackCallInWRAMBankA
	ldh a, [hScriptVar]
	ld c, a
	ld a, [wPowerSeq]
	ld b, a
	ld hl, .order
	ld e, a
	ld d, 0
	add hl, de
	ld a, [hl] ; the switch that is next
	cp c
	jr nz, .wrong
	inc b
	ld a, b
	ld [wPowerSeq], a
	cp 3
	jr z, .complete
	ldh [hScriptVar], a
	ret
.complete
	xor a
	ld [wPowerSeq], a
	ld a, 3
	ldh [hScriptVar], a
	ret
.wrong
	xor a
	ld [wPowerSeq], a
	ldh [hScriptVar], a
	ret
.order
	db STATION_SWITCH_ORDER_1, STATION_SWITCH_ORDER_2, STATION_SWITCH_ORDER_3

StationStormCheck:
; hScriptVar = TRUE in a thunderstorm
	ld a, [wCurWeather]
	cp OW_WEATHER_THUNDERSTORM
	ld a, TRUE
	jr z, .out
	xor a
.out
	ldh [hScriptVar], a
	ret

StationEntryFar:
; the rock face on the Lake of Rage's south shore
	advflagcheck ADVF_STATION_FOUND
	iftruefwd .Open
	callasm StationStormCheck
	iffalsefwd .Plain
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_DARK
	pause 15
	scene_flash 2
	earthquake 14
	pause 10
	scene_flash 1
	scene_end
	showtext StationFoundText
	advflagset ADVF_STATION_FOUND
	advflagset ADVF_NOTE_STATION_FOUND
	advraise ADVC_STATION, 1
.Open:
	warp ROCKET_STATION_1F, 3, 5
	end
.Plain:
	jumptext StationRockText

StationLogFar:
	advflagcheck ADVF_STATION_POWER
	iftrue_jumptext StationLogDoneText
	jumptext StationLogText

StationSwitchAFar:
	setval 1
	sjumpfwd StationSwitchCommon
StationSwitchBFar:
	setval 2
	sjumpfwd StationSwitchCommon
StationSwitchCFar:
	setval 3
StationSwitchCommon:
	callasm StationSwitchThrow
	ifequalfwd 3, .Complete
	ifequalfwd 0, .Wrong
	jumptext StationSwitchRightText
.Wrong:
	jumptext StationSwitchWrongText
.Complete:
	advflagcheck ADVF_STATION_POWER
	iftrue_jumptext StationSwitchHumText
	scene_begin
	playsound SFX_ELEVATOR_END
	scene_tint TINT_RED
	pause 10
	scene_flash 1
	scene_pulse TINT_GOLD
	scene_end
	showtext StationPowerText
	advflagset ADVF_STATION_POWER
	advraise ADVC_STATION, 2
	end

StationDoorFar:
	advflagcheck ADVF_STATION_POWER
	iffalse_jumptext StationDoorLockedText
	warp ROCKET_STATION_2F, 3, 13
	end

StationOutFar:
	warp LAKE_OF_RAGE, 19, 28
	end

StationUpFar:
	warp ROCKET_STATION_1F, 3, 16
	end

StationTank1Far:
	advflagcheck ADVF_TANK_1
	iftrue_jumptext StationTankEmptyText
	opentext
	writetext StationTank1Text
	yesorno
	iffalse_endtext
	closetext
	advflagset ADVF_TANK_1
	sjumpfwd StationTankOpened
StationTank2Far:
	advflagcheck ADVF_TANK_2
	iftrue_jumptext StationTankEmptyText
	opentext
	writetext StationTank2Text
	yesorno
	iffalse_endtext
	closetext
	advflagset ADVF_TANK_2
	sjumpfwd StationTankOpened
StationTank3Far:
	advflagcheck ADVF_TANK_3
	iftrue_jumptext StationTankEmptyText
	opentext
	writetext StationTank3Text
	yesorno
	iffalse_endtext
	closetext
	advflagset ADVF_TANK_3
	sjumpfwd StationTankOpened
StationTankOpened:
	scene_begin
	playsound SFX_SURF
	scene_tint TINT_BLUE
	scene_pulse TINT_WHITE
	cry GYARADOS
	scene_end
	showtext StationTankOpenedText
	advflagset ADVF_NOTE_STATION_TANKS
	end

StationArcherFar:
	advflagset ADVF_EXEC_ARCHER
	showtext StationArcherText
	sjumpfwd StationExecCheck
StationArianaFar:
	advflagset ADVF_EXEC_ARIANA
	showtext StationArianaText
	sjumpfwd StationExecCheck
StationProtonFar:
	advflagset ADVF_EXEC_PROTON
	showtext StationProtonText
	sjumpfwd StationExecCheck
StationPetrelFar:
	advflagset ADVF_EXEC_PETREL
	showtext StationPetrelText
StationExecCheck:
	advflagcheck ADVF_EXEC_ARCHER
	iffalsefwd .Done
	advflagcheck ADVF_EXEC_ARIANA
	iffalsefwd .Done
	advflagcheck ADVF_EXEC_PROTON
	iffalsefwd .Done
	advflagcheck ADVF_EXEC_PETREL
	iffalsefwd .Done
	advflagset ADVF_NOTE_STATION_EXECS
.Done:
	end

StationRecordsFar:
; the Station's records: hand them to Elm, delete them, or leave them. Once.
	advflagcheck ADVF_RECORDS_GIVEN
	iftrue_jumptext StationRecordsGivenText
	advflagcheck ADVF_RECORDS_DELETED
	iftrue_jumptext StationRecordsDeletedText
	advflagcheck ADVF_RECORDS_LEFT
	iftrue_jumptext StationRecordsLeftText
	opentext
	writetext StationRecordsText
	promptbutton
	loadmenu .Menu
	verticalmenu
	closewindow
	ifequalfwd 1, .Give
	ifequalfwd 2, .Delete
	ifequalfwd 3, .Leave
	closetext
	end
.Give:
	writetext StationGiveText
	waitbutton
	closetext
	advflagset ADVF_RECORDS_GIVEN
	sjumpfwd .Decided
.Delete:
	writetext StationDeleteText
	waitbutton
	closetext
	advflagset ADVF_RECORDS_DELETED
	sjumpfwd .Decided
.Leave:
	writetext StationLeaveText
	waitbutton
	closetext
	advflagset ADVF_RECORDS_LEFT
.Decided:
	advflagset ADVF_NOTE_STATION_RECORDS
	advraise ADVC_STATION, 3
	end
.Menu:
	db MENU_BACKUP_TILES
	menu_coords 0, 0, 14, 7
	dw .Choices
	db 1
.Choices:
	db STATICMENU_CURSOR
	db 3
	db "Give to Elm@"
	db "Delete@"
	db "Leave them@"

StationRockText:
	text "A rock face, cold"
	line "and damp. The"
	cont "Pokegear radio"
	cont "hisses here more"
	cont "than it should."
	done

StationFoundText:
	text "The storm's static"
	line "rattles the radio"
	cont "and the rock face"
	cont "swings inward on"
	cont "a hidden hinge."
	done

StationLogText:
	text "Maintenance log:"
	line "after an outage,"
	cont "restore power in"
	cont "this order: switch"
	cont "B, then A, then C."
	done

StationLogDoneText:
	text "Maintenance log:"
	line "power restored."
	done

StationSwitchRightText:
	text "The switch clunks"
	line "and a relay hums."
	done

StationSwitchWrongText:
	text "The switch clunks,"
	line "and every relay"
	cont "drops out at once."
	done

StationSwitchHumText:
	text "The relay hums,"
	line "steady."
	done

StationPowerText:
	text "The three relays"
	line "catch, one after"
	cont "another, and the"
	cont "sealed door at the"
	cont "south end thuds"
	cont "open."
	done

StationDoorLockedText:
	text "A sealed door. No"
	line "power to it."
	done

StationTank1Text:
	text "A tank of green"
	line "water. A Gyarados"
	cont "curls inside,"
	cont "scarred, its eyes"
	cont "dull."

	para "Open the tank?"
	done

StationTank2Text:
	text "A tank of dim"
	line "water. A Gyarados,"
	cont "half-evolved,"
	cont "turns slowly."

	para "Open the tank?"
	done

StationTank3Text:
	text "A tank with a lone"
	line "Magikarp, thin and"
	cont "pale, waiting its"
	cont "turn."

	para "Open the tank?"
	done

StationTankOpenedText:
	text "The tank drains in"
	line "a rush. The"
	cont "Pokemon slides out"
	cont "through a grating"
	cont "toward the lake,"
	cont "and is gone."
	done

StationTankEmptyText:
	text "An empty tank, the"
	line "glass still wet."
	done

StationArcherText:
	text "A neat desk, a"
	line "framed photo of a"
	cont "man in a long"
	cont "coat. A memo: Make"
	cont "no mistakes. He"
	cont "would be proud."
	done

StationArianaText:
	text "A schedule pinned"
	line "to the wall,"
	cont "minute by minute."
	cont "Notes in the"
	cont "margin: Subjects"
	cont "are inventory."
	done

StationProtonText:
	text "A whiteboard of"
	line "boasts: NUMBER ONE"
	cont "IN EVOLUTION, and"
	cont "a drawing of the"
	cont "other executives"
	cont "looking small."
	done

StationPetrelText:
	text "A costume rack: a"
	line "janitor's coat,"
	cont "a scientist's, a"
	cont "clown's. A mirror"
	cont "with lipstick on"
	cont "the glass."
	done

StationRecordsText:
	text "The Station's"
	line "records, every"
	cont "experiment, by"
	cont "tank. The oldest"
	cont "pages are from the"
	cont "Cinnabar lab."
	done

StationGiveText:
	text "You copy the"
	line "records to take to"
	cont "Prof. Elm."
	done

StationDeleteText:
	text "You wipe the"
	line "records. What the"
	cont "tanks held, no one"
	cont "else will read."
	done

StationLeaveText:
	text "You leave the"
	line "records as they"
	cont "are, for someone"
	cont "else to find."
	done

StationRecordsGivenText:
	text "The records are"
	line "copied and gone to"
	cont "Elm."
	done

StationRecordsDeletedText:
	text "The terminal is"
	line "blank."
	done

StationRecordsLeftText:
	text "The records wait,"
	line "untouched."
	done
