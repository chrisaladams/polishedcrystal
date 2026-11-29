; Secrets of Alph, part 2 (The Awakening of Johto): glyph records elsewhere in Johto.
; Letters are scratched where people once stood a long time: each record is one person's account of what the Unown are,
; and no two agree. Reading one needs the first glyph (the Ruins' entrance chamber) and sometimes a condition of the hour or
; the place. After three, Prof. Hale compares them with the player and asks for a reading (recorded as a Field Note).
; Map-local scripts reach these through a one-line farsjump.

MACRO glyph_record_show
; \1 the record's flag, \2 its Field Note, \3 its text: the letters rise from the stone
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_PURPLE
	showemote EMOTE_SPARKLE_PURPLE, PLAYER, 15
	scene_flash 1
	scene_restore
	showtext \3
	scene_end
	advflagset \1
	advflagset \2
	callasm CountGlyphRecords
ENDM

CountGlyphRecords:
; Raise ADVC_ALPH_RECORDS to the number of records read.
	xor a
	ldh [hScriptVar], a
	ld de, ADVF_REC_SPROUT
	ld a, NUM_GLYPH_RECORDS
.loop
	push af
	push de
	ld b, CHECK_FLAG
	call AdventureFlagAction
	pop de
	jr z, .no
	ldh a, [hScriptVar]
	inc a
	ldh [hScriptVar], a
.no
	inc de
	pop af
	dec a
	jr nz, .loop
	; the sixth record (the Whirl Islands' tide cave) has a flag of its own
	ld de, ADVF_REC_WHIRL
	ld b, CHECK_FLAG
	call AdventureFlagAction
	jr z, .whirl_no
	ldh a, [hScriptVar]
	inc a
	ldh [hScriptVar], a
.whirl_no
	ldh a, [hScriptVar]
	ld b, a
	ld c, ADVC_ALPH_RECORDS
	jmp RaiseAdventureCounter

GlyphRecordSproutFar:
	advflagcheck ADVF_REC_SPROUT
	iftrue_jumptext GlyphRecordSeenText
	advflagcheck ADVF_GLYPH_SEEN
	iffalse_jumptext GlyphRecordPlainText
	readvar VAR_TIMEOFDAY
	ifnotequal NITE, .Faint
	glyph_record_show ADVF_REC_SPROUT, ADVF_NOTE_REC_SPROUT, GlyphRecordSproutText
	end
.Faint:
	jumptext GlyphRecordFaintText

GlyphRecordBurnedFar:
	advflagcheck ADVF_REC_BURNED
	iftrue_jumptext GlyphRecordSeenText
	advflagcheck ADVF_GLYPH_SEEN
	iffalse_jumptext GlyphRecordPlainText
	glyph_record_show ADVF_REC_BURNED, ADVF_NOTE_REC_BURNED, GlyphRecordBurnedText
	end

GlyphRecordWellFar:
	advflagcheck ADVF_REC_WELL
	iftrue_jumptext GlyphRecordSeenText
	advflagcheck ADVF_GLYPH_SEEN
	iffalse_jumptext GlyphRecordPlainText
	advflagcheck ADVF_WELL_ECHO
	iffalse_jumptext GlyphRecordFaintText
	glyph_record_show ADVF_REC_WELL, ADVF_NOTE_REC_WELL, GlyphRecordWellText
	end

GlyphRecordUnionFar:
	advflagcheck ADVF_REC_UNION
	iftrue_jumptext GlyphRecordSeenText
	advflagcheck ADVF_GLYPH_SEEN
	iffalse_jumptext GlyphRecordPlainText
	glyph_record_show ADVF_REC_UNION, ADVF_NOTE_REC_UNION, GlyphRecordUnionText
	end

GlyphRecordIlexFar:
	advflagcheck ADVF_REC_ILEX
	iftrue_jumptext GlyphRecordSeenText
	advflagcheck ADVF_GLYPH_SEEN
	iffalse_jumptext GlyphRecordPlainText
	readvar VAR_TIMEOFDAY
	ifnotequal MORN, .Faint
	glyph_record_show ADVF_REC_ILEX, ADVF_NOTE_REC_ILEX, GlyphRecordIlexText
	end
.Faint:
	jumptext GlyphRecordFaintText

AlphHaleRecordsFar:
; Hale compares the records and asks for a reading (reached from AlphHaleScriptFar with text open)
.Ask:
	writetext AlphHaleRecordsText
	promptbutton
	loadmenu .Menu
	verticalmenu
	closewindow
	ifequal 0, .Ask ; B repeats the question: the reading is a choice, not a default
	ifequalfwd 1, .Message
	ifequalfwd 2, .Place
	advflagset ADVF_INTERP_MEMORY
	writetext AlphHaleMemoryText
	sjumpfwd .Done
.Message:
	advflagset ADVF_INTERP_MESSAGE
	writetext AlphHaleMessageText
	sjumpfwd .Done
.Place:
	advflagset ADVF_INTERP_PLACE
	writetext AlphHalePlaceText
.Done:
	waitbutton
	closetext
	advflagset ADVF_ALPH_INTERP
	advflagset ADVF_NOTE_ALPH_READING
	advraise ADVC_ALPH, 4
	end

.Menu:
	db MENU_BACKUP_TILES
	menu_coords 0, 0, 13, 7
	dw .Choices
	db 1
.Choices:
	db STATICMENU_CURSOR
	db 3
	db "A message@"
	db "A place@"
	db "A memory@"

GlyphRecordWhirlFar:
	advflagcheck ADVF_REC_WHIRL
	iftrue_jumptext GlyphRecordSeenText
	advflagcheck ADVF_GLYPH_SEEN
	iffalse_jumptext GlyphRecordPlainText
	glyph_record_show ADVF_REC_WHIRL, ADVF_NOTE_REC_WHIRL, GlyphRecordWhirlText
	end

GlyphRecordWhirlText:
	text "Salt-crusted"
	line "scratches by the"
	cont "water lift off the"
	cont "rock as letters."
	cont "They drip like the"
	cont "tide."
	para "A sailor: We are"
	line "the current. We"
	cont "carry what is"
	cont "dropped far from"
	cont "where it began."
	done

GlyphRecordPlainText:
	text "Scratches in the"
	line "stone. Old, and"
	cont "meaningless."
	done

GlyphRecordFaintText:
	text "Scratches in the"
	line "stone. They almost"
	cont "look like letters,"
	cont "but not right now."
	done

GlyphRecordSeenText:
	text "The letters lie"
	line "quiet in the"
	cont "stone."
	done

GlyphRecordSproutText:
	text "In the dark,"
	line "scratches near the"
	cont "bell rope begin to"
	cont "glow. Letters peel"
	cont "off the wall with"
	cont "a faint chime."
	para "A tower keeper: We"
	line "are the quiet"
	cont "between two bell"
	cont "strokes."
	done

GlyphRecordBurnedText:
	text "Scorch marks on"
	line "the wall rearrange"
	cont "themselves into"
	cont "letters, glowing"
	cont "like embers."
	para "A watcher in the"
	line "fire: We are what"
	cont "is left when a"
	cont "thing is burned."
	done

GlyphRecordWellText:
	text "Scratches near the"
	line "water drift up as"
	cont "letters. Their"
	cont "glow comes back a"
	cont "moment late, like"
	cont "an echo."
	para "A digger: We are"
	line "the echo. We come"
	cont "back after the"
	cont "sound is gone."
	done

GlyphRecordUnionText:
	text "The scratches in"
	line "the cave wall"
	cont "slide apart into"
	cont "letters and line"
	cont "up like a path."
	para "A traveler: We are"
	line "a road between two"
	cont "places that never"
	cont "meet."
	done

GlyphRecordIlexText:
	text "Dawn light catches"
	line "the scratches, and"
	cont "they lift into the"
	cont "air as green and"
	cont "gold letters."
	para "A forest keeper:"
	line "We are the names"
	cont "the forest has for"
	cont "its own things."
	done

AlphHaleRecordsText:
	text "Prof. Hale: You've"
	line "been reading the"
	cont "records! So have"
	cont "I, in your notes."
	para "Look: a quiet, a"
	line "remnant, an echo,"
	cont "a road, a name."
	cont "Many voices, all"
	cont "different, and"
	cont "none of them"
	cont "wrong!"
	para "So which reading"
	line "do you trust?"
	done

AlphHaleMessageText:
	text "Prof. Hale: A"
	line "message! Then who"
	cont "is it for?"
	para "I'll write it on"
	line "the wall, along"
	cont "with the question."
	done

AlphHalePlaceText:
	text "Prof. Hale: A"
	line "place! Then where?"
	para "I'll write it on"
	line "the wall, next to"
	cont "the road and the"
	cont "echo."
	done

AlphHaleMemoryText:
	text "Prof. Hale: A"
	line "memory! Whose?"
	para "I'll write it on"
	line "the wall. We'll"
	cont "find out, or we"
	cont "won't. Either way,"
	cont "marvelous!"
	done
