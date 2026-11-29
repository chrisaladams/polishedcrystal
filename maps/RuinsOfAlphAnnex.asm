; Secrets of Alph, part 3: the research annex (The Awakening of Johto; data/events/archive.asm, docs/story-arcs-design.md section 6).
; Behind the Research Center: a hall whose table is carved with letters, where Hale and the player lay the six glyph records in an
; order that reads. First pass: the Ruins' own tileset, no new props.

RuinsOfAlphAnnex_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events

	def_coord_events
	coord_event  9, 11, SCENE_ALWAYS, RuinsOfAlphAnnexExitScript
	coord_event 10, 11, SCENE_ALWAYS, RuinsOfAlphAnnexExitScript
	coord_event 17, 11, SCENE_ALWAYS, RuinsOfAlphAnnexStairsScript
	coord_event 18, 11, SCENE_ALWAYS, RuinsOfAlphAnnexStairsScript

	def_bg_events
	bg_event  8,  6, BGEVENT_READ, RuinsOfAlphAnnexTableScript
	bg_event  9,  6, BGEVENT_READ, RuinsOfAlphAnnexTableScript
	bg_event 10,  6, BGEVENT_READ, RuinsOfAlphAnnexTableScript
	bg_event 11,  6, BGEVENT_READ, RuinsOfAlphAnnexTableScript

	def_object_events
	object_event  4,  9, SPRITE_SCIENTIST, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, RuinsOfAlphAnnexHaleScript, -1
	object_event 14,  9, SPRITE_MOLLY, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, RuinsOfAlphAnnexMollyScript, -1

RuinsOfAlphAnnexExitScript:
	warp RUINS_OF_ALPH_RESEARCH_CENTER, 4, 6
	end

RuinsOfAlphAnnexStairsScript:
	farsjump AnnexStairsFar

RuinsOfAlphAnnexTableScript:
	farsjump AnnexTableFar

RuinsOfAlphAnnexHaleScript:
	farsjump AnnexHaleFar

RuinsOfAlphAnnexMollyScript:
	farsjump AnnexMollyFar
