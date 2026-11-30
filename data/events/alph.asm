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
	iftruefwd .Interpreted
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
.Interpreted:
; Hale remembers which reading the player chose; once the records are decoded and the Archive has answered he says what it meant
	advflagcheck ADVF_ARCHIVE_DONE
	iffalsefwd .BeforeArchive
	scall AlphHaleDoneTalk
	jumpthistext

	text "I put our reading"
	line "on the fossil"
	cont "computer. Have"
	cont "a look sometime."
	done
.BeforeArchive:
	advflagcheck ADVF_TABLE_SOLVED
	iftrue_jumpopenedtext AlphHaleArchiveWaitText
	advflagcheck ADVF_INTERP_MESSAGE
	iffalsefwd .NotMessage
	writetext AlphHaleAfterMessageText
	sjumpfwd .Invite
.NotMessage:
	advflagcheck ADVF_INTERP_PLACE
	iffalsefwd .NotPlace
	writetext AlphHaleAfterPlaceText
	sjumpfwd .Invite
.NotPlace:
	writetext AlphHaleAfterMemoryText
.Invite:
	promptbutton
	writetext AlphHaleAnnexOfferText
	yesorno
	iffalse_jumpopenedtext AlphHaleAnnexLaterText
	closetext
	warp RUINS_OF_ALPH_ANNEX, 5, 9
	end

AlphHaleDoneTalk:
; with the text window open: what the Archive meant, by the player's reading (also reached from the Archive itself)
	advflagcheck ADVF_INTERP_MESSAGE
	iftrue_jumpopenedtext AlphHaleArchiveDoneMessageText
	advflagcheck ADVF_INTERP_PLACE
	iftrue_jumpopenedtext AlphHaleArchiveDonePlaceText
	jumpopenedtext AlphHaleArchiveDoneMemoryText

AlphMollyDoneTalk:
	advflagcheck ADVF_INTERP_MESSAGE
	iftrue_jumpopenedtext AlphMollyArchiveDoneMessageText
	advflagcheck ADVF_INTERP_PLACE
	iftrue_jumpopenedtext AlphMollyArchiveDonePlaceText
	jumpopenedtext AlphMollyArchiveDoneMemoryText

AlphMollyEarlyScriptFar:
	faceplayer
	opentext
	advflagcheck ADVF_ALPH_INTERP
	iffalsefwd .NoReading
	advflagcheck ADVF_ARCHIVE_DONE
	iffalsefwd .BeforeArchive
	sjump AlphMollyDoneTalk
.BeforeArchive:
	advflagcheck ADVF_INTERP_MESSAGE
	iftrue_jumpopenedtext AlphMollyAfterMessageText
	advflagcheck ADVF_INTERP_PLACE
	iftrue_jumpopenedtext AlphMollyAfterPlaceText
	jumpopenedtext AlphMollyAfterMemoryText
.NoReading:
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
	line "the cables! I keep"
	cont "telling everyone"
	cont "that, and I keep"
	cont "tripping on them"
	cont "myself."
	para "I'm Hale. I study"
	line "the Unown, those"
	cont "letter-shaped"
	cont "#mon drifting"
	cont "around the ruins."
	cont "Elm wrote that you"
	cont "keep a journal."
	cont "Wonderful! A fresh"
	cont "pair of eyes."
	para "My daughter Molly"
	line "insists the ruins"
	cont "hum at night. I"
	cont "say, prove it!"
	cont "Stand outside"
	cont "after dark and"
	cont "listen. Then tell"
	cont "me what you hear."
	para "And if you ever"
	line "see writing"
	cont "scratched into a"
	cont "wall (scratched,"
	cont "not carved!) come"
	cont "and tell me where."
	done

AlphHaleAgainText:
	text "Prof. Hale: The"
	line "hum is faint, and"
	cont "only at night."
	cont "Wall writing is"
	cont "rarer. Try the"
	cont "chambers, maybe?"
	para "And watch the"
	line "cables!"
	done

AlphHaleHumText:
	text "Prof. Hale: You"
	line "heard it too?! And"
	cont "it got louder when"
	cont "you stood still?"
	para "Molly has been"
	line "saying that for"
	cont "weeks! I owe her"
	cont "an apology and a"
	cont "measurement."
	para "Now, about that"
	line "writing…"
	done

AlphHaleGlyphText:
	text "Prof. Hale:"
	line "Letters floating"
	cont "off the stone,"
	cont "holding still when"
	cont "you look at them?"
	cont "Fascinating!"
	para "I won't tell you"
	line "what they say,"
	cont "because I honestly"
	cont "don't know."
	para "Write it down"
	line "exactly as you saw"
	cont "it. Someone else"
	cont "may know more."
	done

AlphMollyText:
	text "Molly: Papa says"
	line "the Unown are just"
	cont "letters."
	para "But I think they're"
	line "whispering! It's"
	cont "louder at night."
	cont "Honest!"
	done

AlphMollyHeardText:
	text "Molly: You heard"
	line "it?! Really?!"
	para "Papa never"
	line "believes me! Thank"
	cont "you, thank you!"
	done

AlphStonePlainText:
	text "A weathered stone,"
	line "warm from the sun."
	done

AlphHumSeenText:
	text "You listen again."
	line "The low, patient"
	cont "hum is still"
	cont "there."
	done

AlphHumLaterText:
	text "The stone is"
	line "silent in the"
	cont "daylight. Maybe at"
	cont "night?"
	done

AlphHumText:
	text "You stand beside"
	line "the stone and"
	cont "wait. It's very"
	cont "quiet."
	para "Then a low hum,"
	line "from no one place."
	cont "It gets louder"
	cont "when you stop"
	cont "moving."
	done

AlphWallPlainText:
	text "Old stone, cool"
	line "to the touch."
	done

AlphGlyphSeenText:
	text "The scratches look"
	line "like plain stone"
	cont "again. But you"
	cont "remember them."
	done

AlphGlyphText1:
	text "Faint scratches in"
	line "the wall. They"
	cont "almost look like"
	cont "letters."
	done

AlphGlyphText2:
	text "Letters lift off"
	line "the stone and hold"
	cont "still when you"
	cont "look straight at"
	cont "them!"
	para "You can't read"
	line "them. But you can"
	cont "remember them."
	done

AlphHaleAfterMessageText:
	text "Prof. Hale: A"
	line "message, you said."
	cont "I've started"
	cont "writing letters to"
	cont "nobody in"
	cont "particular, just"
	cont "in case someone is"
	cont "reading."
	para "Molly says that's"
	line "what I do all day"
	cont "anyway."
	done

AlphHaleAfterPlaceText:
	text "Prof. Hale: A"
	line "place, you said."
	cont "I've been marking"
	cont "where each record"
	cont "turned up. Do you"
	cont "know, they almost"
	cont "line up like a"
	cont "road!"
	para "Molly wants to"
	line "follow it. I said,"
	cont "after lunch."
	done

AlphHaleAfterMemoryText:
	text "Prof. Hale: A"
	line "memory, you said."
	cont "Whose, though?"
	cont "Molly says we"
	cont "should ask"
	cont "politely."
	para "I said I'd think"
	line "about how to ask"
	cont "an Unown anything"
	cont "politely."
	done

AlphMollyAfterMessageText:
	text "Molly: Papa says"
	line "the Unown are"
	cont "sending a message!"
	cont "I told him it's for"
	cont "me."
	para "He says it might"
	line "be for everyone. I"
	cont "said, me first."
	done

AlphMollyAfterPlaceText:
	text "Molly: Papa thinks"
	line "the Unown are"
	cont "pointing at a"
	cont "place! Can we go?"
	cont "I bet it's full of"
	cont "Unown!"
	para "He keeps saying"
	line "“after lunch.”"
	done

AlphMollyAfterMemoryText:
	text "Molly: A memory!"
	line "Mine are mostly"
	cont "about snacks."
	para "Do you think the"
	line "Unown remember"
	cont "snacks?"
	done

