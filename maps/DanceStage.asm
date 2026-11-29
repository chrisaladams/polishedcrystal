; The Ecruteak dance theatre's stage (The Awakening of Johto; data/events/theatre.asm, docs/local-adventures-plan.md): the five Kimono Girls
; rehearse an old dance and cannot agree where each stands. The player seats them (each says what she needs), and the dance is then performed;
; later performances show what the player has discovered. Morty watches, with a Gastly. First pass: the theatre's own tileset.
; Objects: 1 Naoko, 2 Sayo, 3 Zuki, 4 Kuni, 5 Miki, 6 Morty, 7 Gastly. Slots (squares): x = 4, 6, 8, 10, 12 on row y = 8.

DanceStage_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, DanceStageObjects

	def_warp_events
	warp_event  7, 15, DANCE_THEATRE, 1
	warp_event  8, 15, DANCE_THEATRE, 1

	def_coord_events

	def_bg_events

	def_object_events
	object_event  4,  8, SPRITE_KIMONO_GIRL, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_RED, OBJECTTYPE_SCRIPT, 0, DanceStageNaokoScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	object_event  6,  8, SPRITE_KIMONO_GIRL, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_PURPLE, OBJECTTYPE_SCRIPT, 0, DanceStageSayoScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	object_event  8,  8, SPRITE_KIMONO_GIRL, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_BLACK, OBJECTTYPE_SCRIPT, 0, DanceStageZukiScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	object_event 10,  8, SPRITE_KIMONO_GIRL, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, DanceStageKuniScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_4
	object_event 12,  8, SPRITE_KIMONO_GIRL, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_YELLOW, OBJECTTYPE_SCRIPT, 0, DanceStageMikiScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_5
	object_event  3, 12, SPRITE_MORTY, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, DanceStageMortyScript, -1
	pokemon_event 13, 12, GASTLY, SPRITEMOVEDATA_POKEMON, -1, PAL_MON_PURPLE, DanceStageGastlyText, -1

DanceStageNaokoScript:
	farsjump TheatreNaokoFar

DanceStageSayoScript:
	farsjump TheatreSayoFar

DanceStageZukiScript:
	farsjump TheatreZukiFar

DanceStageKuniScript:
	farsjump TheatreKuniFar

DanceStageMikiScript:
	farsjump TheatreMikiFar

DanceStageMortyScript:
	farsjump TheatreMortyFar

DanceStageGastlyText:
	text "Gastly: Gas-"
	line "tly!"
	para "(It applauds, with"
	line "no hands.)"
	done

DanceStageObjects:
	farsjump TheatreObjectsFar
