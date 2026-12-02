Route29_MapScriptHeader:
	def_scene_scripts
	scene_const SCENE_ROUTE29_NOOP
	scene_const SCENE_ROUTE29_CATCH_TUTORIAL

	def_callbacks
	callback MAPCALLBACK_OBJECTS, Route29Tuscany
	callback MAPCALLBACK_TILES, Route29Rainbow

	def_warp_events
	warp_event 27,  1, ROUTE_29_46_GATE, 3

	def_coord_events
	coord_event 53,  8, SCENE_ROUTE29_CATCH_TUTORIAL, Route29Tutorial1
	coord_event 53,  9, SCENE_ROUTE29_CATCH_TUTORIAL, Route29Tutorial2

	def_bg_events
	bg_event 51,  7, BGEVENT_JUMPTEXT, Route29Sign1Text
	bg_event  3,  5, BGEVENT_JUMPTEXT, Route29Sign2Text
	bg_event 23,  4, BGEVENT_JUMPTEXT, Route29AdvancedTipsSignText

	def_object_events
	object_event 50, 12, SPRITE_LYRA, SPRITEMOVEDATA_SPINRANDOM_SLOW, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, ObjectEvent, EVENT_LYRA_ROUTE_29
	object_event 29, 12, SPRITE_POKEFAN_F, SPRITEMOVEDATA_SPINRANDOM_SLOW, 0, 0, -1, PAL_NPC_PURPLE, OBJECTTYPE_SCRIPT, 0, TuscanyScript, EVENT_ROUTE_29_TUSCANY_OF_TUESDAY
	object_event 27, 16, SPRITE_SCHOOLBOY, SPRITEMOVEDATA_WALK_UP_DOWN, 1, 0, -1, PAL_NPC_GREEN, OBJECTTYPE_COMMAND, jumptextfaceplayer, Route29YoungsterText, -1
	object_event 15, 11, SPRITE_TEACHER, SPRITEMOVEDATA_WALK_LEFT_RIGHT, 0, 1, -1, 0, OBJECTTYPE_COMMAND, jumptextfaceplayer, Route29TeacherText, -1
	cuttree_event 30,  9, EVENT_ROUTE_29_CUT_TREE_1
	cuttree_event 21, 11, EVENT_ROUTE_29_CUT_TREE_2
	fruittree_event 12,  2, FRUITTREE_ROUTE_29, ORAN_BERRY, PAL_NPC_BLUE
	object_event 25,  3, SPRITE_FAT_GUY, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_COMMAND, jumptextfaceplayer, Route29FisherText, -1
	object_event 13,  4, SPRITE_COOL_DUDE, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_RED, OBJECTTYPE_SCRIPT, 0, Route29CooltrainerMScript, -1
	itemball_event 48,  2, POTION, 1, EVENT_ROUTE_29_POTION
	object_event 40,  8, SPRITE_BIG_HO_OH, SPRITEMOVEDATA_BIG_HO_OH, 0, 0, -1, PAL_NPC_RED, OBJECTTYPE_SCRIPT, 0, ObjectEvent, EVENT_ROUTE_29_HOOH
	object_event 48, 10, SPRITE_SCENE_PROPS, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, Route29FeatherScript, EVENT_ROUTE_29_FEATHER

	object_const_def
	const ROUTE29_LYRA
	const ROUTE29_TUSCANY
	const_skip 8 ; the schoolboy, teacher, two cut trees, the fruit tree, two more people and the Potion
	const ROUTE29_HOOH
	const ROUTE29_FEATHER

Route29Rainbow:
	; while the day's rainbow is up, the arch's blocks are switched to their variants (engine/events/rainbow.asm)
	callasm ApplyRainbowBlocks
	endcallback

Route29DawnObjects:
	; Ho-Oh is only ever there during the dawn scene
	disappear ROUTE29_HOOH
	; The feather lies in the grass from the dawn sighting until it is picked up. A save from before the
	; sighting existed shows it as soon as the catching tutorial is behind it.
	advatleast ADVC_FEATHER, 1
	iftruefwd .NoFeather
	advflagcheck ADVF_DAWN_SEEN
	iftruefwd .Feather
	checkevent EVENT_LEARNED_TO_CATCH_POKEMON
	iftruefwd .Feather
	checkevent EVENT_NEVER_LEARNED_TO_CATCH_POKEMON
	iftruefwd .Feather
.NoFeather:
	disappear ROUTE29_FEATHER
	endcallback

.Feather:
	appear ROUTE29_FEATHER
	endcallback

Route29DawnScene:
	; Lyra was about to leave. The light warms; something is overhead. Ho-Oh crosses the real route (engine/events/flight.asm: Ho-Oh, its shadow
	; across the road, a sparkle trail, a rainbow behind it, and the Rainbow Feather letting go of it); the route keeps a rainbow's light for the day.
	; (The full-screen sky version of this scene is kept: scene_sky, engine/events/sky_shot.asm, docs/cinematic-phase2-ho-oh.md.)
	scene_begin
	special Special_FadeOutMusic
	pause 30
	turnobject ROUTE29_LYRA, UP
	showemote EMOTE_SHOCK, ROUTE29_LYRA, 15
	showtext Route29DawnLyraText1
	; the light turns gold, and the two of them look up; the creatures of the road slip out of sight one by one (the sprite budget)
	callasm FlightHideInit
	scene_tint TINT_GOLD
	turnobject PLAYER, UP
	scene_mobs_leave
	pause 8
	scene_mobs_leave
	pause 8
	scene_mobs_leave
	pause 8
	scene_mobs_leave
	; the first sign: a gust, and the two turn toward where it comes from
	playsound SFX_WHIRLWIND
	turnobject ROUTE29_LYRA, RIGHT
	turnobject PLAYER, RIGHT
	showemote EMOTE_SHOCK, PLAYER, 15
	pause 15
	; the feather's resting place, for when it lands
	scene_place ROUTE29_FEATHER, -2, 1
	scene_flight
	appear ROUTE29_FEATHER
	; it is gone over the edge of the screen; the two watch it go
	turnobject ROUTE29_LYRA, LEFT
	turnobject PLAYER, LEFT
	pause 40
	; the route keeps a rainbow's light for the rest of the day (a daily flag): the arch that was just drawn is written into the world's data, and the
	; palettes the scene goes back to include the arch's and the wash (engine/events/rainbow.asm, ApplyRainbowWash)
	setflag ENGINE_RAINBOW_DAY
	callasm RainbowCommit
	scene_reload_map
	scene_restore
	; and the road's creatures come back as the light does, one by one
	scene_mobs_return
	pause 10
	scene_mobs_return
	pause 10
	scene_mobs_return
	pause 10
	scene_mobs_return
	showemote EMOTE_SHOCK, ROUTE29_LYRA, 15
	pause 15
	turnobject PLAYER, DOWN
	turnobject ROUTE29_LYRA, DOWN
	showtext Route29DawnLyraText2
	advflagset ADVF_DAWN_SEEN
	advflagset ADVF_NOTE_FIRST_LIGHT
	advflagset ADVF_NOTE_LYRA_SAW
	scene_end
	applymovement ROUTE29_LYRA, LyraMovementData3
	disappear ROUTE29_LYRA
	sjumpfwd Route29DawnDone

Route29FeatherFallsMovement:
	fix_facing ; (the feather stays a feather, not the prop that faces down)
	slow_step_down
	slow_step_down
	slow_step_down
	remove_fixed_facing
	step_end

Route29FeatherScript:
	opentext
	writetext Route29FeatherText
	playsound SFX_KEY_ITEM
	waitsfx
	showemote EMOTE_SPARKLE, PLAYER, 15
	writetext Route29FeatherGotText
	waitbutton
	closetext
	advraise ADVC_FEATHER, 1
	advflagset ADVF_NOTE_FEATHER
	disappear ROUTE29_FEATHER
	end

Route29Tuscany:
	checkevent EVENT_TALKED_TO_MOM_AFTER_MYSTERY_EGG_QUEST
	iffalsefwd .TuscanyDisappears
	readvar VAR_WEEKDAY
	ifequalfwd TUESDAY, .TuscanyAppears
.TuscanyDisappears:
	disappear ROUTE29_TUSCANY
	sjump Route29DawnObjects

.TuscanyAppears
	appear ROUTE29_TUSCANY
	sjump Route29DawnObjects ; (only the first callback of a kind runs, so Tuscany's goes on to the dawn objects)

Route29Tutorial1:
	turnobject ROUTE29_LYRA, UP
	showemote EMOTE_SHOCK, ROUTE29_LYRA, 15
	special Special_FadeOutMusic
	playmusic MUSIC_LYRA_ENCOUNTER_HGSS
	pause 15
	applymovement ROUTE29_LYRA, LyraMovementData1a
	turnobject PLAYER, LEFT
	opentext
	writetext CatchingTutorialIntroText
	yesorno
	iffalsefwd Route29RefusedTutorial
	closetext
	follow ROUTE29_LYRA, PLAYER
	applymovement ROUTE29_LYRA, LyraMovementData1b
	sjumpfwd Route29TutorialScript

Route29Tutorial2:
	turnobject ROUTE29_LYRA, UP
	showemote EMOTE_SHOCK, ROUTE29_LYRA, 15
	special Special_FadeOutMusic
	playmusic MUSIC_LYRA_ENCOUNTER_HGSS
	pause 15
	applymovement ROUTE29_LYRA, LyraMovementData2a
	turnobject PLAYER, LEFT
	opentext
	writetext CatchingTutorialIntroText
	yesorno
	iffalsefwd Route29RefusedTutorial
	closetext
	follow ROUTE29_LYRA, PLAYER
	applymovement ROUTE29_LYRA, LyraMovementData2b
Route29TutorialScript:
	stopfollow
	loadwildmon PIDGEY, 5
	catchtutorial BATTLETYPE_TUTORIAL
	special DeleteSavedMusic
	playmusic MUSIC_LYRA_DEPARTURE_HGSS
	turnobject ROUTE29_LYRA, UP
	opentext
	writetext CatchingTutorialDebriefText
Route29FinishTutorial:
	promptbutton
	; Finish the tutorial even if the Bag cannot fit the bonus balls.
	verbosegiveitems_unsafe POKE_BALL, 5
	writetext CatchingTutorialGoodbyeText
	waitbutton
	closetext
	advflagcheck ADVF_DAWN_SEEN
	iftruefwd .NoDawn
	sjump Route29DawnScene
.NoDawn:
	applymovement ROUTE29_LYRA, LyraMovementData3
	disappear ROUTE29_LYRA
Route29DawnDone:
	setscene SCENE_ROUTE29_NOOP
	setevent EVENT_LEARNED_TO_CATCH_POKEMON
	playmusic MUSIC_ROUTE_29
	end

Route29RefusedTutorial:
	setevent EVENT_NEVER_LEARNED_TO_CATCH_POKEMON
	writetext CatchingTutorialRefusedText
	sjump Route29FinishTutorial

Route29CooltrainerMScript:
	checktime (1 << EVE) | (1 << NITE)
	iftrue_jumptextfaceplayer Text_WaitingForMorning
	jumpthistextfaceplayer

	text "I'm waiting for"
	line "#mon that"

	para "appear only in"
	line "the evening or"
	cont "at night."
	done

TuscanyScript:
	checkevent EVENT_GOT_SILK_SCARF_FROM_TUSCANY
	iftrue_jumptextfaceplayer TuscanyTuesdayText
	faceplayer
	opentext
	readvar VAR_WEEKDAY
	ifnotequal TUESDAY, TuscanyNotTuesdayScript
	checkevent EVENT_MET_TUSCANY_OF_TUESDAY
	iftruefwd .MetTuscany
	writetext MeetTuscanyText
	promptbutton
	setevent EVENT_MET_TUSCANY_OF_TUESDAY
.MetTuscany:
	writetext TuscanyGivesGiftText
	promptbutton
	verbosegiveitem SILK_SCARF, iffalse_endtext
	setevent EVENT_GOT_SILK_SCARF_FROM_TUSCANY
	jumpthisopenedtext

	text "Tuscany: Wouldn't"
	line "you agree that it"
	cont "is most elegant?"

	para "It strengthens"
	line "Normal-type moves."

	para "I am certain it"
	line "will be of use."
	done

TuscanyNotTuesdayScript:
	jumpthisopenedtext

	text "Tuscany: Today is"
	line "not Tuesday. That"
	cont "is unfortunate…"
	done

LyraMovementData1a:
	step_up
LyraMovementData2a:
	step_up
	step_up
	step_up
	step_right
	step_right
	step_end

LyraMovementData1b:
	step_left
	step_left
	step_down
	step_down
	step_down
	step_down
	step_end

LyraMovementData2b:
	step_left
	step_left
	step_down
	step_down
	step_down
	step_end

LyraMovementData3:
	step_left
	step_left
	step_left
	step_left
	step_left
	step_end

CatchingTutorialIntroText:
	text "Lyra: <PLAYER>!"

	para "You can catch wild"
	line "#mon with #"

	para "Balls. Follow me"
	line "and I'll show you!"
	done

CatchingTutorialDebriefText:
	text "Lyra: See? Just"
	line "like that!"

	para "If you weaken them"
	line "first, #mon are"
	cont "easier to catch."

	para "I'll give you"
	line "these. Good luck!"
	done

CatchingTutorialRefusedText:
	text "Aww… I wanted to"
	line "show off my cap-"
	cont "turing skills a"
	cont "little…"

	para "Anyway, I'll give"
	line "you these."
	cont "Good luck!"
	done

CatchingTutorialGoodbyeText:
	text "Lyra: See you!"
	done

Route29YoungsterText:
	text "Yo. How are your"
	line "#mon?"

	para "If they're weak"
	line "and not ready for"

	para "battle, keep out"
	line "of the grass."
	done

Route29TeacherText:
	text "See those ledges?"
	line "It's scary to jump"
	cont "off them."

	para "But you can go to"
	line "New Bark without"

	para "walking through"
	line "the grass."
	done

Route29FisherText:
	text "I wanted to take a"
	line "break, so I saved"

	para "to record my"
	line "progress."
	done


Text_WaitingForMorning:
	text "I'm waiting for"
	line "#mon that"

	para "appear only in the"
	line "morning."
	done

MeetTuscanyText:
	text "Tuscany: I do be-"
	line "lieve that this is"

	para "the first time"
	line "we've met?"

	para "Please allow me to"
	line "introduce myself."

	para "I am Tuscany of"
	line "Tuesday."
	done

TuscanyGivesGiftText:
	text "By way of intro-"
	line "duction, please"

	para "accept this gift,"
	line "a Silk Scarf."
	done


TuscanyTuesdayText:
	text "Tuscany: Have you"
	line "met Monica, my"
	cont "older sister?"

	para "Or my younger"
	line "brother, Wesley?"

	para "I am the second of"
	line "seven children."
	done


Route29Sign1Text:
	text "Route 29"

	para "New Bark Town -"
	line "Cherrygrove City"
	done

Route29Sign2Text:
	text "Route 29"

	para "Cherrygrove City -"
	line "New Bark Town"
	done

Route29AdvancedTipsSignText:
	text "Advanced Tips!"

	para "Press Down+B at"
	line "the title screen"

	para "to reset the"
	line "clock!"

	para "Press Left+B to"
	line "reset the initial"
	cont "game options!"
	done

Route29DawnLyraText1:
	text "Lyra: …Hey. Is it"
	line "just me, or did it"
	cont "get brighter?"
	done

Route29DawnLyraText2:
	text "Lyra: Did you SEE"
	line "that? A rainbow,"
	cont "and then…"

	para "Something huge."
	line "A bird, maybe?"

	para "Hey, look! Some-"
	line "thing fell over"
	cont "there!"

	para "I'm going to tell"
	line "my mom. You grab"
	cont "it!"
	done

Route29FeatherText:
	text "A feather lies in"
	line "the grass."

	para "It's longer than"
	line "your hand, and no"
	cont "single color."
	done

Route29FeatherGotText:
	text "<PLAYER> took the"
	line "RAINBOW FEATHER."

	para "You can hold it up"
	line "to the light from"
	cont "the Field Book."
	done

