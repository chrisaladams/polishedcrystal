; Mt. Mortar's Training Falls (decision D28, local adventure 10, redesigned: docs/mortar-design.md; data/events/mortar.asm). Behind the B1F waterfall:
; Kiyo, the Karate King, trains here. Three trials, three kinds of play: the Rock Run (Strength boulders; leave and come back and the rocks are
; where they began), the Falls (stepping stones across a gap, raised by choosing the right stance), and the Sparring (read Machop's strike).
; Blocks 12 x 12. Rock Run: squares x 12-21, y 14-21 (start 12,21; goal 21,14, below the shaft x 20-21, y 12-13). Falls corridor y 10-11 (gap x 6-11,
; three stones 2 squares wide). Mat: y 2-9. Objects: 1 Kiyo, 2 Machop, 3-5 boulders.
; The eight fixed rocks are drawn and blocked by the Cave metatiles. Their inspections are BG events.

TrainingFalls_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_TILES, TrainingFallsTiles
	callback MAPCALLBACK_CMDQUEUE, TrainingFallsSetupObjects

	def_warp_events

	def_coord_events
	coord_event  8, 20, SCENE_ALWAYS, TrainingFallsExitScript
	coord_event  8, 21, SCENE_ALWAYS, TrainingFallsExitScript

	def_bg_events
	bg_event  6, 10, BGEVENT_READ, TrainingFallsStone1Script
	bg_event  6, 11, BGEVENT_READ, TrainingFallsStone1Script
	bg_event  8, 10, BGEVENT_READ, TrainingFallsStone2Script
	bg_event  8, 11, BGEVENT_READ, TrainingFallsStone2Script
	bg_event 10, 10, BGEVENT_READ, TrainingFallsStone3Script
	bg_event 10, 11, BGEVENT_READ, TrainingFallsStone3Script
	bg_event  5, 10, BGEVENT_READ, TrainingFallsSignScript
	bg_event 14, 20, BGEVENT_JUMPTEXT, TrainingFallsRockText
	bg_event 15, 20, BGEVENT_JUMPTEXT, TrainingFallsRockText
	bg_event 16, 15, BGEVENT_JUMPTEXT, TrainingFallsRockText
	bg_event 16, 19, BGEVENT_JUMPTEXT, TrainingFallsRockText
	bg_event 17, 20, BGEVENT_JUMPTEXT, TrainingFallsRockText
	bg_event 18, 19, BGEVENT_JUMPTEXT, TrainingFallsRockText
	bg_event 19, 16, BGEVENT_JUMPTEXT, TrainingFallsRockText
	bg_event 20, 15, BGEVENT_JUMPTEXT, TrainingFallsRockText

	def_object_events
	object_event 11,  4, SPRITE_BLACK_BELT, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, TrainingFallsKiyoScript, -1
	object_event 13,  6, SPRITE_MON_ICON, SPRITEMOVEDATA_STILL, 0, MACHOP, -1, PAL_MON_GRAY, OBJECTTYPE_SCRIPT, PLAIN_FORM, TrainingFallsMachopScript, -1
	strengthboulder_event 18, 15
	strengthboulder_event 21, 15
	strengthboulder_event 17, 14

TrainingFallsExitScript:
	warp MOUNT_MORTAR_B1F, 16, 5
	end

TrainingFallsSetupObjects:
	callasm TrainingFallsDiscardSavedRocks
	endcallback

TrainingFallsDiscardSavedRocks:
; Continue restores the earlier save's object table. Retire the old fixed
; rocks without reloading Kiyo, Machop or the three movable boulders.
	ld a, 6 ; first fixed rock in the old object table
.loop
	push af
	call GetMapObject
	assert MAPOBJECT_SPRITE == 1
	inc bc
	ld a, [bc]
	cp SPRITE_BOULDER_ROCK
	jr nz, .next
	xor a
	ld [bc], a
	pop af
	push af
	call DeleteObjectStruct
.next
	pop af
	inc a
	cp 14 ; past the last old fixed rock
	jr c, .loop
	ret

TrainingFallsStone1Script:
	farsjump MortarStone1Far

TrainingFallsStone2Script:
	farsjump MortarStone2Far

TrainingFallsStone3Script:
	farsjump MortarStone3Far

TrainingFallsSignScript:
	farsjump MortarSignFar

TrainingFallsKiyoScript:
	farsjump MortarKiyoMatFar

TrainingFallsMachopScript:
	farsjump MortarMachopFar

TrainingFallsRockText:
	text "A rock that does"
	line "not mean to move."
	cont "Some rocks are"
	cont "walls."
	done

TrainingFallsTiles:
	farsjump MortarTilesFar
