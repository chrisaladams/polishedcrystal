; The Mahogany smugglers' route (decisions D27, D28 item 6; data/events/route.asm, docs/rocket-refinement-design.md): a freight tunnel from Lake of Rage's south
; cliff to the Rocket Research Station, the way in for a player who prefers stealth to a thunderstorm. Four guards in two stretches, each with a lamp
; breaker; the sight lines (invisible coord events six squares in front of each guard) leave gaps to slip through. Blocks 8 x 14 (the Station's tileset).
; Stretch A: y 15-20 (guards 1 and 2, lamp 1 at the left wall, y 24); stretch B: y 5-10 (guards 3 and 4, lamp 2 at the right wall, y 12).

SmugglersRoute_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events

	def_coord_events
	coord_event  7, 26, SCENE_ALWAYS, SmugglersRouteOutScript
	coord_event  8, 26, SCENE_ALWAYS, SmugglersRouteOutScript
	coord_event  7,  1, SCENE_ALWAYS, SmugglersRouteInScript
	coord_event  8,  1, SCENE_ALWAYS, SmugglersRouteInScript
	; guard 1 (2, 19) looks right
	coord_event  3, 19, SCENE_ALWAYS, SmugglersRouteGuard1Script
	coord_event  4, 19, SCENE_ALWAYS, SmugglersRouteGuard1Script
	coord_event  5, 19, SCENE_ALWAYS, SmugglersRouteGuard1Script
	coord_event  6, 19, SCENE_ALWAYS, SmugglersRouteGuard1Script
	coord_event  7, 19, SCENE_ALWAYS, SmugglersRouteGuard1Script
	; guard 2 (13, 16) looks left
	coord_event 12, 16, SCENE_ALWAYS, SmugglersRouteGuard2Script
	coord_event 11, 16, SCENE_ALWAYS, SmugglersRouteGuard2Script
	coord_event 10, 16, SCENE_ALWAYS, SmugglersRouteGuard2Script
	coord_event  9, 16, SCENE_ALWAYS, SmugglersRouteGuard2Script
	coord_event  8, 16, SCENE_ALWAYS, SmugglersRouteGuard2Script
	; guard 3 (2, 9) looks right
	coord_event  3,  9, SCENE_ALWAYS, SmugglersRouteGuard3Script
	coord_event  4,  9, SCENE_ALWAYS, SmugglersRouteGuard3Script
	coord_event  5,  9, SCENE_ALWAYS, SmugglersRouteGuard3Script
	coord_event  6,  9, SCENE_ALWAYS, SmugglersRouteGuard3Script
	coord_event  7,  9, SCENE_ALWAYS, SmugglersRouteGuard3Script
	; guard 4 (13, 6) looks left
	coord_event 12,  6, SCENE_ALWAYS, SmugglersRouteGuard4Script
	coord_event 11,  6, SCENE_ALWAYS, SmugglersRouteGuard4Script
	coord_event 10,  6, SCENE_ALWAYS, SmugglersRouteGuard4Script
	coord_event  9,  6, SCENE_ALWAYS, SmugglersRouteGuard4Script
	coord_event  8,  6, SCENE_ALWAYS, SmugglersRouteGuard4Script

	def_bg_events
	bg_event  0, 24, BGEVENT_READ, SmugglersRouteLamp1Script
	bg_event 15, 12, BGEVENT_READ, SmugglersRouteLamp2Script
	bg_event  4,  2, BGEVENT_READ, SmugglersRouteLogScript

	def_object_events
	object_event  2, 19, SPRITE_ROCKET, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, SmugglersRouteGuard1Script, -1
	object_event 13, 16, SPRITE_ROCKET, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, SmugglersRouteGuard2Script, -1
	object_event  2,  9, SPRITE_ROCKET, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, SmugglersRouteGuard3Script, -1
	object_event 13,  6, SPRITE_ROCKET, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, SmugglersRouteGuard4Script, -1

SmugglersRouteOutScript:
	warp LAKE_OF_RAGE, 17, 30
	end

SmugglersRouteInScript:
	warp ROCKET_STATION_1F, 3, 5
	end

SmugglersRouteGuard1Script:
	farsjump RouteGuard1Far

SmugglersRouteGuard2Script:
	farsjump RouteGuard2Far

SmugglersRouteGuard3Script:
	farsjump RouteGuard3Far

SmugglersRouteGuard4Script:
	farsjump RouteGuard4Far

SmugglersRouteLamp1Script:
	farsjump RouteLamp1Far

SmugglersRouteLamp2Script:
	farsjump RouteLamp2Far

SmugglersRouteLogScript:
	farsjump RouteLogFar
