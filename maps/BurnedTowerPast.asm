; Echoes of the Forest, episode 2: The Fire Night (The Awakening of Johto).
; Celebi carries the player to the night the Burned Tower burned. A separate map (saving is off here, see engine/events/echoes.asm).
; Three people were there, and each saw a different fire: a sage (lightning), a boy (a lantern), a trainer (rain and three shapes).
; Standing with each one plays their view. The accounts are written to disagree, and the episode does not say which is true.
; Celebi brings the player home on request; the present's wall shows a burn that fits none of the three alone.

BurnedTowerPast_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events

	def_coord_events

	def_bg_events

	def_object_events
	object_event  4, 14, SPRITE_SAGE, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, PAL_NPC_GRAY, OBJECTTYPE_SCRIPT, 0, FirePastSageScript, -1
	object_event 12, 14, SPRITE_YOUNGSTER, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, PAL_NPC_RED, OBJECTTYPE_SCRIPT, 0, FirePastBoyScript, -1
	object_event  9, 12, SPRITE_ACE_TRAINER_M, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, FirePastTrainerScript, -1
	object_event 10, 15, SPRITE_CELEBI, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, FirePastCelebiScript, -1

FirePastSageScript:
	faceplayer
	showtext FirePastSageIntroText
	scene_begin
	scene_tint TINT_DARK
	pause 10
	scene_flash 3
	earthquake 25
	scene_pulse TINT_GOLD
	scene_end
	showtext FirePastSageText
	advflagset ADVF_ECHO2_SAGE
	advflagset ADVF_NOTE_ECHO2_SAGE
	sjumpfwd FirePastCheck

FirePastBoyScript:
	faceplayer
	showtext FirePastBoyIntroText
	scene_begin
	scene_tint TINT_RED
	pause 20
	scene_pulse TINT_RED
	scene_end
	showtext FirePastBoyText
	advflagset ADVF_ECHO2_BOY
	advflagset ADVF_NOTE_ECHO2_BOY
	sjumpfwd FirePastCheck

FirePastTrainerScript:
	faceplayer
	showtext FirePastTrainerIntroText
	scene_begin
	scene_tint TINT_BLUE
	playsound SFX_SURF
	pause 20
	scene_pulse TINT_BLUE
	cry RAIKOU
	scene_end
	showtext FirePastTrainerText
	advflagset ADVF_ECHO2_TRAINER
	advflagset ADVF_NOTE_ECHO2_TRAINER
	; fallthrough

FirePastCheck:
	; all three views heard: they disagree, and the notes keep all three
	advflagcheck ADVF_ECHO2_SAGE
	iffalsefwd .Done
	advflagcheck ADVF_ECHO2_BOY
	iffalsefwd .Done
	advflagcheck ADVF_ECHO2_TRAINER
	iffalsefwd .Done
	advraise ADVC_ECHO_FIRE, 2
.Done:
	end

FirePastCelebiScript:
	opentext
	cry CELEBI
	writetext FirePastCelebiText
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
	warp BURNED_TOWER_B1F, 11, 14
	end

FirePastSageIntroText:
	text "Sage: Stand with"
	line "me. This is what I"
	cont "saw from the"
	cont "highest hall."
	done

FirePastSageText:
	text "Lightning struck a"
	line "beam of the tower."

	para "The fire climbed"
	line "down from the"
	cont "roof."

	para "Sage: Heaven's"
	line "anger. Nothing"
	cont "else lights a roof"
	cont "so."
	done

FirePastBoyIntroText:
	text "Boy: I was just"
	line "a kid. Stand here"
	cont "and look."
	done

FirePastBoyText:
	text "A lantern, left by"
	line "a window, tips."

	para "The fire starts"
	line "low and climbs."

	para "Boy: Somebody left"
	line "it there. I think"
	cont "it was me."
	done

FirePastTrainerIntroText:
	text "Trainer: I was on"
	line "the road. Look as"
	cont "I did."
	done

FirePastTrainerText:
	text "The rain came down"
	line "and put it out."

	para "Then three shapes"
	line "rose from the ash"
	cont "and ran into the"
	cont "storm."

	para "Trainer: The fire"
	line "had a reason."
	done

FirePastCelebiText:
	text "A small green"
	line "shape watches you."

	para "It seems ready to"
	line "take you home."
	cont "Go back?"
	done
