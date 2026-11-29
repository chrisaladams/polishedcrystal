; Echoes of the Forest, episode 1: The Charcoal Seasons, redesigned (The Awakening of Johto; data/events/echoes_ilex.asm, docs/celebi-design.md).
; A day in the charcoal burners' camp a century ago. A separate map, so the present is never touched; saving is off here (the slip registry); a
; reset puts the player back at the last present save. The old three-clue version (IlexForestPast) stays in the ROM, unused, until you agree
; to retire it.

IlexClearingPast_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events

	def_coord_events

	def_bg_events
	bg_event  4, 12, BGEVENT_READ, IlexClearingClothScript
	bg_event 10,  3, BGEVENT_READ, IlexClearingBellScript

	def_object_events
	object_event 12, 13, SPRITE_ELDER, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, PAL_NPC_GREEN, OBJECTTYPE_SCRIPT, 0, IlexClearingKeeperScript, -1
	object_event  9, 10, SPRITE_LASS, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, PAL_NPC_RED, OBJECTTYPE_SCRIPT, 0, IlexClearingChildScript, -1
	object_event 14,  8, SPRITE_BLACK_BELT, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, IlexClearingBurnerScript, -1
	object_event  4,  7, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, IlexClearingWoodScript, -1
	object_event  6, 10, SPRITE_MON_ICON, SPRITEMOVEDATA_POKEMON, 0, FARFETCH_D, -1, PAL_MON_BROWN, OBJECTTYPE_SCRIPT, PLAIN_FORM, IlexClearingFarfetchdScript, -1
	object_event 15,  7, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, IlexClearingKilnScript, -1
	object_event  9, 17, SPRITE_CELEBI, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, IlexClearingCelebiScript, -1

IlexClearingKeeperScript:
	farsjump EchoIlexKeeperFar

IlexClearingChildScript:
	farsjump EchoIlexChildFar

IlexClearingBurnerScript:
	farsjump EchoIlexBurnerFar

IlexClearingWoodScript:
	farsjump EchoIlexWoodFar

IlexClearingFarfetchdScript:
	farsjump EchoIlexFarfetchdFar

IlexClearingKilnScript:
	farsjump EchoIlexKilnFar

IlexClearingClothScript:
	farsjump EchoIlexClothFar

IlexClearingBellScript:
	farsjump EchoIlexBellFar

IlexClearingCelebiScript:
	opentext
	cry CELEBI
	writetext IlexClearingCelebiText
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

IlexClearingCelebiText:
	text "Celebi chirps, a"
	line "small green sound"
	cont "in the dusk."

	para "Go home?"
	done
