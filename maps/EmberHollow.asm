; The Ember Hollow (The Awakening of Johto, the Three Beasts): Entei's own place under the Burned Tower (data/events/ember_hollow.asm).
; Reached from the warm ash on the Burned Tower's first floor; the ladder by the entrance leads back up.

EmberHollow_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, EmberHollowObjects

	def_warp_events

	def_coord_events
	coord_event  6,  2, SCENE_ALWAYS, EmberHollowExitScript
	coord_event  6,  4, SCENE_ALWAYS, EmberHollowSeeScript

	def_bg_events
	bg_event  3,  8, BGEVENT_READ, EmberHearth1Script
	bg_event 12,  8, BGEVENT_READ, EmberHearth2Script
	bg_event  8, 12, BGEVENT_READ, EmberHearth3Script

	def_object_events
	object_event  7,  4, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, EmberSourceScript, -1
	object_event  3,  8, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, EmberHearth1Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	object_event 12,  8, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, EmberHearth2Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	object_event  8, 12, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, EmberHearth3Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	object_event  8,  6, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, ENTEI, -1, PAL_MON_RED, OBJECTTYPE_SCRIPT, PLAIN_FORM, EmberEnteiScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_4

	object_const_def
	const EMBERHOLLOW_SOURCE
	const EMBERHOLLOW_FIRE1
	const EMBERHOLLOW_FIRE2
	const EMBERHOLLOW_FIRE3
	const EMBERHOLLOW_ENTEI

EmberHollowObjects:
; the hearths the player has lit burn, and Entei stays by the fire once it has come
	disappear EMBERHOLLOW_FIRE1
	disappear EMBERHOLLOW_FIRE2
	disappear EMBERHOLLOW_FIRE3
	disappear EMBERHOLLOW_ENTEI
	advflagcheck ADVF_EMBER_H1
	iffalsefwd .No1
	appear EMBERHOLLOW_FIRE1
.No1:
	advflagcheck ADVF_EMBER_H2
	iffalsefwd .No2
	appear EMBERHOLLOW_FIRE2
.No2:
	advflagcheck ADVF_EMBER_H3
	iffalsefwd .No3
	appear EMBERHOLLOW_FIRE3
.No3:
	advflagcheck ADVF_EMBER_DONE
	iffalsefwd .NoEntei
	appear EMBERHOLLOW_ENTEI
.NoEntei:
	endcallback

EmberHollowExitScript:
	warp BURNED_TOWER_1F, 4, 1
	end

EmberHollowSeeScript:
	farsjump EmberSeeFar

EmberSourceScript:
	farsjump EmberSourceFar

EmberHearth1Script:
	farsjump EmberHearth1Far

EmberHearth2Script:
	farsjump EmberHearth2Far

EmberHearth3Script:
	farsjump EmberHearth3Far

EmberEnteiScript:
	farsjump EmberEnteiFar
