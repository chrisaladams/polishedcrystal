; Echoes of the Forest, episode 2: The Fire Night, redesigned (The Awakening of Johto; data/events/echoes_fire.asm, docs/celebi-design.md).
; The Bell Tower's hall on the night it burned: three people to get to the stairs, and a fire that closes in after each. A separate map, so the
; present is never touched; saving is off here (the slip registry). The old three-viewpoints version (BurnedTowerPast) stays in the ROM, unused,
; until you agree to retire it.

FireTowerPast_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, FireTowerPastObjects

	def_warp_events

	def_coord_events

	def_bg_events

	def_object_events
	object_event  4, 12, SPRITE_YOUNGSTER, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, PAL_NPC_RED, OBJECTTYPE_SCRIPT, 0, FireRescueBoyScript, -1
	object_event 12, 12, SPRITE_SAGE, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, PAL_NPC_GRAY, OBJECTTYPE_SCRIPT, 0, FireRescueSageScript, -1
	object_event  8,  9, SPRITE_ACE_TRAINER_M, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, FireRescueTrainerScript, -1
	object_event  4, 14, SPRITE_CELEBI, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, FireRescueCelebiScript, -1
	object_event 3, 3, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_COMMAND, jumptext, FireRescueFireText, -1
	object_event 12, 3, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_COMMAND, jumptext, FireRescueFireText, -1
	object_event 8, 5, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_COMMAND, jumptext, FireRescueFireText, -1
	object_event 5, 9, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_COMMAND, jumptext, FireRescueFireText, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	object_event 11, 9, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_COMMAND, jumptext, FireRescueFireText, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	object_event 8, 7, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_COMMAND, jumptext, FireRescueFireText, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	object_event  8, 10, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, ENTEI, -1, PAL_MON_RED, OBJECTTYPE_COMMAND, end, NULL, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_5
	object_event  8, 10, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, RAIKOU, -1, PAL_MON_YELLOW_BROWN, OBJECTTYPE_COMMAND, end, NULL, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_6
	object_event  8, 10, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, SUICUNE, -1, PAL_MON_AZURE, OBJECTTYPE_COMMAND, end, NULL, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_7

FireTowerPastObjects:
; the flames that have spread stay spread; the three shapes only come in the scene
	disappear 8
	disappear 9
	disappear 10
	disappear 11
	disappear 12
	disappear 13
	advflagcheck ADVF_ECHO2_BOY
	iffalsefwd .NoBoy
	disappear 1
	appear 8
.NoBoy:
	advflagcheck ADVF_ECHO2_SAGE
	iffalsefwd .NoSage
	disappear 2
	appear 9
.NoSage:
	advflagcheck ADVF_ECHO2_TRAINER
	iffalsefwd .NoTrainer
	disappear 3
	appear 10
.NoTrainer:
	endcallback

FireRescueBoyScript:
	farsjump FireRescueBoyFar

FireRescueSageScript:
	farsjump FireRescueSageFar

FireRescueTrainerScript:
	farsjump FireRescueTrainerFar

FireRescueCelebiScript:
	opentext
	cry CELEBI
	writetext FireRescueCelebiHomeText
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

FireRescueFireText:
	text "Fire. Far too hot"
	line "to go near."
	done

FireRescueCelebiHomeText:
	text "Celebi chirps, a"
	line "small green sound"
	cont "in the smoke."

	para "Go home?"
	done
