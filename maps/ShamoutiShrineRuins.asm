ShamoutiShrineRuins_MapScriptHeader:
	def_scene_scripts

	def_callbacks
	callback MAPCALLBACK_OBJECTS, ShamoutiShrineLawrenceCallback

	def_warp_events
	warp_event  2, 18, NOISY_FOREST, 3
	warp_event  2, 19, NOISY_FOREST, 4

	def_coord_events

	def_bg_events
	bg_event  7, 10, BGEVENT_ITEM + MAX_REVIVE, EVENT_SHAMOUTI_SHRINE_RUINS_HIDDEN_MAX_REVIVE

	def_object_events
	object_event  8, 11, SPRITE_LAWRENCE, SPRITEMOVEDATA_SPINRANDOM_SLOW, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, ShamoutiShrineRuinsLawrenceScript, EVENT_LAWRENCE_SHAMOUTI_SHRINE_RUINS
	object_event 10, 17, SPRITE_GRAMPS, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, ShamoutiShrineKeeper, -1
	object_event 14, 13, SPRITE_MELODY, SPRITEMOVEDATA_WALK_UP_DOWN, 2, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, ShamoutiShrineMelody, -1
	itemball_event  4, 27, RARE_CANDY, 1, EVENT_SHAMOUTI_SHRINE_RUINS_RARE_CANDY
	; Link Edition: the guardians and Lugia, seen only in the restoration scene
	object_event  7, 13, SPRITE_MON_ICON, SPRITEMOVEDATA_POKEMON, 0, ARTICUNO, -1, PAL_MON_BLUE, OBJECTTYPE_SCRIPT, PLAIN_FORM, ObjectEvent, EVENT_POST_RED_PERSON_HIDDEN
	object_event 10, 12, SPRITE_MON_ICON, SPRITEMOVEDATA_POKEMON, 0, ZAPDOS, -1, PAL_MON_YELLOW, OBJECTTYPE_SCRIPT, PLAIN_FORM, ObjectEvent, EVENT_POST_RED_PERSON_HIDDEN
	object_event 13, 13, SPRITE_MON_ICON, SPRITEMOVEDATA_POKEMON, 0, MOLTRES, -1, PAL_MON_RED, OBJECTTYPE_SCRIPT, PLAIN_FORM, ObjectEvent, EVENT_POST_RED_PERSON_HIDDEN
	object_event 10, 13, SPRITE_BIG_LUGIA, SPRITEMOVEDATA_BIG_LUGIA, 0, 0, -1, PAL_NPC_ENV_WHITE, OBJECTTYPE_SCRIPT, 0, ObjectEvent, EVENT_POST_RED_PERSON_HIDDEN

	object_const_def
	const SHAMOUTISHRINERUINS_LAWRENCE
	const SHAMOUTISHRINERUINS_KEEPER
	const SHAMOUTISHRINERUINS_MELODY
	const SHAMOUTISHRINERUINS_RARE_CANDY
	const SHAMOUTISHRINERUINS_ARTICUNO
	const SHAMOUTISHRINERUINS_ZAPDOS
	const SHAMOUTISHRINERUINS_MOLTRES
	const SHAMOUTISHRINERUINS_LUGIA

ShamoutiShrineLawrenceCallback:
	setevent EVENT_POST_RED_PERSON_HIDDEN ; (the scene's guardians and Lugia)
	checkevent EVENT_BEAT_LAWRENCE
	iftruefwd .Hide
	checkevent EVENT_GOT_MYSTICTICKET_FROM_RED
	iffalsefwd .Done
	appear SHAMOUTISHRINERUINS_LAWRENCE
.Done:
	endcallback
.Hide:
	disappear SHAMOUTISHRINERUINS_LAWRENCE
	endcallback

ShamoutiShrineRuinsLawrenceScript:
	checkevent EVENT_GOT_MYSTICTICKET_FROM_RED
	iffalsefwd .Battle
	scall ShamoutiCheckBeacons
	iffalse_jumptextfaceplayer .Waiting
.Battle:
	special Special_FadeOutMusic
	pause 15
	; Link Edition: a storm gathers over the shrine while he speaks
	; (engine/events/cinematic.asm); the light is back for the battle
	scene_begin
	scene_tint TINT_DARK
	playsound SFX_THUNDER_OW
	scene_flash 1
	scene_tint TINT_DARK
	playmusic MUSIC_ZINNIA_ENCOUNTER_ORAS
	showtextfaceplayer .SeenText
	scene_end_keep_music
	winlosstext .BeatenText, 0
	setlasttalked SHAMOUTISHRINERUINS_LAWRENCE
	loadtrainer LAWRENCE, 1
	startbattle
	dontrestartmapmusic
	reloadmapafterbattle
	special DeleteSavedMusic
	playmusic MUSIC_ZINNIA_ENCOUNTER_ORAS
	opentext
	writetext .AfterText
	promptbutton
	scall ShamoutiGiveSilverWing
	closetext
	readvar VAR_FACING
	ifequalfwd UP, .up
	ifequalfwd DOWN, .down
	ifequalfwd LEFT, .left
.right
	turnobject SHAMOUTISHRINERUINS_LAWRENCE, RIGHT
	sjumpfwd .continue
.up
	turnobject SHAMOUTISHRINERUINS_LAWRENCE, UP
	sjumpfwd .continue
.down
	turnobject SHAMOUTISHRINERUINS_LAWRENCE, DOWN
	sjumpfwd .continue
.left
	turnobject SHAMOUTISHRINERUINS_LAWRENCE, LEFT
.continue
	pause 40
	showtextfaceplayer .GoodbyeText
	playsound SFX_WARP_TO
	special Special_FadeBlackQuickly
	special Special_ReloadSpritesNoPalettes
	disappear SHAMOUTISHRINERUINS_LAWRENCE
	waitsfx
	special Special_FadeInQuickly
	setevent EVENT_BEAT_LAWRENCE
	playmapmusic
	checkevent EVENT_GOT_MYSTICTICKET_FROM_RED
	iftrue ShamoutiRestoreBeacons
	end

.Waiting:
	text "Lawrence: The sea"
	line "won't answer."
	para "Help the keeper"
	line "light the towers."
	cont "Then talk to me."
	done

.SeenText:
	text "Lawrence: I sought"
	line "across many"

	para "regions to catch"
	line "Articuno, Zapdos,"
	cont "and Moltres."

	para "Without the"
	line "complete set, I"

	para "cannot awaken the"
	line "guardian of the"
	cont "sea…"

	para "You're going to"
	line "help me complete"
	cont "my collection!"
	done

.BeatenText:
	text "Unbelievable."
	line "You beat my legen-"
	cont "dary collection…"
	done

.AfterText:
	text "Lawrence: I rang"
	line "each beacon alone"
	cont "to lure each bird."
	para "Ships lost their"
	line "way. I blamed the"
	cont "storm until now."
	para "Your team listened"
	line "even when it could"
	cont "have walked away."
	para "I can't collect"
	line "that, can I?"
	done

.GoodbyeText:
	text "I'm going to the"
	line "harbor. I owe a"
	cont "few people there"
	cont "an explanation."
	done

ShamoutiGiveSilverWing:
	checkkeyitem SILVER_WING
	iftrue DoNothingScript
	verbosegivekeyitem SILVER_WING
	writetext .WingText
	promptbutton
	end

.WingText:
	text "That's a feather"
	line "from the guardian."
	para "Bring it to the"
	line "Whirl Islands if"
	cont "you wish to meet."
	done

ShamoutiShrineKeeper:
	checkevent EVENT_GOT_MYSTICTICKET_FROM_RED
	iffalse_jumptextfaceplayer ShamoutiShrineRuinsGrampsText
	faceplayer
	checkevent EVENT_RESTORED_SHAMOUTI_BEACONS
	iftrue_jumptext .Calm
	checkevent EVENT_HEARD_SHAMOUTI_BEACONS
	iftruefwd .Check
	setevent EVENT_HEARD_SHAMOUTI_BEACONS
	scene_title .Title
	callasm SetCurrentWeather
	jumptext .Start

.Title:
	db "THE POWER OF ONE@"
.Check:
	scall ShamoutiCheckBeacons
	iffalse_jumptext .Pending
	checkevent EVENT_BEAT_LAWRENCE
	iftrue ShamoutiRestoreBeacons
	jumptext .Lawrence

.Start:
	text "The old ferry"
	line "lights went dark."
	para "Melody says all"
	line "three must shine"
	cont "to calm this sea."
	para "Surf along the"
	line "coast. On each"
	cont "peak is a tower."
	para "Fire, Ice and"
	line "Lightning. Start"
	cont "with any of them."
	done
.Pending:
	text "I can see some of"
	line "the colors. The"
	cont "rest are dark."
	para "Your map shows"
	line "which towers need"
	cont "a visit."
	done
.Lawrence:
	text "All three lights!"
	line "Lawrence is by"
	cont "the upper steps."
	para "Ask him why he"
	line "put them out."
	done
.Calm:
	text "The first ferry"
	line "back sounded its"
	cont "horn all the way."
	done

ShamoutiShrineMelody:
	checkevent EVENT_GOT_MYSTICTICKET_FROM_RED
	iffalse_jumptextfaceplayer ShamoutiShrineRuinsLadyText
	checkevent EVENT_RESTORED_SHAMOUTI_BEACONS
	iftrue_jumptextfaceplayer .After
	jumpthistextfaceplayer

	text "I'm Melody. See"
	line "the three marks"
	cont "on the old shrine?"
	para "Three lights make"
	line "one channel. Out"
	cont "there, that means"
	cont "the way home."
	para "The guardian only"
	line "hears our song if"
	cont "the lights meet."
	para "Ask the keeper"
	line "where to look."
	done
.After:
	text "Melody: That's the"
	line "first song I ever"
	cont "finished without"
	cont "losing my breath."
	done

ShamoutiCheckBeacons:
	checkevent EVENT_TUNED_FIRE_BEACON
	iffalse DoNothingScript
	checkevent EVENT_TUNED_ICE_BEACON
	iffalse DoNothingScript
	checkevent EVENT_TUNED_LIGHTNING_BEACON
	end

ShamoutiBeaconHandoff:
	scall ShamoutiCheckBeacons
	iftrue_jumptext .Return
	end

.Return:
	text "All three beams"
	line "meet over the sea."
	para "Return to the"
	line "Shamouti shrine."
	done

ShamoutiSilentBeaconText:
	text "An unlit beacon."
	para "Three symbols are"
	line "cut into its base."
	done

ShamoutiTunedBeaconText:
	text "The beacon sends"
	line "a steady beam over"
	cont "the water."
	done

ShamoutiRestoreBeacons:
	setevent EVENT_RESTORED_SHAMOUTI_BEACONS
	; Phase 2 Batch 2 (docs/cinematic-phase2-power-of-one.md): the climax plays in the live plaza with the player on screen throughout. The storm gathers
	; in stages, each legendary crosses the real map in turn (engine/events/flyby.asm: its own colors, shadow and element), Melody's song turns the storm
	; blue, the ground floods into a pond and Lugia rises out of it, the storm unwinds, the pond goes back and the creatures return.
	scene_begin
	callasm FlightHideInit
	musicfadeout MUSIC_NONE, 8
	; ---- A. the gathering storm: a gust, rain, the light going, thunder, a far cry; the people look up and the creatures slip away, one after another
	pause 24
	playsound SFX_WHIRLWIND
	turnobject SHAMOUTISHRINERUINS_KEEPER, UP
	pause 20
	scene_weather OW_WEATHER_RAIN
	scene_tint TINT_DARK
	scene_mobs_leave
	pause 30
	showemote EMOTE_SHOCK, SHAMOUTISHRINERUINS_MELODY, 15
	turnobject SHAMOUTISHRINERUINS_MELODY, UP
	playsound SFX_THUNDER_OW
	earthquake 14
	scene_mobs_leave
	pause 20
	scene_weather OW_WEATHER_THUNDERSTORM
	scene_tint TINT_DARK
	cry ARTICUNO ; (far off, beyond the sea)
	waitsfx
	scene_mobs_leave
	pause 16
	playsound SFX_THUNDER_OW
	scene_flash 1
	scene_tint TINT_DARK
	scene_mobs_leave
	cry MOLTRES
	waitsfx
	scene_mobs_leave
	pause 10
	scene_mobs_leave
	earthquake 18
	; ---- B. the birds, each in its own light (the rain stops while one crosses: the sprites it needs are the rain's; the storm returns between passes)
	playmusic MUSIC_SUMMONING_DANCE_HGSS
	scene_weather OW_WEATHER_NONE
	pause 24 ; (the last of the rain clears out of the sprite budget before the pass)
	scene_tint TINT_BLUE ; Articuno: cold and graceful, from the right (a tint, then a little dark: a cold light, not a blue screen)
	scene_tint TINT_DARK
	scene_flyby 2
	scene_weather OW_WEATHER_THUNDERSTORM
	scene_tint TINT_DARK
	playsound SFX_THUNDER_OW
	scene_flash 1
	scene_tint TINT_DARK
	earthquake 12
	scene_weather OW_WEATHER_NONE
	pause 24
	scene_tint TINT_RED ; Moltres: a low slow sweep, the plaza lit orange, embers falling
	scene_tint TINT_DARK
	scene_flyby 0
	scene_weather OW_WEATHER_THUNDERSTORM
	scene_tint TINT_DARK
	playsound SFX_THUNDER_OW
	scene_flash 2
	scene_tint TINT_DARK
	scene_weather OW_WEATHER_NONE
	pause 24
	scene_tint TINT_GOLD ; Zapdos: fast, sharp turns, thunder at every corner
	scene_tint TINT_DARK
	scene_flyby 1
	scene_weather OW_WEATHER_THUNDERSTORM
	scene_tint TINT_DARK
	earthquake 16
	showtext .Guardians
	; ---- C. Melody's song: she steps forward and faces the sea; the music comes in; the storm answers by easing, step by step, to rain, and the light goes blue
	turnobject SHAMOUTISHRINERUINS_MELODY, DOWN
	pause 14
	playmusic MUSIC_LUGIAS_SONG_2000
	pause 40
	scene_weather OW_WEATHER_RAIN
	scene_restore ; (the storm's dark lifts a little: the song is calmer than the storm)
	scene_tint TINT_BLUE
	pause 50
	showtext .Song
	pause 20
	; ---- D. the ground floods and Lugia rises out of the pond
	setval 1
	callasm ShamoutiPool
	playsound SFX_SURF
	earthquake 10
	pause 26
	setval 2
	callasm ShamoutiPool
	playsound SFX_SURF
	earthquake 14
	pause 26
	setval 3
	callasm ShamoutiPool
	playsound SFX_SURF
	earthquake 20
	scene_weather OW_WEATHER_NONE
	pause 24
	; Lugia is the game's own big Lugia object (SPRITE_BIG_LUGIA: it beats its wings by itself); it comes up out of the pond one step at a time, the water's ripples,
	; spray and a shadow from the effects passes (engine/events/flyby.asm) around it
	scene_place SHAMOUTISHRINERUINS_LUGIA, -1, -2
	appear SHAMOUTISHRINERUINS_LUGIA
	earthquake 16
	scene_flyby 3
	cry LUGIA
	; (an object takes its place when it appears: it hops up the pond a step at a time, the water answering at each step)
	disappear SHAMOUTISHRINERUINS_LUGIA
	scene_place SHAMOUTISHRINERUINS_LUGIA, -1, -3
	appear SHAMOUTISHRINERUINS_LUGIA
	earthquake 14
	pause 10
	scene_flyby 5
	pause 20
	scene_flyby 4
	pause 24
	scene_flyby 4
	pause 24
	scene_flyby 4
	waitsfx
	; ---- E. balance: the birds answer one after another from far off, each fainter than the one before, as the sea goes still
	cry ARTICUNO
	earthquake 12
	waitsfx
	pause 14
	cry ZAPDOS
	earthquake 8
	waitsfx
	pause 14
	cry MOLTRES
	earthquake 4
	waitsfx
	scene_tint TINT_WHITE ; the light rises over a moment
	pause 24
	scene_restore
	showtext .Lugia
	disappear SHAMOUTISHRINERUINS_LUGIA
	scene_place SHAMOUTISHRINERUINS_LUGIA, -1, -4
	appear SHAMOUTISHRINERUINS_LUGIA
	pause 10
	disappear SHAMOUTISHRINERUINS_LUGIA
	scene_place SHAMOUTISHRINERUINS_LUGIA, -1, -5
	appear SHAMOUTISHRINERUINS_LUGIA
	pause 10
	disappear SHAMOUTISHRINERUINS_LUGIA
	; ---- F. the aftermath: the pond goes back, the creatures come home
	setval 0
	callasm ShamoutiPool
	playsound SFX_SURF
	scene_mobs_return
	pause 20
	scene_mobs_return
	pause 20
	scene_mobs_return
	pause 20
	scene_mobs_return
	scene_mobs_return_all
	showtext .Calm
	opentext
	scall ShamoutiGiveSilverWing
	closetext
	scene_end ; (the map's music back, and its own weather: the storm is over)
	end

.Guardians:
	text "Three shapes wheel"
	line "through the storm,"
	cont "fire, ice and"
	cont "lightning."
	para "The sea itself"
	line "seems to answer."
	done

.Lugia:
	text "Lugia! The guard-"
	line "ian of the sea"
	cont "rises between the"
	cont "lights."
	para "The three calm as"
	line "it sings."
	done

.Song:
	text "Melody's song"
	line "carries out where"
	cont "the lights meet."
	para "Something huge"
	line "passes underneath."
	done
.Calm:
	text "The waves settle."
	para "A ferry sounds its"
	line "horn beyond the"
	cont "reef, then turns"
	cont "toward the lights."
	done

ShamoutiShrineRuinsGrampsText:
	text "This shrine was"
	line "magnificent when"
	cont "I was a child."

	para "But alas, it was"
	line "wrecked by a storm"
	cont "many years ago."

	para "The storm threat-"
	line "ened the entire"
	cont "island, but we"

	para "were protected by"
	line "the Guardian of"
	cont "the Seas."

	para "Every year, I give"
	line "thanks in honor"

	para "of the great"
	line "#mon who kept"
	cont "us safe."
	done

ShamoutiShrineRuinsLadyText:
	text "I simply had to"
	line "stop at Shamouti"

	para "Island on my"
	line "world tour."

	para "Apparently there's"
	line "a talking #mon"
	cont "here somewhere."
	done
