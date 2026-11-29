; The Rocket Research Station, floor 2: the tanks, the traces the four executives left, and the Station's records.

RocketStation2F_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, RocketStation2FObjects

	def_warp_events

	def_coord_events

	def_bg_events
	bg_event  5, 12, BGEVENT_READ, RocketStation2FTank1Script
	bg_event  8, 12, BGEVENT_READ, RocketStation2FTank2Script
	bg_event 11, 12, BGEVENT_READ, RocketStation2FTank3Script
	bg_event 14, 12, BGEVENT_READ, RocketStation2FArcherScript
	bg_event 16, 12, BGEVENT_READ, RocketStation2FArianaScript
	bg_event 18, 12, BGEVENT_READ, RocketStation2FProtonScript
	bg_event 20, 12, BGEVENT_READ, RocketStation2FPetrelScript
	bg_event 23, 13, BGEVENT_READ, RocketStation2FRecordsScript
	bg_event  0, 14, BGEVENT_READ, RocketStation2FUpScript
	bg_event 27,  0, BGEVENT_READ, RocketStation2FLadderScript
	bg_event 22, 12, BGEVENT_READ, RocketStation2FGratingScript

	def_object_events
	object_event  9, 11, SPRITE_LANCE, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, RocketStation2FLanceScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	object_event 11, 11, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, MAGIKARP, -1, PAL_MON_RED, OBJECTTYPE_COMMAND, end, NULL, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2

RocketStation2FTank1Script:
	farsjump RescueTank1Far

RocketStation2FTank2Script:
	farsjump RescueTank2Far

RocketStation2FTank3Script:
	farsjump RescueTank3Far

RocketStation2FArcherScript:
	farsjump StationArcherFar

RocketStation2FArianaScript:
	farsjump StationArianaFar

RocketStation2FProtonScript:
	farsjump StationProtonFar

RocketStation2FPetrelScript:
	farsjump StationPetrelFar

RocketStation2FRecordsScript:
	farsjump StationRecordsFar

RocketStation2FUpScript:
	farsjump StationUpFar

RocketStation2FLadderScript:
	farsjump StationTowerUpFar

RocketStation2FLanceScript:
	farsjump TowerLanceFar

RocketStation2FGratingScript:
	farsjump RescueGratingFar

RocketStation2FObjects:
	farsjump TowerLanceObjectsFar
