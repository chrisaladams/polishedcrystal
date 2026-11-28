; Field Notes: the Field Book's page of the player's own observations, and the Rainbow Feather.
; The table (data/events/field_notes.asm) lists every note: its adventure flag (the Field Notes range of
; constants/adventure_constants.asm) and its text. A note shows once its flag is set.

FieldNotesCount:
; b = the number of known notes. Clobbers a, c, de, hl.
	ld b, 0
	ld hl, FieldNotesTable
.loop
	ld a, [hli]
	ld e, a
	ld a, [hli]
	ld d, a
	cp -1 ; the end of the table (flag numbers are under 1,024)
	ret z
	inc hl
	inc hl ; the text
	push hl
	push bc
	ld b, CHECK_FLAG
	call AdventureFlagAction
	pop bc
	pop hl
	jr z, .loop
	inc b
	jr .loop

GetFieldNotesCursor:
	ld a, BANK(wFieldNotesCursor)
	call StackCallInWRAMBankA
	ld a, [wFieldNotesCursor]
	ret

SetFieldNotesCursor:
; b = the cursor
	ld a, BANK(wFieldNotesCursor)
	call StackCallInWRAMBankA
	ld a, b
	ld [wFieldNotesCursor], a
	ret

FieldNotesBegin::
; hScriptVar = the number of known notes; the cursor before the first.
	call FieldNotesCount
	ld a, b
	ldh [hScriptVar], a
	ld b, -1
	jr SetFieldNotesCursor

FieldNotesNext::
; Points the script's text at the next known note (from the first again after the last).
	call FieldNotesCount
	push bc
	call GetFieldNotesCursor
	pop bc
	inc a
	cp b
	jr c, .got
	xor a
.got
	ld c, a ; the ordinal to show
	push bc
	ld b, a
	call SetFieldNotesCursor
	pop bc
	ld hl, FieldNotesTable
.find
	ld a, [hli]
	ld e, a
	ld a, [hli]
	ld d, a
	cp -1
	ret z
	push hl
	push bc
	ld b, CHECK_FLAG
	call AdventureFlagAction
	pop bc
	pop hl
	jr z, .skip
	ld a, c
	and a
	jr z, .found
	dec c
.skip
	inc hl
	inc hl
	jr .find
.found
	ld a, BANK(FieldNotesTable)
	ld [wScriptTextBank], a
	ld a, [hli]
	ld [wScriptTextAddr], a
	ld a, [hl]
	ld [wScriptTextAddr + 1], a
	ret

FeatherMemo:
; Is this (map de, time of day c) what the feather was last held up in? Remembers it either way. z if the same.
; (WRAM bank 5: nothing else here.)
	ld a, BANK(wFeatherLastMap)
	call StackCallInWRAMBankA
	ld hl, wFeatherLastMap
	ld a, [hli]
	cp d
	jr nz, .changed
	ld a, [hli]
	cp e
	jr nz, .changed
	ld a, [hl]
	cp c
	ret z
.changed
	ld hl, wFeatherLastMap
	ld a, d
	ld [hli], a
	ld a, e
	ld [hli], a
	ld [hl], c
	or 1 ; nz
	ret

RainbowFeatherLook::
; hScriptVar = what the feather shows here and now (FEATHER_LOOK_*). It never points anywhere: it
; only says what kind of light this is, and nothing new if the light has not changed since the last look.
	ld a, [wTimeOfDay]
	ld c, a
	ld hl, wMapGroup
	ld a, [hli]
	ld d, a
	ld e, [hl] ; de = the map
	call FeatherMemo
	ld a, FEATHER_LOOK_SAME
	jr z, .done
	ld a, [wEnvironment]
	cp FIRST_INDOOR_ENV
	ld a, FEATHER_LOOK_INDOORS
	jr nc, .done
	ld a, [wCurWeather]
	cp OW_WEATHER_THUNDERSTORM
	ld a, FEATHER_LOOK_STORM
	jr z, .done
	ld a, [wCurWeather]
	cp OW_WEATHER_RAIN
	ld a, FEATHER_LOOK_RAIN
	jr z, .done
	assert MORN == 0 && DAY == 1 && NITE == 2
	ld a, c
	and a
	ld a, FEATHER_LOOK_MORNING
	jr z, .done
	dec c
	ld a, FEATHER_LOOK_DAY
	jr z, .done
	ld a, FEATHER_LOOK_NIGHT
.done
	ldh [hScriptVar], a
	cp FEATHER_LOOK_RAIN
	jr z, .rain
	cp FEATHER_LOOK_STORM
	ret nz
.rain
; the feather has been held up in the rain: the Tin Tower's dawn vigil can follow (data/events/vigil.asm)
	ld de, ADVF_FEATHER_RAIN
	ld b, SET_FLAG
	jmp AdventureFlagAction
