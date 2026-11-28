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
	warp ILEX_FOREST_PAST, 10, 26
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
