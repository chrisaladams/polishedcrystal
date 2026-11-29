; The Three Beasts: where Entei runs to and where the storm line ends (The Awakening of Johto, section 6.D). The two chains are made by
; reading the beasts' tracks (the Field Book's Tracks, engine/events/presence.asm) on four different maps, one after another: Entei's at any time,
; Raikou's only in a thunderstorm. Both end in the Burned Tower, where the beasts were made. No battle, no meeting: a place, and what it shows.

DEF BEAST_CHAIN_LENGTH EQU 4

EnteiEndFar:
; the warm ash on the Burned Tower's first floor (a read at (4, 0), from (4, 1)): when Entei's chain is complete it opens onto
; the Ember Hollow (data/events/ember_hollow.asm), Entei's own place
	advflagcheck ADVF_ENTEI_END
	iftruefwd .Again
	advatleast ADVC_TRAIL_ENTEI, BEAST_CHAIN_LENGTH
	iffalse_jumptext AshPlainText
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_RED
	pause 20
	earthquake 20
	scene_pulse TINT_GOLD
	scene_end
	showtext EnteiEndText
	advflagset ADVF_ENTEI_END
	advflagset ADVF_NOTE_ENTEI_END
	sjumpfwd .Go
.Again:
	opentext
	writetext EnteiEndSeenText
	yesorno
	iffalse_endtext
	closetext
.Go:
	warp EMBER_HOLLOW, 6, 3
	end

RaikouEndFar:
; the stone of the Burned Tower's lower hall (a read at (8, 2), from (8, 3)): when the storm line is complete it cracks open onto
; the Storm Hollow (data/events/storm_hollow.asm), Raikou's own place
	advflagcheck ADVF_RAIKOU_END
	iftruefwd .Again
	advatleast ADVC_LEDGER_RAIKOU, BEAST_CHAIN_LENGTH
	iffalse_jumptext GlassPlainText
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_DARK
	pause 15
	scene_flash 2
	pause 12
	scene_flash 2
	scene_pulse TINT_PURPLE
	earthquake 20
	scene_end
	showtext RaikouEndText
	advflagset ADVF_RAIKOU_END
	advflagset ADVF_NOTE_RAIKOU_END
	sjumpfwd .Go
.Again:
	opentext
	writetext RaikouEndSeenText
	yesorno
	iffalse_endtext
	closetext
.Go:
	warp STORM_HOLLOW, 7, 13
	end

AshPlainText:
	text "Old ash, grey and"
	line "cold. A mark in it"
	cont "might be a paw."
	done

EnteiEndSeenText:
	text "The ash is warm,"
	line "and the steps"
	cont "beneath it glow."
	para "Go down?"
	done

EnteiEndText:
	text "The warm ash"
	line "shivers. Then it"
	cont "slides apart like"
	cont "a door, and hot"
	cont "air rushes up!"
	para "Steps lead down"
	line "into red light,"
	cont "and Entei's tracks"
	cont "go that way."
	done

GlassPlainText:
	text "The wall's stone"
	line "is black and"
	cont "smooth in places."
	done

RaikouEndSeenText:
	text "The glass in the"
	line "stone is cracked"
	cont "open, and wind and"
	cont "rain blow through"
	cont "the gap."
	para "Climb through?"
	done

RaikouEndText:
	text "Glass lines in the"
	line "stone run like a"
	cont "map: every strike"
	cont "you followed,"
	cont "meeting here."
	para "The stone gives a"
	line "thunderclap and"
	cont "splits. Wind and"
	cont "rain pour through"
	cont "the crack, and the"
	cont "map points through"
	cont "it."
	done
