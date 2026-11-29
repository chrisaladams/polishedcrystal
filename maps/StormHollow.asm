; The Storm Hollow (The Awakening of Johto, the Three Beasts): Raikou's own place under the Burned Tower (data/events/storm_hollow.asm).
; An outdoor hill, always in a thunderstorm until Raikou has been found. Reached from the glass map in the Burned Tower's lower hall.
; The pads (coordinate events) are the squares just below each mark the bolts burn into the hill, from the way in toward the top.

StormHollow_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, StormHollowObjects

	def_warp_events

	def_coord_events
	coord_event  7, 15, SCENE_ALWAYS, StormHollowExitScript
	coord_event  7, 12, SCENE_ALWAYS, StormHollowSeeScript
	coord_event  4, 11, SCENE_ALWAYS, StormPad1Script
	coord_event 12,  9, SCENE_ALWAYS, StormPad2Script
	coord_event  5,  5, SCENE_ALWAYS, StormPad3Script
	coord_event 11,  4, SCENE_ALWAYS, StormPad4Script

	def_bg_events
	bg_event  4, 10, BGEVENT_READ, StormMarkScript
	bg_event 12,  8, BGEVENT_READ, StormMarkScript
	bg_event  5,  4, BGEVENT_READ, StormMarkScript
	bg_event 11,  3, BGEVENT_READ, StormMarkScript

	def_object_events
	object_event  4, 10, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, StormMarkScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	object_event 12,  8, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, StormMarkScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	object_event  5,  4, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, StormMarkScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	object_event 11,  3, SPRITE_CAMPFIRE, SPRITEMOVEDATA_POKEMON, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, StormMarkScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_4
	object_event 13,  2, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, RAIKOU, -1, PAL_MON_YELLOW_BROWN, OBJECTTYPE_SCRIPT, PLAIN_FORM, ObjectEvent, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_5

	object_const_def
	const STORMHOLLOW_MARK1
	const STORMHOLLOW_MARK2
	const STORMHOLLOW_MARK3
	const STORMHOLLOW_MARK4
	const STORMHOLLOW_RAIKOU

StormHollowObjects:
; the bolts that have struck keep burning, and Raikou is not here unless a scene brings it
	disappear STORMHOLLOW_MARK1
	disappear STORMHOLLOW_MARK2
	disappear STORMHOLLOW_MARK3
	disappear STORMHOLLOW_MARK4
	disappear STORMHOLLOW_RAIKOU
	advflagcheck ADVF_STORM_1
	iffalsefwd .No1
	appear STORMHOLLOW_MARK1
.No1:
	advflagcheck ADVF_STORM_2
	iffalsefwd .No2
	appear STORMHOLLOW_MARK2
.No2:
	advflagcheck ADVF_STORM_3
	iffalsefwd .No3
	appear STORMHOLLOW_MARK3
.No3:
	advflagcheck ADVF_STORM_4
	iffalsefwd .No4
	appear STORMHOLLOW_MARK4
.No4:
	endcallback

StormHollowExitScript:
	warp BURNED_TOWER_B1F, 8, 3
	end

StormHollowSeeScript:
	farsjump StormSeeFar

StormPad1Script:
	farsjump StormPad1Far

StormPad2Script:
	farsjump StormPad2Far

StormPad3Script:
	farsjump StormPad3Far

StormPad4Script:
	farsjump StormPad4Far

StormMarkScript:
	farsjump StormMarkFar
