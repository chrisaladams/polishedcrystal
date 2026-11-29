; The Lake of Rage's outlet (decisions D27, D28 item 5; data/events/rescue.asm, docs/rocket-refinement-design.md): where the Station's drain meets the lake. Once the
; tanks are empty the Pokemon released from them swim here, and a fisherman has noticed. Reached by the drain grating in the Station's tank room. Same
; blocks as Suicune's cove (a meadow shore round a pool). Objects: 1-3 Magikarp, 4 Gyarados, 5 the fisherman.

LakeOfRageOutlet_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events

	def_coord_events
	coord_event  7, 15, SCENE_ALWAYS, LakeOfRageOutletExitScript
	coord_event  8, 15, SCENE_ALWAYS, LakeOfRageOutletExitScript
	coord_event  7, 13, SCENE_ALWAYS, LakeOfRageOutletSeeScript

	def_bg_events

	def_object_events
	object_event  7,  6, SPRITE_MON_ICON, SPRITEMOVEDATA_SPINRANDOM_SLOW, 0, MAGIKARP, -1, PAL_MON_RED, OBJECTTYPE_COMMAND, jumptext, LakeOfRageOutletMagikarpText, -1
	object_event  9,  8, SPRITE_MON_ICON, SPRITEMOVEDATA_SPINRANDOM_SLOW, 0, MAGIKARP, -1, PAL_MON_RED, OBJECTTYPE_COMMAND, jumptext, LakeOfRageOutletMagikarpText, -1
	object_event  6,  9, SPRITE_MON_ICON, SPRITEMOVEDATA_SPINRANDOM_SLOW, 0, MAGIKARP, -1, PAL_MON_RED, OBJECTTYPE_COMMAND, jumptext, LakeOfRageOutletMagikarpText, -1
	object_event  8,  5, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, GYARADOS, -1, PAL_MON_BLUE, OBJECTTYPE_COMMAND, jumptext, LakeOfRageOutletGyaradosText, -1
	object_event  5, 11, SPRITE_FISHER, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, LakeOfRageOutletFisherScript, -1

LakeOfRageOutletExitScript:
	warp ROCKET_STATION_2F, 22, 11
	end

LakeOfRageOutletSeeScript:
	farsjump OutletSeeFar

LakeOfRageOutletFisherScript:
	farsjump OutletFisherFar

LakeOfRageOutletMagikarpText:
	text "A Magikarp, bright"
	line "red, flipping at"
	cont "the surface for no"
	cont "reason at all."
	done

LakeOfRageOutletGyaradosText:
	text "A Gyarados lies in"
	line "the shallows, eyes"
	cont "half shut. It is"
	cont "not angry. It is"
	cont "not anything."
	cont "It is resting."
	done
