; Echoes of the Forest, episode 4: The First Scale (The Awakening of Johto). Celebi carries the player to the Dragon's Den lake on the night the
; Dragon Clan's first young master answered the water (data/events/echoes_scale.asm; docs/celebi-design.md). A separate map: the present is
; never touched; saving is off here (the slip registry); a reset puts the player back at the last present save.

DragonsDenPast_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, DragonsDenPastObjects

	def_warp_events

	def_coord_events

	def_bg_events

	def_object_events
	object_event  6, 14, SPRITE_ELDER, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, DragonsDenPastElderScript, -1
	object_event  9, 10, SPRITE_CLAIR, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, PAL_NPC_RED, OBJECTTYPE_SCRIPT, 0, DragonsDenPastRinScript, -1
	object_event  8, 17, SPRITE_CELEBI, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, DragonsDenPastCelebiScript, -1
	object_event 10, 11, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, DRATINI, -1, PAL_MON_BLUE, OBJECTTYPE_SCRIPT, PLAIN_FORM, DragonsDenPastDratiniScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	object_event  3,  3, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_COMMAND, end, NULL, -1
	object_event 16,  3, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_COMMAND, end, NULL, -1
	object_event  3, 13, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_COMMAND, end, NULL, -1
	object_event 16, 13, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_COMMAND, end, NULL, -1

	object_const_def
	const DRAGONSDENPAST_ELDER
	const DRAGONSDENPAST_RIN
	const DRAGONSDENPAST_CELEBI
	const DRAGONSDENPAST_DRATINI

DragonsDenPastObjects:
; the Dratini is there if the young master has already answered the water
	disappear DRAGONSDENPAST_DRATINI
	advflagcheck ADVF_ECHO4_DONE
	iffalsefwd .NoDratini
	appear DRAGONSDENPAST_DRATINI
.NoDratini:
	endcallback

DragonsDenPastElderScript:
	farsjump EchoScaleElderFar

DragonsDenPastRinScript:
	farsjump EchoScaleRinFar

DragonsDenPastDratiniScript:
	farsjump EchoScaleDratiniFar

DragonsDenPastCelebiScript:
	opentext
	cry CELEBI
	writetext DragonsDenPastCelebiText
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
	warp DRAGONS_DEN_B1F, 19, 21
	end

DragonsDenPastCelebiText:
	text "Celebi chirps, a"
	line "small green sound"
	cont "in the torchlight."

	para "Go home?"
	done
