; Beneath the Whirl Islands: the Tide Run (The Awakening of Johto; data/events/tide_run.asm, docs/story-arcs-design.md section 8). Under the sealed
; hall's pool: three pools of dark water joined by two narrow channels whose current runs one way or the other (flood or ebb), three rocks with
; one of Chuck's students on each, and sluice wheels that turn the tide. Reached by the pool once the hall has been decided. First pass: the
; cave tileset, hard-edged water and rock, no props of its own.
; Blocks: 12 x 16. Pools (squares): north y2-7, middle y12-17, entry y22-27; channel L2 x10-11 y8-11, channel L1 x10-11 y18-21; platform y28-29.
; Objects: 1 Chuck, 2-4 his students (R1 entry pool, R2 middle, R3 north), 5 Lugia.

WhirlIslandTideRun_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, WhirlIslandTideRunObjects
	callback MAPCALLBACK_TILES, WhirlIslandTideRunTiles

	def_warp_events

	def_coord_events
	coord_event 11, 29, SCENE_ALWAYS, WhirlIslandTideRunExitScript
	coord_event 12, 29, SCENE_ALWAYS, WhirlIslandTideRunExitScript
	coord_event 10, 18, SCENE_ALWAYS, WhirlIslandTideRunL1NorthScript
	coord_event 11, 18, SCENE_ALWAYS, WhirlIslandTideRunL1NorthScript
	coord_event 10, 21, SCENE_ALWAYS, WhirlIslandTideRunL1SouthScript
	coord_event 11, 21, SCENE_ALWAYS, WhirlIslandTideRunL1SouthScript
	coord_event 10,  8, SCENE_ALWAYS, WhirlIslandTideRunL2NorthScript
	coord_event 11,  8, SCENE_ALWAYS, WhirlIslandTideRunL2NorthScript
	coord_event 10, 11, SCENE_ALWAYS, WhirlIslandTideRunL2SouthScript
	coord_event 11, 11, SCENE_ALWAYS, WhirlIslandTideRunL2SouthScript

	def_bg_events
	bg_event 15, 28, BGEVENT_READ, WhirlIslandTideRunWheelScript
	bg_event 14, 15, BGEVENT_READ, WhirlIslandTideRunWheelScript
	bg_event 10,  5, BGEVENT_READ, WhirlIslandTideRunWheelScript
	bg_event  8,  5, BGEVENT_READ, WhirlIslandTideRunGaugeScript

	def_object_events
	object_event  9, 28, SPRITE_CHUCK, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, WhirlIslandTideRunChuckScript, -1
	object_event  5, 25, SPRITE_BLACK_BELT, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, WhirlIslandTideRunStudent1Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	object_event 13, 15, SPRITE_BLACK_BELT, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, WhirlIslandTideRunStudent2Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	object_event  9,  5, SPRITE_BLACK_BELT, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, WhirlIslandTideRunStudent3Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_4
	object_event  9, 10, SPRITE_BIG_LUGIA, SPRITEMOVEDATA_BIG_LUGIA, 0, 0, -1, PAL_NPC_ENV_WHITE, OBJECTTYPE_COMMAND, end, NULL, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_5

WhirlIslandTideRunExitScript:
	warp WHIRL_ISLAND_SEALED_HALL, 9, 15
	end

WhirlIslandTideRunL1NorthScript:
	farsjump TideLane1NorthFar

WhirlIslandTideRunL1SouthScript:
	farsjump TideLane1SouthFar

WhirlIslandTideRunL2NorthScript:
	farsjump TideLane2NorthFar

WhirlIslandTideRunL2SouthScript:
	farsjump TideLane2SouthFar

WhirlIslandTideRunWheelScript:
	farsjump TideWheelFar

WhirlIslandTideRunGaugeScript:
	reward_point REWARD_WHIRL_LUGIA
	end

WhirlIslandTideRunChuckScript:
	farsjump TideChuckFar

WhirlIslandTideRunStudent1Script:
	farsjump TideStudent1Far

WhirlIslandTideRunStudent2Script:
	farsjump TideStudent2Far

WhirlIslandTideRunStudent3Script:
	farsjump TideStudent3Far

WhirlIslandTideRunObjects:
	farsjump TideRunObjectsFar

WhirlIslandTideRunTiles:
	farsjump TideRunTilesFar
