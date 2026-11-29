; Suicune's cove (The Awakening of Johto, the Three Beasts): Suicune's own place, behind the Lake of Rage. Once the water has cleared for the
; player (data/events/quiet_water.asm), at dawn the flat stones under it lead out to a hidden cove. Suicune stands on the still water. The
; verb is offering a drink: it drinks what is clean. No battle; if the player has nothing to offer, Suicune lets them stand near and
; nothing is lost. (Objects of maps/SuicuneCove.asm: Suicune.)

CoveSeeFar:
	advflagcheck ADVF_COVE_SEEN
	iftrue_jumptext CoveAgainText
	advflagset ADVF_COVE_SEEN
	advflagset ADVF_NOTE_COVE
	jumptext CoveSeeText

CoveSuicuneFar:
	advflagcheck ADVF_COVE_DONE
	iftrue_jumptext CoveSuicuneAfterText
	checkitem FRESH_WATER
	iffalse_jumptext CoveSuicuneNothingText
	opentext
	writetext CoveOfferText
	yesorno
	iffalse_endtext
	closetext
	takeitem FRESH_WATER
	scene_begin
	musicfadeout MUSIC_NONE, 16
	scene_tint TINT_BLUE
	pause 20
	showemote EMOTE_DROPS, LAST_TALKED, 20
	pokepic SUICUNE
	cry SUICUNE
	scene_pulse TINT_WHITE
	waitsfx
	pause 30
	closepokepic
	scene_pulse TINT_BLUE
	scene_end
	showtext CoveDrinkText
	advflagset ADVF_COVE_DONE
	advflagset ADVF_NOTE_COVE_DRINK
	reward_point REWARD_COVE_SUICUNE
	end

CoveSeeText:
	text "A hidden cove,"
	line "bright with early"
	cont "light. The water"
	cont "is so still it"
	cont "looks like glass."
	para "Something pale"
	line "blue is standing"
	cont "on it."
	done

CoveAgainText:
	text "The cove is still"
	line "and bright."
	done

CoveSuicuneNothingText:
	text "Suicune watches"
	line "you across the"
	cont "water. It isn't"
	cont "afraid."
	para "It looks at your"
	line "bag, and then at"
	cont "the water."
	cont "Something clean"
	cont "and cold to drink,"
	cont "maybe? You can"
	cont "always come back."
	done

CoveOfferText:
	text "Suicune looks at"
	line "your Fresh Water."
	para "Offer it?"
	done

CoveDrinkText:
	text "You set the Fresh"
	line "Water down at the"
	cont "water's edge."
	cont "Suicune steps"
	cont "closer and drinks."
	para "The water around"
	line "its paws goes"
	cont "clear and gold,"
	cont "and the whole cove"
	cont "shimmers, ripple"
	cont "after ripple,"
	cont "until the light"
	cont "climbs the trees."
	para "Suicune tilts its"
	line "head at you. Then"
	cont "it goes back to"
	cont "watching the"
	cont "water, calm and"
	cont "content."
	done

CoveSuicuneAfterText:
	text "Suicune is quiet"
	line "and content. The"
	cont "water around its"
	cont "paws still"
	cont "shimmers."
	done

