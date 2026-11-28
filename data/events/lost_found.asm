; Goldenrod, the lost and found (a local adventure of The Awakening of Johto). Things left behind go missing, each with one corner
; bitten off. Three places each show a piece; with all three the culprit is a Meowth, and it only ever took what was left behind.
; Independent of every other adventure.

LostStoreFar:
	advflagcheck ADVF_LOST_STORE
	iftrue_jumptext LostStoreSeenText
	showtext LostStoreText
	advflagset ADVF_LOST_STORE
	sjumpfwd LostCheck

LostUnderFar:
	advflagcheck ADVF_LOST_UNDER
	iftrue_jumptext LostUnderSeenText
	showtext LostUnderText
	advflagset ADVF_LOST_UNDER
	sjumpfwd LostCheck

LostStationFar:
; the trolley: a clue, and with the other two, the finding
	advflagcheck ADVF_LOST_SOLVED
	iffalsefwd .NotSolved
	advflagcheck ADVF_LOST_PAID
	iftrue_jumptext LostNestEmptyText
	sjumpfwd LostPay
.NotSolved:
	advflagcheck ADVF_LOST_STATION
	iftruefwd .Again
	showtext LostStationText
	advflagset ADVF_LOST_STATION
	sjumpfwd LostCheck
.Again:
	advatleast ADVC_GOLDENROD, 3
	iftruefwd LostFind
	jumptext LostStationSeenText

LostCheck:
; the three places seen: the notes and the stage
	advflagcheck ADVF_LOST_STORE
	iffalsefwd .Part
	advflagcheck ADVF_LOST_UNDER
	iffalsefwd .Part
	advflagcheck ADVF_LOST_STATION
	iffalsefwd .Part
	advflagset ADVF_NOTE_LOST_CLUES
	advraise ADVC_GOLDENROD, 3
	end
.Part:
	advraise ADVC_GOLDENROD, 1
	end

LostFind:
	showtext LostFindIntroText
	scene_begin
	cry MEOWTH
	showemote EMOTE_SPARKLE_GREEN, PLAYER, 15
	scene_pulse TINT_GOLD
	scene_end
	advflagset ADVF_LOST_SOLVED
	advflagset ADVF_NOTE_LOST_SOLVED
	advraise ADVC_GOLDENROD, 4
LostPay:
	opentext
	writetext LostFindText
	promptbutton
	verbosegiveitem SILK_SCARF, iffalse_endtext
	advflagset ADVF_LOST_PAID
	closetext
	end

LostStoreText:
	text "The lost and found"
	line "shelf: gloves,"
	cont "umbrellas, a red"
	cont "scarf. Each has a"
	cont "corner bitten off."

	para "Neatly."
	done

LostStoreSeenText:
	text "Gloves, scarves,"
	line "each missing a"
	cont "neat corner."
	done

LostUnderText:
	text "A heap of cloth by"
	line "the wall: scarves,"
	cont "all missing a"
	cont "corner. A trail of"
	cont "tiny paw prints"
	cont "leads off."
	done

LostUnderSeenText:
	text "The cloth heap and"
	line "the tiny prints."
	done

LostStationText:
	text "A luggage trolley."
	line "Under it, a nest"
	cont "of scarves and one"
	cont "very small shape,"
	cont "asleep."
	done

LostStationSeenText:
	text "Something small"
	line "sleeps in a nest"
	cont "of scarves."

	para "You'd like to know"
	line "where else it has"
	cont "been taking from."
	done

LostFindIntroText:
	text "A Meowth blinks at"
	line "you from the nest."

	para "The gloves, the"
	line "scarves, the lone"
	cont "umbrella: it took"
	cont "only what was left"
	cont "behind, and kept"
	cont "it warm."
	done

LostFindText:
	text "The nest holds one"
	line "scarf nobody"
	cont "claimed, soft"
	cont "and clean."

	para "You take it. The"
	line "Meowth lets you."
	done

LostNestEmptyText:
	text "The Meowth sleeps"
	line "in its nest."
	done
