; The Rocket Conspiracy, the signal tower (The Awakening of Johto; data/events/tower.asm, docs/story-arcs-design.md section 7). Above the Station's
; tanks: the console that keeps the Lake of Rage's signal running, and the four executives in person (nothing here is a battle). Reached by the
; service ladder on the Station's second floor once the records have been decided. First pass: the Station's own tileset, no new props.

RocketStationTower_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, RocketStationTowerObjects

	def_warp_events

	def_coord_events
	coord_event 14, 17, SCENE_ALWAYS, RocketStationTowerExitScript
	coord_event 15, 17, SCENE_ALWAYS, RocketStationTowerExitScript

	def_bg_events
	bg_event 14,  7, BGEVENT_READ, RocketStationTowerLeverScript
	bg_event 15,  7, BGEVENT_READ, RocketStationTowerLeverScript
	bg_event  9,  7, BGEVENT_JUMPTEXT, RocketStationTowerScreenText

	def_object_events
	object_event  6, 14, SPRITE_PETREL, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, RocketStationTowerPetrelScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	object_event 22, 14, SPRITE_PROTON, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, RocketStationTowerProtonScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	object_event 14, 12, SPRITE_ARIANA, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, RocketStationTowerArianaScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	object_event 12,  9, SPRITE_ARCHER, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, RocketStationTowerArcherScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_4
	object_event 18,  9, SPRITE_RIVAL, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, RocketStationTowerSilverScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_5

RocketStationTowerExitScript:
	warp ROCKET_STATION_2F, 27, 2
	end

RocketStationTowerLeverScript:
	farsjump TowerLeverFar

RocketStationTowerScreenText:
	text "A map of the Lake"
	line "of Rage, with a"
	cont "red dot at its"
	cont "south shore."
	cont "Under it: a"
	cont "signal, repeating."
	done

RocketStationTowerPetrelScript:
	farsjump TowerPetrelFar

RocketStationTowerProtonScript:
	farsjump TowerProtonFar

RocketStationTowerArianaScript:
	farsjump TowerArianaFar

RocketStationTowerArcherScript:
	farsjump TowerArcherFar

RocketStationTowerSilverScript:
	farsjump TowerSilverFar

RocketStationTowerObjects:
; who is still here: executives who have been met have gone; once the signal is off nobody is; Silver is here only if the records were left
	farsjump TowerObjectsFar
