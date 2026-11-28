; Beneath the Whirl Islands, part 2: the sealed hall. A pool, and something asleep under it: disturb it, leave it, or listen.
; The player's choice is kept and cannot be redone. Nothing here is a battle; the real Lugia chamber is untouched.

WhirlIslandSealedHall_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, WhirlSealedHallHideLugia

	def_warp_events

	def_coord_events
	coord_event  9, 17, SCENE_ALWAYS, WhirlSealedHallExitScript

	def_bg_events
	bg_event  9, 14, BGEVENT_READ, WhirlSealedHallPoolScript

	def_object_events
	object_event  9,  5, SPRITE_BIG_LUGIA, SPRITEMOVEDATA_BIG_LUGIA, 0, 0, -1, PAL_NPC_ENV_WHITE, OBJECTTYPE_COMMAND, end, NULL, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_4

	object_const_def
	const WHIRLSEALEDHALL_LUGIA

WhirlSealedHallHideLugia:
	disappear WHIRLSEALEDHALL_LUGIA
	endcallback

WhirlSealedHallExitScript:
	warp WHIRL_ISLAND_TIDE_CAVE, 6, 3
	end

WhirlSealedHallPoolScript:
	farsjump WhirlHallPoolFar
