; Field Notes: the Field Book's page of the player's own observations, and the Rainbow Feather.
; The table (data/events/field_notes.asm) lists every note: its adventure flag (the Field Notes range of
; constants/adventure_constants.asm) and its text. A note shows once its flag is set.

AdvAlbumFlag:
; As AdventureFlagAction (b = action, de = the flag), which lives in another bank.
	farjp AdventureFlagAction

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
	inc hl
	inc hl ; the text and the page
	push hl
	push bc
	ld b, CHECK_FLAG
	call AdvAlbumFlag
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

FieldNotesLocate:
; c = an ordinal among the known notes. Returns the note's entry in hl and its page in a (nc), or carry if
; there is no such note. Clobbers b, c, de.
	ld hl, FieldNotesTable
.loop
	ld a, [hli]
	ld e, a
	ld a, [hli]
	ld d, a
	cp -1
	jr z, .none
	push hl
	push bc
	ld b, CHECK_FLAG
	call AdvAlbumFlag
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
	inc hl
	jr .loop
.found
	dec hl
	dec hl ; the entry
	push hl
	ld de, 4
	add hl, de
	ld a, [hl] ; its page
	pop hl
	and a ; nc
	ret
.none
	scf
	ret

AdvAlbumRemember:
; a = a note's page, de = its text: kept for FieldNotesHeader and FieldNotesNoteText.
	ld b, a
	ld a, BANK(wAdvAlbumPage)
	call StackCallInWRAMBankA
	ld a, b
	ld [wAdvAlbumPage], a
	ld a, e
	ld [wAdvAlbumNote], a
	ld a, d
	ld [wAdvAlbumNote + 1], a
	ret

AdvAlbumRecall:
; a = the remembered page, de = the remembered note's text.
	ld a, BANK(wAdvAlbumPage)
	call StackCallInWRAMBankA
	ld a, [wAdvAlbumNote]
	ld e, a
	ld a, [wAdvAlbumNote + 1]
	ld d, a
	ld a, [wAdvAlbumPage]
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
; hScriptVar = 1 if this note is the first of its page (the page's header comes first), else 0.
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
	push bc
	call FieldNotesLocate
	pop bc
	jr c, .none
	ld b, a ; its page
	ld de, 2
	add hl, de ; its text
	ld a, BANK(FieldNotesTable)
	ld [wScriptTextBank], a
	ld a, [hli]
	ld [wScriptTextAddr], a
	ld e, a
	ld a, [hl]
	ld [wScriptTextAddr + 1], a
	ld d, a
	ld a, b
	push bc
	call AdvAlbumRemember
	pop bc
	ld a, c
	and a
	jr z, .opens ; the very first note opens its page
	dec c
	push bc
	call FieldNotesLocate
	pop bc
	cp b
	jr z, .same
.opens
	ld a, 1
	jr .out
.same
	xor a
.out
	ldh [hScriptVar], a
	ret
.none
	xor a
	ldh [hScriptVar], a
	ret

FieldNotesNextPage::
; Moves the cursor so that the next note shown is the first one of the next page (the first page again after
; the last).
	call GetFieldNotesCursor
	ld c, a
	push bc
	call FieldNotesLocate
	pop bc
	jr c, .restart
	ld b, a ; this page
.step
	inc c
	push bc
	call FieldNotesLocate
	pop bc
	jr c, .restart
	cp b
	jr z, .step
	dec c ; Next moves on to c
	ld b, c
	jmp SetFieldNotesCursor
.restart
	ld b, -1
	jmp SetFieldNotesCursor

FieldNotesHeader::
; Points the script's text at the header of the page of the note being read: the hint while the adventure is
; open, its conclusion once it is done.
	call AdvAlbumRecall
	ld l, a
	ld h, 0
	ld b, h
	ld c, l
	add hl, hl
	add hl, bc
	add hl, hl ; the page * 6
	ld de, AdvAlbumPages
	add hl, de
	ld a, [hli]
	ld e, a
	ld a, [hli]
	ld d, a ; the done flag
	push hl
	ld b, CHECK_FLAG
	call AdvAlbumFlag
	pop hl
	jr z, .open
	inc hl
	inc hl ; the conclusion
.open
	ld a, BANK(AdvAlbumPages)
	ld [wScriptTextBank], a
	ld a, [hli]
	ld [wScriptTextAddr], a
	ld a, [hl]
	ld [wScriptTextAddr + 1], a
	ret

AwakeningCount::
; (callasm) hScriptVar = how many of the Album's pages have been concluded (a page with no conclusion flag does not count). The Awakening's
; conclusion reads this to say how much the player has done, without asking for all of it.
	xor a
	ldh [hScriptVar], a
	ld hl, AdvAlbumPages
	ld c, NUM_ADVALBUM_PAGES
.loop
	push bc
	push hl
	ld a, [hli]
	ld e, a
	ld a, [hl]
	ld d, a ; the page's done flag
	cp $ff
	jr z, .skip ; -1: no conclusion for this page
	ld b, CHECK_FLAG
	call AdvAlbumFlag
	jr z, .skip
	ldh a, [hScriptVar]
	inc a
	ldh [hScriptVar], a
.skip
	pop hl
	ld bc, 6
	add hl, bc
	pop bc
	dec c
	jr nz, .loop
	ret

FieldNotesNoteText::
; Points the script's text back at the note being read.
	call AdvAlbumRecall
	ld a, BANK(FieldNotesTable)
	ld [wScriptTextBank], a
	ld a, e
	ld [wScriptTextAddr], a
	ld a, d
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
	jmp AdvAlbumFlag
