; The Dragon Legacy: the Elders' Hall (The Awakening of Johto; data/events/legacy.asm, docs/story-arcs-design.md). Behind the Dragon Shrine: a torchlit hall
; with a lake and a wall of scales, where the Elders weigh whether Clair should take the Masters' seat.

EldersHall_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, EldersHallObjects

	def_warp_events

	def_coord_events
	coord_event  7, 19, SCENE_ALWAYS, EldersHallExitScript
	coord_event  8, 19, SCENE_ALWAYS, EldersHallExitScript

	def_bg_events

	def_object_events
	object_event  8,  3, SPRITE_ELDER, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, EldersHallElderScript, -1
	object_event  5,  3, SPRITE_ELDER, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_COMMAND, jumptextfaceplayer, EldersHallElder2Text, -1
	object_event 11,  3, SPRITE_ELDER, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_COMMAND, jumptextfaceplayer, EldersHallElder3Text, -1
	object_event  3, 12, SPRITE_CLAIR, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, EldersHallClairScript, -1
	object_event  7, 17, SPRITE_LANCE, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, EldersHallLanceScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	object_event 16, 12, SPRITE_RIVAL, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, EldersHallSilverScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	object_event  4, 13, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, EldersHallTorch1Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	object_event  9, 13, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, EldersHallTorch2Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_4
	object_event 15, 13, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, EldersHallTorch3Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_5
	object_event  2,  3, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_COMMAND, end, NULL, -1
	object_event 17,  3, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_COMMAND, end, NULL, -1

EldersHallObjects:
; Lance is here once the torches have answered (he arrived late, and stays); Silver once the festival has happened; the torches are lit
	disappear 5
	disappear 6
	advflagcheck ADVF_LEGACY_PUZZLE
	iffalsefwd .NoLance
	moveobject 5, 12, 14
	appear 5
.NoLance:
	advflagcheck ADVF_LEGACY_DONE
	iffalsefwd .NoSilver
	appear 6
.NoSilver:
	endcallback

EldersHallExitScript:
	warp DRAGON_SHRINE, 6, 9
	end

EldersHallElderScript:
	farsjump LegacyElderFar

EldersHallClairScript:
	farsjump LegacyClairFar

EldersHallLanceScript:
	farsjump LegacyLanceFar

EldersHallSilverScript:
	farsjump LegacySilverFar

EldersHallTorch1Script:
	farsjump LegacyTorch1Far

EldersHallTorch2Script:
	farsjump LegacyTorch2Far

EldersHallTorch3Script:
	farsjump LegacyTorch3Far

EldersHallElder2Text:
	text "Elder: Is a clan"
	line "a family, or only"
	cont "a very long list?"
	done

EldersHallElder3Text:
	text "Elder: Lance's"
	line "grandfather sat"
	cont "just there. He"
	cont "argued with us"
	cont "too."
	done
