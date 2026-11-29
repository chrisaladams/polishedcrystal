; Suicune's cove (The Awakening of Johto, the Three Beasts): behind the Lake of Rage, reached at dawn along the flat stones under the
; cleared water (data/events/quiet_water.asm, data/events/suicune_cove.asm).

SuicuneCove_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events

	def_coord_events
	coord_event  7, 15, SCENE_ALWAYS, SuicuneCoveExitScript
	coord_event  7, 12, SCENE_ALWAYS, SuicuneCoveSeeScript

	def_bg_events

	def_object_events
	object_event  7,  9, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, SUICUNE, -1, PAL_MON_AZURE, OBJECTTYPE_SCRIPT, PLAIN_FORM, SuicuneCoveSuicuneScript, -1

SuicuneCoveExitScript:
	warp LAKE_OF_RAGE, 25, 26
	end

SuicuneCoveSeeScript:
	farsjump CoveSeeFar

SuicuneCoveSuicuneScript:
	farsjump CoveSuicuneFar
