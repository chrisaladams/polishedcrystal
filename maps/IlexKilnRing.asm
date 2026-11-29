; The old burners' hearth (decision D28, local adventure 7: the Ilex charcoal kiln folded into Kurt's season and the Charcoal Seasons;
; data/events/ring.asm): a clearing west of the charcoal pit, found by following the pit's smoke. A ring of stones black with a century of smoke
; (the Charcoal Seasons' kiln, a hundred years on), a Slugma asleep in the cold hearth, and one stone that leans. Same blocks as the Charcoal Seasons'
; camp (the forest tileset). Blocks 10 x 10. Objects: 1-6 the ring's stones (the third leans), 7 the Slugma.

IlexKilnRing_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events

	def_coord_events
	coord_event 10, 19, SCENE_ALWAYS, IlexKilnRingExitScript
	coord_event 11, 19, SCENE_ALWAYS, IlexKilnRingExitScript

	def_bg_events

	def_object_events
	object_event 10,  8, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, 0, OBJECTTYPE_COMMAND, jumptext, IlexKilnRingStoneText, -1
	object_event 12,  9, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, 0, OBJECTTYPE_COMMAND, jumptext, IlexKilnRingStoneText, -1
	object_event 12, 11, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, IlexKilnRingLeaningStoneScript, -1
	object_event 10, 12, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, 0, OBJECTTYPE_COMMAND, jumptext, IlexKilnRingStoneText, -1
	object_event  8, 11, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, 0, OBJECTTYPE_COMMAND, jumptext, IlexKilnRingStoneText, -1
	object_event  8,  9, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, 0, OBJECTTYPE_COMMAND, jumptext, IlexKilnRingStoneText, -1
	object_event 10, 10, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, SLUGMA, -1, PAL_MON_RED, OBJECTTYPE_COMMAND, jumptext, IlexKilnRingSlugmaText, -1

IlexKilnRingExitScript:
	warp ILEX_FOREST, 4, 30
	end

IlexKilnRingLeaningStoneScript:
	farsjump RingStoneFar

IlexKilnRingStoneText:
	text "A stone black with"
	line "a century of"
	cont "smoke."
	done

IlexKilnRingSlugmaText:
	text "A Slugma sleeps in"
	line "the cold hearth,"
	cont "warm as a loaf."
	para "It does not know"
	line "it is the kiln"
	cont "now."
	done
