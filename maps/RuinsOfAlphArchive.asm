; Secrets of Alph, part 3: the Archive (The Awakening of Johto; data/events/archive.asm). A hall of glyph-stones under the annex. The Unown
; ask three questions, each answered by an action rather than a word: walk to a place, wait at a sound, carry a letter. What each answer
; says depends on the reading the player gave Hale. First pass: the Ruins' tileset, no new props.

RuinsOfAlphArchive_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events

	def_coord_events
	coord_event  8, 21, SCENE_ALWAYS, RuinsOfAlphArchiveExitScript
	coord_event  9, 21, SCENE_ALWAYS, RuinsOfAlphArchiveExitScript
	coord_event 10, 21, SCENE_ALWAYS, RuinsOfAlphArchiveExitScript
	coord_event 11, 21, SCENE_ALWAYS, RuinsOfAlphArchiveExitScript
	coord_event  2,  2, SCENE_ALWAYS, RuinsOfAlphArchiveRoadScript

	def_bg_events
	bg_event  3, 18, BGEVENT_READ, RuinsOfAlphArchiveRoadStoneScript
	bg_event 16, 16, BGEVENT_READ, RuinsOfAlphArchiveHumStoneScript
	bg_event  2, 12, BGEVENT_READ, RuinsOfAlphArchiveLetterStandScript
	bg_event 17,  4, BGEVENT_READ, RuinsOfAlphArchivePedestalScript
	bg_event  9, 13, BGEVENT_READ, RuinsOfAlphArchiveAnswerScript

	def_object_events
	object_event  7, 19, SPRITE_SCIENTIST, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, RuinsOfAlphArchiveHaleScript, -1
	object_event 12, 19, SPRITE_MOLLY, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, RuinsOfAlphArchiveMollyScript, -1

RuinsOfAlphArchiveExitScript:
	warp RUINS_OF_ALPH_ANNEX, 17, 10
	end

RuinsOfAlphArchiveRoadScript:
	farsjump ArchiveRoadFar

RuinsOfAlphArchiveRoadStoneScript:
	farsjump ArchiveRoadStoneFar

RuinsOfAlphArchiveHumStoneScript:
	farsjump ArchiveHumStoneFar

RuinsOfAlphArchiveLetterStandScript:
	farsjump ArchiveLetterStandFar

RuinsOfAlphArchivePedestalScript:
	farsjump ArchivePedestalFar

RuinsOfAlphArchiveAnswerScript:
	farsjump ArchiveAnswerFar

RuinsOfAlphArchiveHaleScript:
	farsjump ArchiveHaleFar

RuinsOfAlphArchiveMollyScript:
	farsjump ArchiveMollyFar
