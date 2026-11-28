; Beneath the Whirl Islands, part 2: the tide cave, reached through a gap that shows only at low tide (data/events/whirl.asm).
; A sailor's glyph record on the wall, and a door to the sealed hall. Leave by the south end.

WhirlIslandTideCave_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events

	def_coord_events
	coord_event  2,  7, SCENE_ALWAYS, WhirlTideCaveExitScript
	coord_event  3,  7, SCENE_ALWAYS, WhirlTideCaveExitScript

	def_bg_events
	bg_event  2,  4, BGEVENT_READ, WhirlTideCaveGlyphScript
	bg_event  6,  2, BGEVENT_READ, WhirlTideCaveDoorScript

	def_object_events

WhirlTideCaveExitScript:
	warp WHIRL_ISLAND_B2F, 10, 11
	end

WhirlTideCaveGlyphScript:
	farsjump GlyphRecordWhirlFar

WhirlTideCaveDoorScript:
	farsjump WhirlHallDoorFar
