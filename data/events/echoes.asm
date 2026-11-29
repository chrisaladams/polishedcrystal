; Echoes of the Forest (The Awakening of Johto): the way into the charcoal days and the present's answer.
; The episode itself is maps/IlexForestPast.asm. A slip has fixed rules (docs/slice2.md): a separate map set, an
; entry at one place under set conditions, an exit by Celebi on request, no saving while in it, and nothing carried
; back but what the player learned.

CheckInSlip::
; carry if the player is in a slip map. Clobbers a, b, c, hl.
	ld a, [wMapGroup]
	ld b, a
	ld a, [wMapNumber]
	ld c, a
	ld hl, SlipMaps
.loop
	ld a, [hli]
	cp -1
	jr z, .no
	cp b
	ld a, [hli]
	jr nz, .loop
	cp c
	jr nz, .loop
	scf
	ret
.no
	and a
	ret

SlipMaps:
	map_id ILEX_FOREST_PAST
	map_id SLOWPOKE_WELL_PAST
	map_id BURNED_TOWER_PAST
	map_id DRAGONS_DEN_PAST
	map_id ILEX_CLEARING_PAST
	map_id WELL_HILL_PAST
	map_id FIRE_TOWER_PAST
	db -1

EchoesShrineCheck:
; farscall from Ilex Forest's shrine (the plain shrine text): TRUE if the shrine's moss answers the feather.
; At first light, with the feather, and until the episode is done.
	advatleast ADVC_ECHOES, 3
	iftruefwd .NotNow
	advatleast ADVC_FEATHER, 1
	iffalsefwd .NotNow
	readvar VAR_TIMEOFDAY
	ifnotequal MORN, .NotNow
	opentext
	writetext EchoesShrineText
	yesorno
	iffalsefwd .Declined
	closetext
	advflagset ADVF_ECHO1_ENTERED
	advraise ADVC_ECHOES, 1
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_GREEN
	showemote EMOTE_SPARKLE_GREEN, PLAYER, 20
	cry CELEBI
	scene_tint TINT_WHITE
	playsound SFX_WARP_TO
	special Special_FadeBlackQuickly
	special Special_ReloadSpritesNoPalettes
	scene_end
	warp ILEX_CLEARING_PAST, 9, 15
	setval TRUE
	end
.Declined:
	closetext
	setval TRUE
	end
.NotNow:
	setval FALSE
	end

EchoesPresentBellFar:
	advatleast ADVC_ECHOES, 2
	iffalse_jumptext EchoesMossText
	advflagcheck ADVF_ECHO1_PRESENT
	iftrue_jumptext EchoesBellSeenText
	showtext EchoesBellNowText
	advflagset ADVF_ECHO1_PRESENT
	advflagset ADVF_NOTE_ECHO1_NOW
	advraise ADVC_ECHOES, 3
	end

EchoesShrineText:
	text "The moss on the"
	line "shrine glows dimly"
	cont "in first light and"
	cont "the feather in"
	cont "your pocket warms."

	para "Something here is"
	line "listening. Hold"
	cont "still?"
	done

EchoesMossText:
	text "Moss on a bark-"
	line "worn trunk."
	done

EchoesBellNowText:
	text "A bronze bell is"
	line "hung low on the"
	cont "trunk, gone grey."
	cont "Its clapper is"
	cont "wrapped in old"
	cont "cloth."

	para "No one remembers"
	line "who tied it, and"
	cont "no one has untied"
	cont "it."
	done

EchoesBellSeenText:
	text "The bell, silent"
	line "in its old cloth."
	done

SlipNoSaveText:
	text "The air here won't"
	line "hold a memory."
	cont "You can't save now."
	done

WellPastEntryFar:
; the water's edge in the Slowpoke Well's lowest chamber (bg event): the plain water, or the slip into the days of the digging.
; The echo must have been heard, the feather held, and it must be night; until the episode is learned.
	advatleast ADVC_ECHO_WELL, 2
	iffalsefwd .Open
	advflagcheck ADVF_ECHO3_PRESENT
	iftruefwd .Revisit
	showtext WellLipNowText
	advflagset ADVF_ECHO3_PRESENT
	advflagset ADVF_NOTE_ECHO3_NOW
	advraise ADVC_ECHO_WELL, 3
	reward_point REWARD_ECHO3_WATER
	end
.Revisit:
	showtext WellLipSeenText
	reward_point REWARD_ECHO3_WATER
	end
.Open:
	advflagcheck ADVF_WELL_ECHO
	iffalse_jumptext WellWaterText
	advatleast ADVC_FEATHER, 1
	iffalse_jumptext WellWaterText
	readvar VAR_TIMEOFDAY
	ifnotequal NITE, .Plain
	opentext
	writetext WellPastOfferText
	yesorno
	iffalsefwd .Declined
	closetext
	advflagset ADVF_ECHO3_ENTERED
	advraise ADVC_ECHO_WELL, 1
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_BLUE
	showemote EMOTE_SPARKLE_GREEN, PLAYER, 20
	cry CELEBI
	scene_tint TINT_WHITE
	playsound SFX_WARP_TO
	special Special_FadeBlackQuickly
	special Special_ReloadSpritesNoPalettes
	scene_end
	warp WELL_HILL_PAST, 8, 17
	end
.Declined:
	closetext
	end
.Plain:
	jumptext WellWaterText

WellWaterText:
	text "Black water. A"
	line "drip falls, and"
	cont "the dark answers"
	cont "late."
	done

WellPastOfferText:
	text "The water holds"
	line "the echo, and the"
	cont "feather in your"
	cont "pocket cools."

	para "Something below is"
	line "listening. Hold"
	cont "still?"
	done

WellLipNowText:
	text "The stone lip of"
	line "the water is worn"
	cont "smooth, as if by"
	cont "many hands."
	done

WellLipSeenText:
	text "The worn stone"
	line "lip, smooth as a"
	cont "bowl."
	done

FirePastEntryFar:
; the wall at the end of the Burned Tower's basement corridor (bg event): plain wall, or the slip into the fire night.
; The beasts must have been seen (a sighting, or released), the feather held, and it must be night; until the episode is learned.
	advatleast ADVC_ECHO_FIRE, 2
	iffalsefwd .Open
	advflagcheck ADVF_ECHO2_PRESENT
	iftruefwd .Revisit
	showtext FireLookNowText
	advflagset ADVF_ECHO2_PRESENT
	advflagset ADVF_NOTE_ECHO2_NOW
	advraise ADVC_ECHO_FIRE, 3
	reward_point REWARD_ECHO2_SHAPES
	end
.Revisit:
	showtext FireLookSeenText
	reward_point REWARD_ECHO2_SHAPES
	end
.Open:
	advatleast ADVC_FEATHER, 1
	iffalse_jumptext FireWallText
	advatleast ADVC_BEASTS, 1
	iftruefwd .Beasts
	checkevent EVENT_RELEASED_THE_BEASTS
	iffalse_jumptext FireWallText
.Beasts:
	readvar VAR_TIMEOFDAY
	ifnotequal NITE, .Plain
	opentext
	writetext FirePastOfferText
	yesorno
	iffalsefwd .Declined
	closetext
	advflagset ADVF_ECHO2_ENTERED
	advraise ADVC_ECHO_FIRE, 1
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_RED
	showemote EMOTE_SPARKLE_GREEN, PLAYER, 20
	cry CELEBI
	scene_tint TINT_WHITE
	playsound SFX_WARP_TO
	special Special_FadeBlackQuickly
	special Special_ReloadSpritesNoPalettes
	scene_end
	warp FIRE_TOWER_PAST, 8, 12
	end
.Declined:
	closetext
	end
.Plain:
	jumptext FireWallText

FireWallText:
	text "Scorched stone,"
	line "cold and black."
	done

FirePastOfferText:
	text "The scorched wall"
	line "is warm, and the"
	cont "feather in your"
	cont "pocket glows red."

	para "Something here"
	line "remembers a fire."
	cont "Hold still?"
	done

FireLookNowText:
	text "A scorched beam in"
	line "the wall. The burn"
	cont "climbs the stone,"
	cont "then bends toward"
	cont "the beam."
	done

FireLookSeenText:
	text "The scorched beam."
	line "The burn bends"
	cont "toward it."
	done
