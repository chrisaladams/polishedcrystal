; Beneath the Whirl Islands, part 1 (The Awakening of Johto): tides from the software clock, the Olivine lighthouse's mirrors,
; the answer from the sea, and the Cianwood lookout. Map-local scripts reach these through a one-line farsjump.

; ---- tides: a twelve-hour cycle from the software clock (hours 5 to 7 are low tide, 8 to 10 rising, 11 to 13 high, 14 to 16 falling)
	const_def
	const TIDE_LOW
	const TIDE_RISING
	const TIDE_HIGH
	const TIDE_FALLING

GetTide::
; hScriptVar = TIDE_*
	ld a, [wRTCHours]
	add 7
.mod
	cp 12
	jr c, .done
	sub 12
	jr .mod
.done
	; 0 to 11 -> 0 to 3 (thirds of three hours)
	ld b, 0
.third
	cp 3
	jr c, .out
	sub 3
	inc b
	jr .third
.out
	ld a, b
	ldh [hScriptVar], a
	ret

; ---- the mirrors: each is turned through four angles; a mirror catches the light only if its angle is right and the one below it did
; (3F: the sky, 4F: the sea, 5F: the lamp)
DEF MIRROR_ANGLE_SKY  EQU 2
DEF MIRROR_ANGLE_SEA  EQU 1
DEF MIRROR_ANGLE_LAMP EQU 3

MirrorTurn:
; hScriptVar = the mirror (0 to 2); it turns one step. hScriptVar = its new angle; wMirrorLit is set.
	ld a, BANK(wMirrorAngles)
	call StackCallInWRAMBankA
	ldh a, [hScriptVar]
	ld e, a
	ld d, 0
	ld hl, wMirrorAngles
	add hl, de
	ld a, [hl]
	inc a
	and 3
	ld [hl], a
	ldh [hScriptVar], a
	; lit chain
	xor a
	ld [wMirrorLit], a
	ld hl, wMirrorAngles
	ld a, [hli]
	cp MIRROR_ANGLE_SKY
	ret nz
	ld a, [hli]
	cp MIRROR_ANGLE_SEA
	jr nz, .first
	ld a, [hl]
	cp MIRROR_ANGLE_LAMP
	jr nz, .second
	ld a, 2
	ld [wMirrorLit], a
	ret
.second
.first
	ld a, 1
	ld [wMirrorLit], a
	ret

MirrorLitState:
; hScriptVar = wMirrorLit
	ld a, BANK(wMirrorLit)
	call StackCallInWRAMBankA
	ld a, [wMirrorLit]
	ldh [hScriptVar], a
	ret

MirrorFloor3Far:
	advflagcheck ADVF_BEACON_LIT
	iftrue_jumptext MirrorHoldsText
	setval 0
	sjumpfwd MirrorCommon
MirrorFloor4Far:
	advflagcheck ADVF_BEACON_LIT
	iftrue_jumptext MirrorHoldsText
	setval 1
	sjumpfwd MirrorCommon
MirrorFloor5Far:
	advflagcheck ADVF_BEACON_LIT
	iftrue_jumptext MirrorHoldsText
	setval 2
MirrorCommon:
	callasm MirrorTurn
	ifequalfwd 1, .Sea
	ifequalfwd 2, .Sky
	ifequalfwd 3, .Lamp
	writetext MirrorCityText
	sjumpfwd .After
.Sea:
	writetext MirrorSeaText
	sjumpfwd .After
.Sky:
	writetext MirrorSkyText
	sjumpfwd .After
.Lamp:
	writetext MirrorLampText
.After:
	callasm MirrorLitState
	ifequalfwd 2, .Complete
	ifequalfwd 1, .Glows
	waitendtext
.Glows:
	promptbutton
	writetext MirrorGlowsText
	waitendtext
.Complete:
	promptbutton
	closetext
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_GOLD
	scene_flash 1
	pause 10
	scene_flash 2
	pause 10
	scene_pulse TINT_WHITE
	scene_end
	showtext MirrorBeaconText
	advflagset ADVF_BEACON_LIT
	advflagset ADVF_NOTE_BEACON
	advraise ADVC_SEA, 1
	end

LighthouseWindowFar:
; the top window of the lamp room: the hint by day, the sea's answer by night once the beacon burns
	advflagcheck ADVF_BEACON_ANSWER
	iftrue_jumptext WindowSeenText
	advflagcheck ADVF_BEACON_LIT
	iffalse_jumptext WindowSillText
	readvar VAR_TIMEOFDAY
	ifnotequal NITE, .Day
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_DARK
	pause 30
	scene_flash 1
	pause 25
	scene_flash 1
	pause 25
	scene_flash 1
	scene_end
	showtext WindowAnswerText
	advflagset ADVF_BEACON_ANSWER
	advflagset ADVF_NOTE_ANSWER
	advraise ADVC_SEA, 2
	end
.Day:
	jumptext WindowDayText

LookoutFar:
; the Cianwood lookout's telescope: the tide as it is now, and at night, once the beacon was answered, a shadow
	advflagcheck ADVF_TIDE_NOTED
	iftruefwd .Look
	advflagset ADVF_TIDE_NOTED
	advflagset ADVF_NOTE_TIDES
.Look:
	advflagcheck ADVF_BEACON_ANSWER
	iffalsefwd .Tide
	advflagcheck ADVF_SEA_SHADOW
	iftruefwd .Tide
	readvar VAR_TIMEOFDAY
	ifnotequal NITE, .Tide
	showtext LookoutShadowIntroText
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_BLUE
	pause 20
	scene_pulse TINT_DARK
	cry LUGIA
	scene_end
	showtext LookoutShadowText
	advflagset ADVF_SEA_SHADOW
	advflagset ADVF_NOTE_SHADOW
	advraise ADVC_SEA, 3
	end
.Tide:
; after the sealed hall, the shadow under the water tells the player what they chose
	advflagcheck ADVF_SEA_SHADOW
	iffalsefwd .Plain
	readvar VAR_TIMEOFDAY
	ifnotequal NITE, .Plain
	advflagcheck ADVF_HALL_DISTURBED
	iftrue_jumptext LookoutDisturbedText
	advflagcheck ADVF_HALL_LEFT
	iftrue_jumptext LookoutLeftText
	advflagcheck ADVF_HALL_LISTENED
	iftrue_jumptext LookoutListenedText
.Plain:
	callasm GetTide
	ifequalfwd TIDE_RISING, .Rising
	ifequalfwd TIDE_HIGH, .High
	ifequalfwd TIDE_FALLING, .Falling
	jumptext LookoutLowText
.Rising:
	jumptext LookoutRisingText
.High:
	jumptext LookoutHighText
.Falling:
	jumptext LookoutFallingText

MirrorCityText:
	text "The mirror turns"
	line "toward the city."
	done

MirrorSeaText:
	text "The mirror turns"
	line "toward the sea."
	done

MirrorSkyText:
	text "The mirror turns"
	line "toward the sky."
	done

MirrorLampText:
	text "The mirror turns"
	line "toward the lamp."
	done

MirrorGlowsText:
	text "It catches a"
	line "thread of light"
	cont "and glows."
	done

MirrorHoldsText:
	text "The mirror holds"
	line "the light, steady."
	done

MirrorBeaconText:
	text "Light climbs from"
	line "mirror to mirror."
	cont "Far above, the"
	cont "lamp swings, and a"
	cont "beam goes out"
	cont "over the sea."
	done

WindowSillText:
	text "The sea, wide and"
	line "grey. A note is"
	cont "scratched on the"
	cont "sill: Sky first,"
	cont "then the sea, then"
	cont "up to the lamp."
	done

WindowDayText:
	text "The beam turns, a"
	line "pale line in the"
	cont "daylight. Nothing"
	cont "answers it. Not"
	cont "now."
	done

WindowAnswerText:
	text "Far out beyond the"
	line "harbor, three"
	cont "small lights"
	cont "answer the beam."
	done

WindowSeenText:
	text "The sea is dark."
	line "The beam turns."
	done

LookoutLowText:
	text "Low tide. Dark"
	line "rocks stand out of"
	cont "the water, and the"
	cont "bright sandbars"
	cont "show."
	done

LookoutRisingText:
	text "The tide is"
	line "rising. The"
	cont "sandbars are going"
	cont "under."
	done

LookoutHighText:
	text "High tide. The sea"
	line "is full and quiet."
	done

LookoutFallingText:
	text "The tide is going"
	line "out. The currents"
	cont "tug at the"
	cont "moorings."
	done

LookoutShadowIntroText:
	text "At night the tele-"
	line "scope shows only"
	cont "black water."
	done

LookoutShadowText:
	text "Under the water, a"
	line "long shadow, not a"
	cont "ship, moves with"
	cont "the tide."

	para "A sound like a far"
	line "song reaches you."
	done

LookoutDisturbedText:
	text "Under the dark"
	line "water there's no"
	cont "shadow tonight."
	cont "The sea feels"
	cont "emptier, and a"
	cont "little lighter."
	done

LookoutLeftText:
	text "Under the water,"
	line "the long shadow"
	cont "lies still."
	cont "Whatever it is,"
	cont "it's sleeping."
	done

LookoutListenedText:
	text "A far song reaches"
	line "you again, slow,"
	cont "in time with the"
	cont "tide."
	done

