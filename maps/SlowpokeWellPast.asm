; Echoes of the Forest, episode 3: The Well Before the Well (The Awakening of Johto).
; Celebi carries the player to the Slowpoke Well's days of digging. A separate map (saving is off here, see engine/events/echoes.asm).
; A keeper, a digger and a child each tell a third of why the well is a well; the shaft answers the player's pebble as the
; present's water does. Celebi brings the player home whenever they ask. The present's stone lip answers.

SlowpokeWellPast_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events

	def_coord_events

	def_bg_events
	bg_event  3,  4, BGEVENT_READ, WellPastShaftScript

	def_object_events
	object_event  3,  2, SPRITE_ELDER, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, WellPastKeeperScript, -1
	object_event  7,  4, SPRITE_BLACK_BELT, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, WellPastDiggerScript, -1
	object_event  5,  3, SPRITE_LASS, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_RED, OBJECTTYPE_SCRIPT, 0, WellPastChildScript, -1
	object_event  6,  6, SPRITE_CELEBI, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, WellPastCelebiScript, -1

WellPastKeeperScript:
	faceplayer
	showtext WellPastKeeperText
	advflagset ADVF_ECHO3_KEEPER
	sjumpfwd WellPastCheck

WellPastDiggerScript:
	faceplayer
	showtext WellPastDiggerText
	advflagset ADVF_ECHO3_DIGGER
	sjumpfwd WellPastCheck

WellPastChildScript:
	faceplayer
	showtext WellPastChildText
	advflagset ADVF_ECHO3_CHILD
	sjumpfwd WellPastCheck

WellPastShaftScript:
	opentext
	writetext WellPastShaftText
	waitbutton
	closetext
	scene_begin
	playsound SFX_SURF
	pause 25
	scene_pulse TINT_BLUE
	scene_end
	showtext WellPastShaftEchoText
	advflagset ADVF_ECHO3_SHAFT
	; fallthrough

WellPastCheck:
	; everyone heard and the shaft tried: the accounts agree on the water, and the notes say so
	advflagcheck ADVF_ECHO3_KEEPER
	iffalsefwd .Done
	advflagcheck ADVF_ECHO3_DIGGER
	iffalsefwd .Done
	advflagcheck ADVF_ECHO3_CHILD
	iffalsefwd .Done
	advflagset ADVF_NOTE_ECHO3_PEOPLE
	advflagcheck ADVF_ECHO3_SHAFT
	iffalsefwd .Done
	advflagset ADVF_NOTE_ECHO3_SHAFT
	advraise ADVC_ECHO_WELL, 2
.Done:
	end

WellPastCelebiScript:
	opentext
	cry CELEBI
	writetext WellPastCelebiText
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
	warp SLOWPOKE_WELL_B2F, 8, 11
	end

WellPastKeeperText:
	text "Keeper: The spring"
	line "failed three dry"
	cont "summers running."

	para "We would not leave"
	line "the glen. So we"
	cont "dug."
	done

WellPastDiggerText:
	text "Digger: Six"
	line "winters down"
	cont "through the stone."
	cont "A pebble dropped"
	cont "comes back late."
	cont "That is how I know"
	cont "the water is still"
	cont "there."
	done

WellPastChildText:
	text "Child: I leave"
	line "water at the lip"
	cont "each dusk. The"
	cont "slow pink ones"
	cont "come for it."

	para "They are not"
	line "afraid of the dark"
	cont "here."
	done

WellPastShaftText:
	text "A shaft, lined"
	line "with fitted stone,"
	cont "falls away into"
	cont "the dark. A pebble"
	cont "lies at its lip."

	para "Drop it?"
	done

WellPastShaftEchoText:
	text "The pebble falls."
	line "A long time later"
	cont "the sound comes"
	cont "back, small and"
	cont "clear."
	done

WellPastCelebiText:
	text "A small green"
	line "shape watches you."

	para "It seems ready to"
	line "take you home."
	cont "Go back?"
	done
