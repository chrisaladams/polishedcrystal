; Echoes of the Forest, episode 1: The Charcoal Seasons (The Awakening of Johto).
; Celebi carries the player to Ilex Forest in the days of its charcoal burners. A separate map, so the present is
; never touched; saving is off here (engine/events/echoes.asm); a reset puts the player back at the last present save.
; Three people remember one morning in three ways. Three things in the glade agree with only some of them. Celebi
; brings the player home whenever they ask. The present remembers (the bell at the shrine's foot).

IlexForestPast_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events

	def_coord_events

	def_bg_events
	bg_event  9, 24, BGEVENT_READ, IlexPastBellScript
	bg_event  3, 25, BGEVENT_READ, IlexPastKilnScript
	bg_event  7, 26, BGEVENT_READ, IlexPastAshScript

	def_object_events
	object_event 11, 25, SPRITE_ELDER, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, PAL_NPC_GREEN, OBJECTTYPE_SCRIPT, 0, IlexPastKeeperScript, -1
	object_event  8, 25, SPRITE_LASS, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, PAL_NPC_RED, OBJECTTYPE_SCRIPT, 0, IlexPastChildScript, -1
	object_event  4, 26, SPRITE_BLACK_BELT, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, IlexPastBurnerScript, -1
	object_event 10, 28, SPRITE_CELEBI, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, IlexPastCelebiScript, -1

	object_const_def
	const ILEXPAST_KEEPER
	const ILEXPAST_CHILD
	const ILEXPAST_BURNER
	const ILEXPAST_CELEBI

IlexPastKeeperScript:
	faceplayer
	opentext
	writetext IlexPastKeeperText
	waitbutton
	closetext
	advflagset ADVF_ECHO1_KEEPER
	sjumpfwd IlexPastCheckClues

IlexPastChildScript:
	faceplayer
	opentext
	writetext IlexPastChildText
	waitbutton
	closetext
	advflagset ADVF_ECHO1_CHILD
	sjumpfwd IlexPastCheckClues

IlexPastBurnerScript:
	faceplayer
	opentext
	writetext IlexPastBurnerText
	waitbutton
	closetext
	advflagset ADVF_ECHO1_BURNER
	sjumpfwd IlexPastCheckClues

IlexPastBellScript:
	showtext IlexPastBellText
	advflagset ADVF_ECHO1_BELL
	sjumpfwd IlexPastCheckClues

IlexPastKilnScript:
	showtext IlexPastKilnText
	advflagset ADVF_ECHO1_KILN
	sjumpfwd IlexPastCheckClues

IlexPastAshScript:
	showtext IlexPastAshText
	advflagset ADVF_ECHO1_ASH
	; fallthrough

IlexPastCheckClues:
	; everyone heard and everything seen: the accounts and the glade disagree, and the notes say so
	advflagcheck ADVF_ECHO1_KEEPER
	iffalsefwd .Done
	advflagcheck ADVF_ECHO1_CHILD
	iffalsefwd .Done
	advflagcheck ADVF_ECHO1_BURNER
	iffalsefwd .Done
	advflagset ADVF_NOTE_ECHO1_WITNESSES
	advflagcheck ADVF_ECHO1_BELL
	iffalsefwd .Done
	advflagcheck ADVF_ECHO1_KILN
	iffalsefwd .Done
	advflagcheck ADVF_ECHO1_ASH
	iffalsefwd .Done
	advflagset ADVF_NOTE_ECHO1_CLUES
	advraise ADVC_ECHOES, 2
.Done:
	end

IlexPastCelebiScript:
	opentext
	cry CELEBI
	writetext IlexPastCelebiText
	yesorno
	iffalse_endtext
	closetext
	scene_begin
	scene_tint TINT_WHITE
	showemote EMOTE_SPARKLE_GREEN, PLAYER, 20
	playsound SFX_WARP_TO
	special Special_FadeBlackQuickly
	special Special_ReloadSpritesNoPalettes
	scene_end
	warp ILEX_FOREST, 10, 25
	end

IlexPastKeeperText:
	text "Keeper: The bell"
	line "at the shrine"
	cont "rings when the"
	cont "forest says stop."
	cont "It rang that"
	cont "morning. We all"
	cont "stopped."

	para "Then smoke came up"
	line "from the kiln."
	done

IlexPastChildText:
	text "Child: I pulled"
	line "the bell rope! It"
	cont "rang in a funny,"
	cont "low note, and then"
	cont "it stopped."

	para "I didn't let go of"
	line "the rope. Not"
	cont "once."
	done

IlexPastBurnerText:
	text "Burner: The bell"
	line "never rang. I'd"
	cont "have heard it."

	para "The kiln caught by"
	line "itself. The wind"
	cont "took it."
	done

IlexPastBellText:
	text "A bronze bell is"
	line "hung at the"
	cont "shrine's foot. Its"
	cont "clapper is wrapped"
	cont "in new cloth."
	cont "Someone muffled"
	cont "it."
	done

IlexPastKilnText:
	text "The kiln stones"
	line "are cold. Its door"
	cont "is propped open"
	cont "with a stick, as"
	cont "if to give a fire"
	cont "air."
	done

IlexPastAshText:
	text "A line of ash runs"
	line "from the kiln to"
	cont "the shrine's foot."
	cont "Carried, not"
	cont "blown."
	done

IlexPastCelebiText:
	text "A small green"
	line "shape watches you."

	para "It seems ready to"
	line "take you home."
	cont "Go back?"
	done
