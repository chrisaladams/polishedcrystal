; Secrets of Alph, part 1 (The Awakening of Johto): Prof. Hale and Molly before the Spell of the Unown, the
; ruins' hum at night, and the first glyph in the entrance chamber. Map-local scripts reach these through a
; one-line farsjump in their own maps.

AlphHaleScriptFar:
	faceplayer
	opentext
	advflagcheck ADVF_HALE_MET
	iftruefwd .Again
	writetext AlphHaleIntroText
	waitbutton
	closetext
	advflagset ADVF_HALE_MET
	advflagset ADVF_NOTE_HALE
	advraise ADVC_ALPH, 1
	end
.Again:
	advflagcheck ADVF_ALPH_INTERP
	iftruefwd .NotYet
	advatleast ADVC_ALPH_RECORDS, 3
	iftrue AlphHaleRecordsFar
.NotYet:
	advflagcheck ADVF_GLYPH_SEEN
	iftruefwd .Glyph
	advflagcheck ADVF_HUM_HEARD
	iftruefwd .Hum
	jumpopenedtext AlphHaleAgainText
.Hum:
	jumpopenedtext AlphHaleHumText
.Glyph:
	jumpopenedtext AlphHaleGlyphText

AlphMollyEarlyScriptFar:
	faceplayer
	opentext
	advflagcheck ADVF_HUM_HEARD
	iftruefwd .Heard
	jumpopenedtext AlphMollyText
.Heard:
	jumpopenedtext AlphMollyHeardText

AlphHumSpotScriptFar:
	advflagcheck ADVF_HALE_MET
	iffalse_jumptext AlphStonePlainText
	advflagcheck ADVF_HUM_HEARD
	iftrue_jumptext AlphHumSeenText
	readvar VAR_TIMEOFDAY
	ifnotequal NITE, .NotNow
	scene_begin
	musicfadeout MUSIC_NONE, 8
	showtext AlphHumText
	scene_pulse TINT_PURPLE
	showemote EMOTE_SPARKLE_PURPLE, PLAYER, 20
	scene_end
	advflagset ADVF_HUM_HEARD
	advflagset ADVF_NOTE_HUM
	advraise ADVC_ALPH, 2
	end
.NotNow:
	jumptext AlphHumLaterText

AlphGlyphWallScriptFar:
	advflagcheck ADVF_HALE_MET
	iffalse_jumptext AlphWallPlainText
	advflagcheck ADVF_GLYPH_SEEN
	iftrue_jumptext AlphGlyphSeenText
	; the scratches lift off the stone: the first glyph
	scene_begin
	musicfadeout MUSIC_NONE, 8
	showtext AlphGlyphText1
	scene_tint TINT_PURPLE
	showemote EMOTE_SPARKLE_PURPLE, PLAYER, 15
	earthquake 14
	scene_flash 1
	pause 10
	showemote EMOTE_SPARKLE_PURPLE, PLAYER, 15
	scene_restore
	showtext AlphGlyphText2
	scene_end
	advflagset ADVF_GLYPH_SEEN
	advflagset ADVF_NOTE_GLYPH
	advraise ADVC_ALPH, 3
	end

AlphHaleIntroText:
	text "Prof. Hale: Mind"
	line "the cables!"

	para "I'm Hale. I study"
	line "the Unown, the"
	cont "letters drifting"
	cont "in the ruins."

	para "Molly keeps me"
	line "honest. Elm wrote"
	cont "that you keep a"
	cont "journal. Good."

	para "Here is a thing I"
	line "can't explain: at"
	cont "night, the ruins"
	cont "hum. Stand outside"
	cont "and listen."

	para "And if you find"
	line "writing scratched"
	cont "into a wall, not"
	cont "carved, tell me"
	cont "where."
	done

AlphHaleAgainText:
	text "Prof. Hale: The"
	line "hum is faint, and"
	cont "only at night."

	para "Wall writing is"
	line "rarer. The"
	cont "chambers, perhaps."
	done

AlphHaleHumText:
	text "Prof. Hale: You"
	line "heard it too? And"
	cont "it rose when you"
	cont "stood still?"

	para "Molly has said so"
	line "for weeks. I"
	cont "owe her an apology"
	cont "and a measurement."

	para "Now the writing."
	done

AlphHaleGlyphText:
	text "Prof. Hale:"
	line "Letters, floating"
	cont "off stone, still"
	cont "when watched."

	para "I won't tell you"
	line "what they say."
	cont "I don't know."

	para "Write it down as"
	line "you saw it. Others"
	cont "may find more."
	done

AlphMollyText:
	text "Molly: Papa says"
	line "the Unown are"
	cont "letters."

	para "I think they're"
	line "whispering. It's"
	cont "louder at night."
	done

AlphMollyHeardText:
	text "Molly: You heard"
	line "it?! Really?!"

	para "Papa never"
	line "believes me. Thank"
	cont "you!"
	done

AlphStonePlainText:
	text "A weathered stone,"
	line "warm from the sun."
	done

AlphHumSeenText:
	text "You listen again."
	line "The hum is there,"
	cont "low and patient."
	done

AlphHumLaterText:
	text "The stone is"
	line "silent in the"
	cont "light. At night,"
	cont "maybe."
	done

AlphHumText:
	text "You stand beside"
	line "the stone. It is"
	cont "very quiet."

	para "Then a hum, low,"
	line "from no one place."
	cont "It rises when you"
	cont "stop moving."
	done

AlphWallPlainText:
	text "Old stone, cool"
	line "to the touch."
	done

AlphGlyphSeenText:
	text "The scratches are"
	line "plain stone again."
	cont "You remember how"
	cont "they looked."
	done

AlphGlyphText1:
	text "Faint scratches in"
	line "the wall, lines"
	cont "that seem almost"
	cont "like letters."
	done

AlphGlyphText2:
	text "Letters lift off"
	line "the stone, and"
	cont "hold still when"
	cont "you look straight"
	cont "at them."

	para "You can't read"
	line "them. You can"
	cont "remember them."
	done
