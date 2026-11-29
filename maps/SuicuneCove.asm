; Suicune's cove (The Awakening of Johto, the Three Beasts): behind the Lake of Rage, reached at dawn along the flat stones under the
; cleared water (data/events/quiet_water.asm, data/events/suicune_cove.asm).

SuicuneCove_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, SuicuneCoveObjects

	def_warp_events

	def_coord_events
	coord_event  7, 15, SCENE_ALWAYS, SuicuneCoveExitScript
	coord_event  7, 12, SCENE_ALWAYS, SuicuneCoveSeeScript

	def_bg_events

	def_object_events
	object_event  7,  9, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, SUICUNE, -1, PAL_MON_AZURE, OBJECTTYPE_SCRIPT, PLAIN_FORM, SuicuneCoveSuicuneScript, -1
	object_event  5, 11, SPRITE_EUSINE, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, SuicuneCoveEusineScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1

	object_const_def
	const SUICUNECOVE_SUICUNE
	const SUICUNECOVE_EUSINE

SuicuneCoveObjects:
; Eusine is behind the trees once he has heard of the cove, until his morning has happened (and stays after it)
	disappear SUICUNECOVE_EUSINE
	advflagcheck ADVF_EUSINE_ASKED
	iffalsefwd .NoEusine
	appear SUICUNECOVE_EUSINE
.NoEusine:
	endcallback

SuicuneCoveEusineScript:
	farsjump EusineCoveFar

SuicuneCoveExitScript:
	warp LAKE_OF_RAGE, 25, 26
	end

SuicuneCoveSeeScript:
	farsjump CoveSeeFar

SuicuneCoveSuicuneScript:
	farsjump CoveSuicuneFar
