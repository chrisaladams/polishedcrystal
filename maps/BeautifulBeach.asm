BeautifulBeach_MapScriptHeader:
	def_scene_scripts

	def_callbacks

	def_warp_events
	warp_event 11, 23, SEAGALLOP_FERRY_SHAMOUTI_GATE, 1
	warp_event 12, 23, SEAGALLOP_FERRY_SHAMOUTI_GATE, 1
	warp_event 27, 18, BEAUTIFUL_BEACH_VILLA, 1

	def_coord_events

	def_bg_events
	bg_event 14, 21, BGEVENT_JUMPTEXT, BeautifulBeachWelcomeSignText
	bg_event 29, 19, BGEVENT_JUMPTEXT, BeautifulBeachVillaSignText

	def_object_events
	object_event 11, 18, SPRITE_AROMA_LADY, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, 0, OBJECTTYPE_GENERICTRAINER, 3, GenericTrainerAromaLadyBryony, -1
	object_event 26, 26, SPRITE_SIGHTSEER_M, SPRITEMOVEDATA_SPINRANDOM_SLOW, 0, 0, -1, 0, OBJECTTYPE_GENERICTRAINER, 3, GenericTrainerSightseermJaska, -1
	object_event 33, 23, SPRITE_TAMER, SPRITEMOVEDATA_SPINRANDOM_FAST, 0, 0, -1, 0, OBJECTTYPE_GENERICTRAINER, 2, GenericTrainerTamerVince, -1
	object_event  5, 22, SPRITE_LADY, SPRITEMOVEDATA_SPINCLOCKWISE, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_GENERICTRAINER, 1, GenericTrainerSightseerfRosie, -1
	object_event 12, 13, SPRITE_SWIMMER_GIRL, SPRITEMOVEDATA_SPINCOUNTERCLOCKWISE, 0, 0, -1, PAL_NPC_DARK_GREEN, OBJECTTYPE_TRAINER, 2, TrainerSwimmerfRachel, -1
	object_event 27, 13, SPRITE_ARTIST, SPRITEMOVEDATA_STANDING_LEFT, 0, 0, -1, 0, OBJECTTYPE_GENERICTRAINER, 3, GenericTrainerArtistMarlene, -1
	itemball_event  6, 19, LUXURY_BALL, 1, EVENT_BEAUTIFUL_BEACH_LUXURY_BALL
	itemball_event 36, 20, FULL_RESTORE, 1, EVENT_BEAUTIFUL_BEACH_FULL_RESTORE
	fruittree_event -2, 13, FRUITTREE_SHAMOUTI_ISLAND, FIGY_BERRY, PAL_NPC_BROWN
	object_event 16, 18, SPRITE_RUDY, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_RED, OBJECTTYPE_SCRIPT, 0, OrangeCrewRudyScript, -1

BeautifulBeachWelcomeSignText:
	text "Welcome to"
	line "Shamouti Island!"

	para "The main island"
	line "is just west."
	done

BeautifulBeachVillaSignText:
	text "Island Villa"
	done

GenericTrainerAromaLadyBryony:
	generictrainer AROMA_LADY, BRYONY, EVENT_BEAT_AROMA_LADY_BRYONY, .SeenText, .BeatenText

	text "I am always in-"
	line "vigorated by the"
	cont "scents here."
	done

.SeenText:
	text "Tropical flowers,"
	line "a sea breeze…"

	para "Shamouti Island"
	line "is full of del-"
	cont "icious scents!"
	done

.BeatenText:
	text "Did the island's"
	line "scent inspire you"
	cont "to win?"
	done

GenericTrainerSightseermJaska:
	generictrainer SIGHTSEERM, JASKA, EVENT_BEAT_SIGHTSEERM_JASKA, .SeenText, .BeatenText

	text "I know it's silly,"
	line "but I feel safer"

	para "traveling with a"
	line "good-luck charm."
	done

.SeenText:
	text "My lucky socks"
	line "keep me safe dur-"
	cont "ing my travels."
	done

.BeatenText:
	text "They don't help"
	line "me win battles…"
	done

GenericTrainerTamerVince:
	generictrainer TAMER, VINCE, EVENT_BEAT_TAMER_VINCE, .SeenText, .BeatenText

	text "My #mon are"
	line "expertly tamed,"

	para "but I remain as"
	line "wild as ever!"
	done

.SeenText:
	text "My roaring spirit"
	line "shall never be"
	cont "tamed!"
	done

.BeatenText:
	text "Nyuh?! ROAR!"
	done

GenericTrainerSightseerfRosie:
	generictrainer SIGHTSEERF, ROSIE, EVENT_BEAT_SIGHTSEERF_ROSIE, .SeenText, .BeatenText

	text "Shamouti Island"
	line "has so much"
	cont "history!"

	para "I can't wait to"
	line "photograph it."
	done

.SeenText:
	text "The shrine, the"
	line "three temples,"
	cont "the old ruins…"
	cont "Where to first?"
	done

.BeatenText:
	text "I guess the #-"
	line "mon Center is"
	cont "first."
	done

TrainerSwimmerfRachel:
	trainer SWIMMERF, RACHEL, EVENT_BEAT_SWIMMERF_RACHEL, .SeenText, .BeatenText, 0, .Script, TRAINERPAL_DARK_SWIMMERF

.Script:
	endifjustbattled
	jumpthistextfaceplayer

	text "I could spend all"
	line "day in this water."
	done

.SeenText:
	text "White sand and"
	line "blue water…"

	para "Beautiful Beach"
	line "lives up to its"
	cont "nickname!"
	done

.BeatenText:
	text "You fight"
	line "beautifully!"
	done

GenericTrainerArtistMarlene:
	generictrainer ARTIST, MARLENE, EVENT_BEAT_ARTIST_MARLENE, .SeenText, .BeatenText

	text "The three primary"
	line "colors of paint"

	para "are red, blue,"
	line "and yellow."

	para "But for light"
	line "they're red, blue,"
	cont "and green."
	done

.SeenText:
	text "My Smeargle trio"
	line "can paint any"
	cont "scene!"
	done

.BeatenText:
	text "They couldn't win"
	line "a battle…"
	done

OrangeCrewRudyScript:
; Link Edition: the Orange League
	faceplayer
	opentext
	checkevent EVENT_GOT_MYSTICTICKET_FROM_RED
	iftruefwd .SeasonOpen
	farsjump OrangeLeagueClosed
.SeasonOpen:
	checkevent EVENT_BEAT_ORANGE_CREW_RUDY
	iftruefwd .Rematch
	closetext
	checkevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_8 ; (the card once a visit)
	iftruefwd .Titled
	setevent EVENT_TEMPORARY_UNTIL_MAP_RELOAD_8
	scene_title .CrewTitle
.Titled:
	opentext
	writetext .IntroText
	sjumpfwd .Confirm
.Rematch:
	farwritetext OrangeLeagueRematchText
.Confirm:
	yesorno
	iffalse_endtext
	loadmem wCupId, CUP_RUDY
	loadmem wCupFoeType, GRASS
	writetext .GrassText
	sjumpfwd .Pick
.FireRound:
	loadmem wCupFoeType, FIRE
	writetext .FireText
	sjumpfwd .Pick
.WaterRound:
	loadmem wCupFoeType, WATER
	writetext .WaterText
.Pick:
	promptbutton
	callasm CupSelectTeam
	ifequalfwd CUPTEAM_CANCEL, .Cancel
	ifnotequal CUPTEAM_OK, .WrongType
	closetext
	callasm CupBegin
	; (each round opens in its type's color: engine/events/cinematic.asm)
	readmem wCupFoeType
	ifequalfwd GRASS, .GrassBattle
	ifequalfwd FIRE, .FireBattle
	scene_begin
	scene_pulse TINT_BLUE
	scene_end
	loadtrainer RUDY_T, RUDY_WATER
	sjumpfwd .Battle
.GrassBattle:
	scene_begin
	scene_pulse TINT_GREEN
	scene_end
	loadtrainer RUDY_T, RUDY_GRASS
	sjumpfwd .Battle
.FireBattle:
	scene_begin
	scene_pulse TINT_RED
	scene_end
	loadtrainer RUDY_T, RUDY_FIRE
.Battle:
	winlosstext .BeatenText, .LossText
	loadvar VAR_BATTLETYPE, BATTLETYPE_CANLOSE
	startbattle
	reloadmap
	iftruefwd .Lost
	callasm CupEnd
	opentext
	readmem wCupFoeType
	ifequal GRASS, .FireRound
	ifequal FIRE, .WaterRound
	checkevent EVENT_BEAT_ORANGE_CREW_RUDY
	iftrue_jumpopenedtext .RematchWinText
	setevent EVENT_BEAT_ORANGE_CREW_RUDY
	writetext .BadgeText
	playsound SFX_GET_BADGE
	waitsfx
	promptbutton
	farscall OrangeCrewTally
	farscall GiveNextStoryLead
	endtext

.Cancel:
	endtext
.WrongType:
	writetext .WrongTypeText
	sjump .Pick
.Lost:
	callasm CupEnd
	jumptext .RetryText

.CrewTitle:
	db "ORANGE CREW: RUDY@"

.IntroText:
	text "Rudy: I'm Rudy of"
	line "the Orange Crew. I"
	cont "teach dancing here"
	cont "by the docks, and"
	cont "I battle the same"
	cont "way: with rhythm."
	para "Three solo rounds:"
	line "Grass, Fire,"
	cont "Water. Each at"
	cont "level 50. Pick one"
	cont "#mon of the"
	cont "right type each"
	cont "round. Win all"
	cont "three."
	para "Shall we dance?"
	done

.GrassText:
	text "Round one: the"
	line "Grass step. Pick a"
	cont "Grass #mon."
	done
.FireText:
	text "Round two: the"
	line "Fire step, hot and"
	cont "quick. Pick a"
	cont "Fire-type #mon."
	done
.WaterText:
	text "Final round: the"
	line "Water step, slow"
	cont "and long. Pick a"
	cont "Water #mon."
	done
.WrongTypeText:
	text "Wrong partner for"
	line "this step! Pick a"
	cont "#mon of the"
	cont "round's type."
	para "Eggs sit this one"
	line "out. They're still"
	cont "learning to dance."
	done
.BeatenText:
	text "Rudy: What"
	line "graceful footwork!"
	cont "I would applaud,"
	cont "but I'm still out"
	cont "of breath."
	done
.LossText:
	text "I take this round!"
	line "Rhythm wins, dear."
	done
.RetryText:
	text "Take a breather."
	para "We start again"
	line "from round one,"
	cont "any time."
	done
.RematchWinText:
	text "Three clean"
	line "rounds! You kept"
	cont "the beat, every"
	cont "beat."
	done

.BadgeText:
	text "<PLAYER> received"
	line "the Spike Shell"
	cont "Badge!"
	done

