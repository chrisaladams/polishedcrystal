; Cherrygrove's hidden cove (decision D28, local adventure 2; data/events/bottles.asm): behind a rock on the shore, an old harbor's last dusk is
; played in silhouette. Reached through the gap Lyra waits at once the three bottles have been read. Same blocks as Suicune's cove (a meadow
; shore round a pool). Objects: 1 Lyra, 2-4 the silhouettes (a woman, a man, a child), 5 the last bottle.

CherrygroveCove_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, CherrygroveCoveObjects

	def_warp_events

	def_coord_events
	coord_event  7, 13, SCENE_ALWAYS, CherrygroveCoveSeeScript
	coord_event  7, 15, SCENE_ALWAYS, CherrygroveCoveExitScript
	coord_event  8, 15, SCENE_ALWAYS, CherrygroveCoveExitScript

	def_bg_events

	def_object_events
	object_event  8, 13, SPRITE_LYRA, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, CherrygroveCoveLyraScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	object_event  5, 11, SPRITE_GRANNY, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, PAL_NPC_PURPLE, OBJECTTYPE_COMMAND, end, NULL, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	object_event  7, 11, SPRITE_FISHER, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_COMMAND, end, NULL, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	object_event  9, 11, SPRITE_YOUNGSTER, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, PAL_NPC_RED, OBJECTTYPE_COMMAND, end, NULL, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_4
	object_event  7, 10, SPRITE_BALL_CUT_TREE, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, CherrygroveCoveBottleScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_5

CherrygroveCoveExitScript:
	warp CHERRYGROVE_CITY, 20, 12
	end

CherrygroveCoveSeeScript:
	farsjump CoveOldSeeFar

CherrygroveCoveLyraScript:
	farsjump CoveOldLyraFar

CherrygroveCoveBottleScript:
	farsjump CoveOldBottleFar

CherrygroveCoveObjects:
	farsjump CoveOldObjectsFar
