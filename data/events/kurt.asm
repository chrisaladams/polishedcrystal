; Kurt's season (Azalea) and the Slowpoke Well's late echo (The Awakening of Johto, slice 3).
; Kurt's oven fails. Two observations, in either order, tell what the oven needs; then it can be put right.
; Nothing here depends on the Rainbow Feather or on any other adventure.

KurtOvenFar:
; the oven in Kurt's workshop
	advflagcheck ADVF_KURT_FIXED
	iffalsefwd .NotFixed
	advflagcheck ADVF_KURT_PAID
	iffalsefwd .Pay
	farsjump KurtRingFar ; (data/events/ring.asm: the oven's usual line, or what Kurt makes of the old hearth in the forest)
.NotFixed:
	advflagcheck ADVF_KURT_OVEN
	iftruefwd .Seen
	showtext KurtOvenText
	advflagset ADVF_KURT_OVEN
	advflagset ADVF_NOTE_KURT_OVEN
	advraise ADVC_KURT, 1
	end
.Seen:
	advflagcheck ADVF_KURT_PIT
	iffalse_jumptext KurtOvenAgainText
	opentext
	writetext KurtOvenFixText
	yesorno
	iffalse_endtext
	closetext
	scene_begin
	scene_tint TINT_RED
	showemote EMOTE_SPARKLE_GREEN, PLAYER, 15
	playsound SFX_EMBER
	scene_pulse TINT_GOLD
	scene_flash 1
	scene_end
	advflagset ADVF_KURT_FIXED
	advflagset ADVF_NOTE_KURT_FIXED
	advraise ADVC_KURT, 3
.Pay:
	opentext
	writetext KurtOvenThanksText
	promptbutton
	verbosegiveitem CHARCOAL, iffalse_endtext
	advflagset ADVF_KURT_PAID
	closetext
	; the player was in the burners' camp (Echoes 1): the lesson is one they remember being shouted
	advatleast ADVC_ECHOES, 2
	iffalsefwd .NoCamp
	showtext KurtOvenCampText
.NoCamp:
	end

IlexPitFar:
; the charcoal pit between the Charcoal Master and his apprentice
	advflagcheck ADVF_KURT_PIT
	iffalsefwd .First
	advflagcheck ADVF_KURT_FIXED
	iffalse_jumptext IlexPitSeenText
	farsjump IlexPitSmokeFar ; (data/events/ring.asm: once the oven burns, the pit's smoke leans toward a gap in the trees)
.First:
	showtext IlexPitText
	advflagset ADVF_KURT_PIT
	advflagset ADVF_NOTE_KURT_AIR
	advraise ADVC_KURT, 2
	end

WellEchoFar:
; the lowest chamber of the Slowpoke Well: a drip, and the sound coming back late
	advflagcheck ADVF_WELL_ECHO
	iffalsefwd .Go
	end
.Go:
	scene_begin
	scene_tint TINT_BLUE
	playsound SFX_SURF
	pause 20
	scene_pulse TINT_BLUE
	scene_end
	showtext WellEchoText
	advflagset ADVF_WELL_ECHO
	advflagset ADVF_NOTE_WELL_ECHO
	end

KurtOvenText:
	text "Kurt's oven. The"
	line "flame burns pale"
	cont "and cold, and the"
	cont "charcoal in the"
	cont "grate is grey."
	para "The flue wheel is"
	line "turned shut and"
	cont "stuck."
	done

KurtOvenAgainText:
	text "The flue wheel is"
	line "stuck shut, and"
	cont "the flame stays"
	cont "cold."
	para "A fire needs"
	line "something. But"
	cont "what?"
	done

KurtOvenFixText:
	text "The flue wheel is"
	line "stuck, but a stick"
	cont "would hold it"
	cont "open, like the"
	cont "door of the pit in"
	cont "Ilex."
	para "Prop it open?"
	done

KurtOvenThanksText:
	text "The flame turns"
	line "gold and roars!"
	para "Kurt: Grr! Of"
	line "course! My old"
	cont "teachers in Ilex"
	cont "drilled that into"
	cont "me, and I forgot!"
	para "Don't tell anyone."
	line "Here, take this."
	cont "It came out of the"
	cont "first batch."
	done

KurtOvenFixedText:
	text "The oven roars,"
	line "gold and steady."
	done

IlexPitText:
	text "A charcoal pit."
	line "Its door is held"
	cont "open with a stick."
	para "The charcoal"
	line "inside is black"
	cont "and fine."
	done

IlexPitSeenText:
	text "The pit's door,"
	line "propped open."
	done

WellEchoText:
	text "A drip falls into"
	line "the dark water."
	para "The sound comes"
	line "back late, after"
	cont "it has stopped."
	done

KurtOvenCampText:
	text "You think of the"
	line "burner in the"
	cont "camp, shouting"
	cont "“Wider! No,"
	cont "wider!” at his"
	cont "kiln."
	para "Kurt's teachers"
	line "must have shouted"
	cont "the same thing."
	cont "It's a very old"
	cont "lesson."
	done
