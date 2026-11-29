; Echoes of the Forest, episode 3: The Well Before the Well, redesigned (The Awakening of Johto; data/events/echoes_well.asm, docs/celebi-design.md).
; A dry hillside in the diggers' summer: a trench, four stones, a shaft. A separate map, so the present is never touched; saving is off
; here (the slip registry). The old three-accounts version (SlowpokeWellPast) stays in the ROM, unused, until you agree to retire it.

WellHillPast_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, WellHillObjects
	callback MAPCALLBACK_TILES, WellHillTiles

	def_warp_events

	def_coord_events

	def_bg_events
	bg_event  7, 16, BGEVENT_READ, WellHillShaftScript

	def_object_events
	object_event  3,  4, SPRITE_ELDER, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, WellHillKeeperScript, -1
	object_event 12,  9, SPRITE_BLACK_BELT, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, WellHillDiggerScript, -1
	object_event  3, 12, SPRITE_LASS, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, PAL_NPC_RED, OBJECTTYPE_SCRIPT, 0, WellHillChildScript, -1
	object_event  6, 17, SPRITE_CELEBI, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, WellHillCelebiScript, -1
	object_event  6,  4, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, WellHillGate1Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	object_event  6,  7, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, WellHillGate2Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	object_event  6, 10, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, WellHillGate3Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	object_event  6, 13, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, WellHillGate4Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_4
	object_event  6, 4, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, WellHillGate1Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_5
	object_event  6, 7, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, WellHillGate2Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_6
	object_event  6, 10, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, WellHillGate3Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_7
	object_event  6, 13, SPRITE_BOULDER_ROCK, SPRITEMOVEDATA_STILL, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, WellHillGate4Script, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_8
	object_event 10,  2, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, SLOWPOKE, -1, PAL_MON_PINK, OBJECTTYPE_SCRIPT, PLAIN_FORM, WellHillSlowpokeScript, EVENT_TEMPORARY_UNTIL_MAP_RELOAD_8

WellHillObjects:
; the stones that were pushed aside stay aside, and the Slowpoke is by the water once the water runs
	farscall EchoWellSync
	disappear 13
	advflagcheck ADVF_ECHO3_WATER
	iffalsefwd .Dry
	moveobject 13, 4, 16
	appear 13
.Dry:
	endcallback

WellHillTiles:
; once the water runs it still runs: the dry bed (blocks 3 and 4 of rows 1 to 7) is water
	advflagcheck ADVF_ECHO3_WATER
	iffalsefwd .Dry
	farscall EchoWellFloodTilesScript
.Dry:
	endcallback

WellHillKeeperScript:
	farsjump EchoWellKeeperFar

WellHillDiggerScript:
	farsjump EchoWellDiggerFar

WellHillChildScript:
	farsjump EchoWellChildFar

WellHillGate1Script:
	farsjump EchoWellGate1Far

WellHillGate2Script:
	farsjump EchoWellGate2Far

WellHillGate3Script:
	farsjump EchoWellGate3Far

WellHillGate4Script:
	farsjump EchoWellGate4Far

WellHillSlowpokeScript:
	farsjump EchoWellSlowpokeFar

WellHillShaftScript:
	farsjump EchoWellShaftFar

WellHillCelebiScript:
	opentext
	cry CELEBI
	writetext WellHillCelebiText
	yesorno
	iffalse_endtext
	closetext
	scene_begin
	scene_tint TINT_WHITE
	showemote EMOTE_SPARKLE_GREEN, PLAYER, 20
	playsound SFX_WARP_TO
	special Special_FadeBlackQuickly
	special Special_ReloadSpritesNoPalettes
	scene_end
	warp SLOWPOKE_WELL_B2F, 8, 11
	end

WellHillCelebiText:
	text "A small green"
	line "shape watches you,"
	cont "ready to go."

	para "Go home?"
	done
