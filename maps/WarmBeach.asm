WarmBeach_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events
	warp_event 15, 13, WARM_BEACH_SHACK, 1
	warp_event  8,  5, SHAMOUTI_TUNNEL, 2
	warp_event  3,  8, WARM_BEACH_HOUSE, 1

	def_coord_events
	coord_event  2, 25, SCENE_ALWAYS, CissyStartBuoy
	coord_event  3, 25, SCENE_ALWAYS, CissyStartBuoy
	coord_event  8, 25, SCENE_ALWAYS, CissyMiddleBuoy
	coord_event 12, 24, SCENE_ALWAYS, CissyFinishBuoy
	for x, 2, 14
		coord_event x, 23, SCENE_ALWAYS, CissyLeftCourse
	endr

	def_bg_events
	bg_event 17, 14, BGEVENT_JUMPTEXT, WarmBeachShackSignText
	bg_event 18, 20, BGEVENT_JUMPTEXT, WarmBeachShrineText
	bg_event 19, 20, BGEVENT_JUMPTEXT, WarmBeachShrineText
	bg_event  7, 20, BGEVENT_ITEM + PEARL, EVENT_WARM_BEACH_HIDDEN_PEARL

	def_object_events
	object_event 11,  8, SPRITE_SIGHTSEER_M, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, 0, OBJECTTYPE_GENERICTRAINER, 3, GenericTrainerSightseermGareth, -1
	object_event  4, 12, SPRITE_AROMA_LADY, SPRITEMOVEDATA_SPINCOUNTERCLOCKWISE, 0, 0, -1, 0, OBJECTTYPE_GENERICTRAINER, 2, GenericTrainerAromaLadyHolly, -1
	object_event 11, 14, SPRITE_COOL_DUDE, SPRITEMOVEDATA_WALK_LEFT_RIGHT, 0, 2, -1, PAL_NPC_GREEN, OBJECTTYPE_COMMAND, jumptextfaceplayer, WarmBeachCooltrainermText, -1
	object_event 22, 20, SPRITE_BATTLE_GIRL, SPRITEMOVEDATA_WALK_UP_DOWN, 2, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_COMMAND, jumptextfaceplayer, WarmBeachCooltrainerfText, -1
	object_event 17, 21, SPRITE_MON_ICON, SPRITEMOVEDATA_POKEMON, 0, SLOWKING, -1, PAL_MON_PINK, OBJECTTYPE_SCRIPT, PLAIN_FORM, WarmBeachSlowkingScript, -1
	object_event 11, 20, SPRITE_PICNICKER, SPRITEMOVEDATA_WANDER, 1, 1, -1, 0, OBJECTTYPE_SCRIPT, 0, WarmBeachLassScript, -1
	object_event  6, 23, SPRITE_LADY, SPRITEMOVEDATA_STANDING_DOWN, 0, 2, -1, PAL_NPC_BLUE, OBJECTTYPE_COMMAND, jumptextfaceplayer, WarmBeachLadyText, -1
	object_event  9, 21, SPRITE_CISSY, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, OrangeCrewCissyScript, -1

GenericTrainerSightseermGareth:
	generictrainer SIGHTSEERM, GARETH, EVENT_BEAT_SIGHTSEERM_GARETH, .SeenText, .BeatenText

	text "Even outside of"
	line "battle, these"

	para "items make memor-"
	line "able souvenirs."
	done

.SeenText:
	text "I just picked up"
	line "some useful items"

	para "from the outdoor"
	line "market!"
	done

.BeatenText:
	text "My items weren't"
	line "enough…"
	done

GenericTrainerAromaLadyHolly:
	generictrainer AROMA_LADY, HOLLY, EVENT_BEAT_AROMA_LADY_HOLLY, .SeenText, .BeatenText

	text "The sense of smell"
	line "is vital to living"
	cont "in nature."
	done

.SeenText:
	text "I am at one with"
	line "the aromas of"
	cont "nature."
	done

.BeatenText:
	text "Defeat has its"
	line "own scent…"
	done

WarmBeachCooltrainermText:
	text "There's a #mon"
	line "here that talks!"

	para "I would never be-"
	line "lieve it if I"

	para "hadn't seen it for"
	line "myself!"
	done

WarmBeachCooltrainerfText:
	text "I've been selected"
	line "as the festival"
	cont "maiden this year,"

	para "so I have to play"
	line "the melody of the"
	cont "Chosen One."

	para "I'm pretty nervous,"
	line "so I came here to"
	cont "practice."
	done

WarmBeachSlowkingScript:
	jumpthistext

	text "I could use"
	line "pants…"
	done

WarmBeachLassScript:
	faceplayer
	opentext
	checkflag ENGINE_SEASHORE_SHELL_BELL
	iftrue_jumpopenedtext .Text3
	writetext .Text1
	special PlaceMoneyTopRight
	yesorno
	iffalse_jumpopenedtext .Text4
	checkmoney YOUR_MONEY, 4000
	ifequalfwd HAVE_LESS, .NotEnoughMoney
	giveitem SHELL_BELL, iffalse_jumpopenedtext .Text6
	setflag ENGINE_SEASHORE_SHELL_BELL
	waitsfx
	playsound SFX_TRANSACTION
	takemoney YOUR_MONEY, 4000
	special PlaceMoneyTopRight
	jumpthisopenedtext

	text "One Shell Bell,"
	line "just for you!"
	done

.NotEnoughMoney:
	jumpthisopenedtext

	text "You don't have"
	line "enough money…"
	done

.Text1:
	text "I collect shells"
	line "off the beach and"

	para "turn them into"
	line "Shell Bells."

	para "People say their"
	line "chime is healing."

	para "They're ¥4000"
	line "each. Want one?"
	done

.Text3:
	text "I only made one"
	line "Shell Bell today…"
	done

.Text4:
	text "That's OK!"
	done

.Text6:
	text "You don't have"
	line "enough room…"
	done

WarmBeachLadyText:
	text "Those islands"
	line "across the water"

	para "are known as the"
	line "temples of Fire,"

	para "Ice, and Light-"
	line "ning."

	para "That's what this"
	line "brochure says,"

	para "but what are they"
	line "for?"
	done

WarmBeachShackSignText:
	text "Beach Shack"
	done

WarmBeachShrineText:
	text "It's a shrine"
	line "dedicated to the"

	para "Guardian of the"
	line "Seas."
	done

OrangeCrewCissyScript:
; Link Edition: the Orange League
	faceplayer
	opentext
	checkevent EVENT_GOT_MYSTICTICKET_FROM_RED
	iftruefwd .SeasonOpen
	farsjump OrangeLeagueClosed
.SeasonOpen:
	checkevent EVENT_BEAT_ORANGE_CREW_CISSY
	iftruefwd .Rematch
	checkevent EVENT_FINISHED_CISSYS_SURF_COURSE
	iffalsefwd .Course
	writetext .IntroText
	waitbutton
	closetext
	checkevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_8 ; (the card once a visit)
	iftruefwd .Titled
	setevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_8
	scene_title .CrewTitle
.Titled:
	scene_begin ; (the surf breaks around her)
	playsound SFX_SURF
	scene_pulse TINT_BLUE
	waitsfx
	scene_end
	winlosstext .BeatenText, 0
	loadtrainer CISSY_T, 1
	startbattle
	reloadmapafterbattle
	setevent EVENT_BEAT_ORANGE_CREW_CISSY
	opentext
	writetext .BadgeText
	playsound SFX_GET_BADGE
	waitsfx
	promptbutton
	farscall OrangeCrewTally
	farscall GiveNextStoryLead
	endtext

.Course:
	setevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	jumpopenedtext .CourseText

.Rematch:
	farwritetext OrangeLeagueRematchText
	yesorno
	iffalsefwd .No
	closetext
	winlosstext .BeatenText, 0
	loadtrainer CISSY_T, 1
	startbattle
	reloadmapafterbattle
	end

.No:
	closetext
	end

.CrewTitle:
	db "ORANGE CREW: CISSY@"

.IntroText:
	text "Cissy: Smooth"
	line "sailing! You read"
	cont "the sea like you"
	cont "were born in it."
	para "Now read my team."
	line "It's trickier than"
	cont "tide tables, and"
	cont "it bites."
	done

.CourseText:
	text "Cissy: I'm Cissy. I"
	line "teach the island's"
	cont "kids to read"
	cont "waves, and to"
	cont "laugh when they"
	cont "fall in."
	para "Surf at the west"
	line "end of this beach"
	cont "and start in the"
	cont "deep corner. Go"
	cont "south of the first"
	cont "buoy line, then"
	cont "north of the"
	cont "second."
	para "Stay in the water,"
	line "and finish at the"
	cont "east end. I'll be"
	cont "on shore, with"
	cont "towels."
	done

.BeatenText:
	text "Cissy: Ha! You"
	line "rode every wave."
	cont "My students will"
	cont "be unbearable"
	cont "about this."
	done

.BadgeText:
	text "<PLAYER> received"
	line "the Coral-Eye"
	cont "Badge!"
	done

CissyStartBuoy:
	checkevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	iffalsefwd CissyBuoyDone
	checkevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	iftruefwd CissyBuoyDone
	setevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	sjumpfwd CissyCheckpointCue

CissyMiddleBuoy:
	checkevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	iffalsefwd CissyBuoyDone
	checkevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	iftruefwd CissyBuoyDone
	setevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	sjumpfwd CissyCheckpointCue

CissyFinishBuoy:
	checkevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	iffalsefwd CissyBuoyDone
	setevent EVENT_FINISHED_CISSYS_SURF_COURSE
	clearevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_1
	clearevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	clearevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	scall CissyCheckpointCue
	deactivatefacing 16 ; let the splash play before opening the textbox
	jumpthistext

	text "Course clear!"
	para "Return to Cissy on"
	line "the beach."
	done

CissyCheckpointCue:
	playsound SFX_READ_TEXT
	callasm SpawnPlayerSplash
CissyBuoyDone:
	end

CissyLeftCourse:
	checkevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	iffalsefwd .Done
	clearevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_2
	clearevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_3
	jumpthistext

	text "Back on shore!"
	para "Restart the course"
	line "at the west end."
	done
.Done:
	end

