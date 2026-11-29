; Olivine's harbor wreck (decision D28, local adventure 4; data/events/wreck.asm, docs/local-adventures-plan.md): a ship under the pier, flooded, with
; Pokemon stranded in it. Jasmine and Amphy lead the way (Amphy's spark powers the plates; she says very little). Surf through three flooded decks:
; a plate powers each door; one deck has a rusted plate that Amphy dislikes; three stranded Pokemon are freed. No tide, no clock, no waiting.
; Blocks: 12 x 13. Entry platform y 22-23; Room A (water) y 16-21 with plate platform x 10-13, y 18-19; door D1 x 10-11, y 14-15; Room B (water) y 8-13 with
; a west platform (rusted plate) x 2-5, y 10-11 and an east platform (good plate) x 16-19, y 10-11; door D2 x 10-11, y 6-7; the cabin y 2-5.
; Objects: 1 Jasmine, 2 Amphy, 3 Staryu (room A), 4 Shellder (room B), 5 Lanturn (the cabin).

OlivineWreck_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, OlivineWreckObjects
	callback MAPCALLBACK_TILES, OlivineWreckTiles

	def_warp_events

	def_coord_events
	coord_event 11, 23, SCENE_ALWAYS, OlivineWreckExitScript
	coord_event 12, 23, SCENE_ALWAYS, OlivineWreckExitScript

	def_bg_events
	bg_event 11, 18, BGEVENT_READ, OlivineWreckPlate1Script
	bg_event  3, 10, BGEVENT_READ, OlivineWreckRustedPlateScript
	bg_event 17, 10, BGEVENT_READ, OlivineWreckPlate2Script
	bg_event  4,  3, BGEVENT_READ, OlivineWreckLogScript

	def_object_events
	object_event 10, 22, SPRITE_JASMINE, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, OlivineWreckJasmineScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	object_event 12, 19, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, AMPHAROS, -1, PAL_MON_BROWN, OBJECTTYPE_COMMAND, end, NULL, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	object_event  4, 19, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, STARYU, -1, PAL_MON_BROWN, OBJECTTYPE_SCRIPT, PLAIN_FORM, OlivineWreckStaryuScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	object_event  6, 12, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, SHELLDER, -1, PAL_MON_PURPLE, OBJECTTYPE_SCRIPT, PLAIN_FORM, OlivineWreckShellderScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_4
	object_event 14,  3, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, LANTURN, -1, PAL_MON_BLUE, OBJECTTYPE_SCRIPT, PLAIN_FORM, OlivineWreckLanturnScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_5

OlivineWreckExitScript:
	warp OLIVINE_CITY, 23, 23
	end

OlivineWreckPlate1Script:
	farsjump WreckPlate1Far

OlivineWreckRustedPlateScript:
	farsjump WreckRustedPlateFar

OlivineWreckPlate2Script:
	farsjump WreckPlate2Far

OlivineWreckLogScript:
	farsjump WreckLogFar

OlivineWreckJasmineScript:
	farsjump WreckJasmineFar

OlivineWreckStaryuScript:
	farsjump WreckStaryuFar

OlivineWreckShellderScript:
	farsjump WreckShellderFar

OlivineWreckLanturnScript:
	farsjump WreckLanturnFar

OlivineWreckObjects:
	farsjump WreckObjectsFar

OlivineWreckTiles:
	farsjump WreckTilesFar
