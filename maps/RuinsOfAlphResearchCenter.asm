RuinsOfAlphResearchCenter_MapScriptHeader:
	def_scene_scripts
	scene_script DoNothingScript, SCENE_RUINSOFALPHRESEARCHCENTER_NOOP
	scene_script RuinsOfAlphResearchCenterGetUnownDexScene, SCENE_RUINSOFALPHRESEARCHCENTER_GET_UNOWN_DEX

	def_callbacks
	callback MAPCALLBACK_OBJECTS, RuinsOfAlphResearchCenterMollyCallback

	def_warp_events
	warp_event  4,  7, RUINS_OF_ALPH_OUTSIDE, 7
	warp_event  5,  7, RUINS_OF_ALPH_OUTSIDE, 7

	def_coord_events

	def_bg_events
	bg_event  8,  5, BGEVENT_READ, RuinsOfAlphResearchCenterHaleNotes
	bg_event  5,  4, BGEVENT_READ, MapRuinsofAlphResearchCenterSignpost1Script
	bg_event  9,  1, BGEVENT_JUMPTEXT, RuinsOfAlphResearchCenterPrinterText_DoesntWork
	bg_event  7,  0, BGEVENT_JUMPTEXT, RuinsOfAlphResearchCenterProfSilktreePhotoText
	bg_event  1,  3, BGEVENT_READ, RuinsOfAlphResearchCenterFossilComputer

	def_object_events
	object_event  6,  5, SPRITE_SCIENTIST, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, RuinsOfAlphResearchCenterScientist1Script, -1
	object_event  7,  2, SPRITE_SCIENTIST, SPRITEMOVEDATA_WANDER, 1, 2, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, RuinsOfAlphResearchCenterScientist2Script, -1
	object_event  4,  5, SPRITE_SCIENTIST, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, RuinsOfAlphResearchCenterScientist3Script, EVENT_RUINS_OF_ALPH_RESEARCH_CENTER_SCIENTIST
	object_event  0,  4, SPRITE_SCIENTIST, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, PAL_NPC_BROWN, OBJECTTYPE_SCRIPT, 0, RuinsOfAlphResearchCenterScientist4Script, -1
	object_event  2,  2, SPRITE_MOLLY, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, RuinsOfAlphResearchCenterMollyScript, EVENT_POST_RED_PERSON_HIDDEN
	object_event  3,  3, SPRITE_SCIENTIST, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, RuinsOfAlphResearchCenterHaleScript, EVENT_ALPH_HALE_EARLY

	object_const_def
	const RUINSOFALPHRESEARCHCENTER_SCIENTIST1
	const RUINSOFALPHRESEARCHCENTER_SCIENTIST2
	const RUINSOFALPHRESEARCHCENTER_SCIENTIST3
	const RUINSOFALPHRESEARCHCENTER_SCIENTIST4

RuinsOfAlphResearchCenterMollyCallback:
; Link Edition: Molly lives here (and, before Red, so does her father: Prof. Hale; after Red the Spell of the
; Unown takes him away and Molly's campaign begins)
	clearevent EVENT_POST_RED_PERSON_HIDDEN
	setevent EVENT_ALPH_HALE_EARLY
	checkevent EVENT_GOT_MYSTICTICKET_FROM_RED
	iftruefwd RuinsOfAlphResearchCenterScientistCallback
	clearevent EVENT_ALPH_HALE_EARLY
RuinsOfAlphResearchCenterScientistCallback:
	checkscene
	ifequalfwd $1, .ShowScientist
	endcallback

.ShowScientist:
	moveobject RUINSOFALPHRESEARCHCENTER_SCIENTIST3, 5, 7
	appear RUINSOFALPHRESEARCHCENTER_SCIENTIST3
	endcallback

RuinsOfAlphResearchCenterGetUnownDexScene:
	sdefer .Script
	end

.Script:
	applymovement RUINSOFALPHRESEARCHCENTER_SCIENTIST3, RuinsOfAlphResearchCenterApproachesComputerMovement
	playsound SFX_BOOT_PC
	pause 60
	playsound SFX_SWITCH_POKEMON
	pause 30
	playsound SFX_TALLY
	pause 30
	playsound SFX_TRANSACTION
	pause 30
	turnobject RUINSOFALPHRESEARCHCENTER_SCIENTIST3, DOWN
	showtext RuinsOfAlphResearchCenterModifiedDexText
	applyonemovement RUINSOFALPHRESEARCHCENTER_SCIENTIST3, step_down
	opentext
	writetext RuinsOfAlphResearchCenterDexUpgradedText
	playsound SFX_ITEM
	waitsfx
	setflag ENGINE_UNOWN_DEX
	writetext RuinsOfAlphResearchCenterScientist3Text
	waitbutton
	closetext
	applyonemovement RUINSOFALPHRESEARCHCENTER_SCIENTIST3, step_up
	setscene SCENE_RUINSOFALPHRESEARCHCENTER_NOOP
	special RestartMapMusic
	end

RuinsOfAlphResearchCenterScientist3Script:
	faceplayer
	opentext
	checkevent EVENT_RUINS_OF_ALPH_CLIMAX_DONE
	iftruefwd .Conclusion
	readvar VAR_UNOWNCOUNT
	ifequalfwd NUM_UNOWN, .PrinterAvailable
	jumpopenedtext RuinsOfAlphResearchCenterScientist3Text

.Conclusion:
	jumpthisopenedtext

	text "We're going to"
	line "gradually study"

	para "the chamber that"
	line "opened up."

	para "We have to take"
	line "care not to"
	cont "disturb the site."
	done

.PrinterAvailable:
	writetext RuinsOfAlphResearchCenterScientist3_PrinterAvailable
	promptbutton
	setevent EVENT_DECO_UNOWN_DOLL
	writetext GotUnownDollText
	playsound SFX_ITEM
	pause 60
	waitbutton
	writetext UnownDollSentText
	promptbutton
	writetext RuinsofAlphResearchCenterScientistRewardText
	promptbutton
	writetext RuinsofAlphResearchCenterScientistInterruptedText
	pause 30
	closetext
	pause 15
	playsound SFX_EMBER
	earthquake 60
	waitsfx
	setevent EVENT_DOOR_OPENED_IN_RUINS_OF_ALPH
	turnobject PLAYER, DOWN
	turnobject RUINSOFALPHRESEARCHCENTER_SCIENTIST1, DOWN
	turnobject RUINSOFALPHRESEARCHCENTER_SCIENTIST2, DOWN
	turnobject RUINSOFALPHRESEARCHCENTER_SCIENTIST3, DOWN
	turnobject RUINSOFALPHRESEARCHCENTER_SCIENTIST4, DOWN
	showemote EMOTE_SHOCK, PLAYER, 15
	showemote EMOTE_SHOCK, RUINSOFALPHRESEARCHCENTER_SCIENTIST3, 15
	faceobject PLAYER, RUINSOFALPHRESEARCHCENTER_SCIENTIST3
	faceobject RUINSOFALPHRESEARCHCENTER_SCIENTIST3, PLAYER
	showtext RuinsofAlphResearchCenterScientistShockedText
	readvar VAR_FACING
	ifequalfwd UP, .GoAround
	follow RUINSOFALPHRESEARCHCENTER_SCIENTIST3, PLAYER
	applymovement RUINSOFALPHRESEARCHCENTER_SCIENTIST3, RuinsofAlphResearchCenterLeave2MovementData
	stopfollow
	sjumpfwd .Continue
.GoAround:
	applymovement RUINSOFALPHRESEARCHCENTER_SCIENTIST3, RuinsofAlphResearchCenterScientistStepAsideMovementData
	follow RUINSOFALPHRESEARCHCENTER_SCIENTIST3, PLAYER
	applyonemovement RUINSOFALPHRESEARCHCENTER_SCIENTIST3, step_down
	stopfollow
.Continue:
	playsound SFX_EXIT_BUILDING
	disappear RUINSOFALPHRESEARCHCENTER_SCIENTIST3
	applyonemovement PLAYER, step_down
	playsound SFX_EXIT_BUILDING
	disappear PLAYER
	special FadeOutPalettes
	setevent EVENT_RUINS_OF_ALPH_OUTSIDE_TOURIST_YOUNGSTERS
	clearevent EVENT_RUINS_OF_ALPH_RESEARCH_CENTER_SCIENTIST
	clearevent EVENT_RUINS_OF_ALPH_OUTSIDE_SCIENTIST_CLIMAX
	setevent EVENT_DO_RUINS_OF_ALPH_CLIMAX
	pause 15
	warpfacing DOWN, RUINS_OF_ALPH_OUTSIDE, 23, 18
	end

RuinsofAlphResearchCenterScientistStepAsideMovementData:
	step_right
	step_down
	step_end

RuinsofAlphResearchCenterLeave2MovementData:
	step_down
	step_down
	step_end

RuinsOfAlphResearchCenterScientist1Script:
	faceplayer
	opentext
	readvar VAR_UNOWNCOUNT
	ifequalfwd NUM_UNOWN, .GotAllUnown
	checkflag ENGINE_UNOWN_DEX
	iftruefwd .GotUnownDex
	checkevent EVENT_MADE_UNOWN_APPEAR_IN_RUINS
	iftruefwd .UnownAppeared
	jumpthisopenedtext

	text "The ruins are"
	line "about 1,500 years"
	cont "old."

	para "But it's not known"
	line "why they were"
	cont "built--or by whom."
	done

.UnownAppeared:
	jumpthisopenedtext

	text "#mon appeared"
	line "in the ruins?"

	para "That's incredible"
	line "news!"

	para "We'll need to"
	line "investigate this."
	done

.GotUnownDex:
	jumpthisopenedtext

	text "I wonder how many"
	line "kinds of #mon"
	cont "are in the ruins?"
	done

.GotAllUnown:
	writetext RuinsOfAlphResearchCenterScientist1Text_GotAllUnown
	waitbutton
	closetext
	clearevent EVENT_RUINS_OF_ALPH_OUTSIDE_TOURIST_YOUNGSTERS
	end

RuinsOfAlphResearchCenterScientist2Script:
	faceplayer
	opentext
	readvar VAR_UNOWNCOUNT
	ifgreater 3, .GotAllUnown
	checkevent EVENT_MADE_UNOWN_APPEAR_IN_RUINS
	iftruefwd .UnownAppeared
	jumpthisopenedtext

	text "There are odd pat-"
	line "terns drawn on the"

	para "walls of the"
	line "ruins."

	para "They must be the"
	line "keys for unravel-"
	cont "ing the mystery"
	cont "of the ruins."
	done

.UnownAppeared:
	jumpthisopenedtext

	text "The strange #-"
	line "mon you saw in the"
	cont "ruins?"

	para "They appear to be"
	line "very much like the"

	para "drawings on the"
	line "walls there."

	para "Hmm…"

	para "That must mean"
	line "there are many"
	cont "kinds of them…"
	done

.GotAllUnown:
	readvar VAR_UNOWNCOUNT
	ifequalfwd NUM_UNOWN, .ResearchComplete
	readvar VAR_UNOWNCOUNT
	ifgreater 10, .ResearchOngoing
	jumpthisopenedtext

	text "Why did those"
	line "ancient patterns"

	para "appear on the wall"
	line "now?"

	para "The mystery"
	line "deepens…"
	done

.ResearchComplete:
	writetext RuinsOfAlphResearchCenterScientist2Text_RadioWaves
	waitbutton
	closetext
	clearevent EVENT_RUINS_OF_ALPH_OUTSIDE_TOURIST_YOUNGSTERS
	end

.ResearchOngoing:
	jumpthisopenedtext

	text "We think something"
	line "caused the cryptic"

	para "patterns to appear"
	line "in the ruins."

	para "We've focused our"
	line "studies on that."
	done

RuinsOfAlphResearchCenterScientist4Script:
	checkevent EVENT_RUINS_OF_ALPH_CLIMAX_DONE
	iftruefwd .CanResurrectFossils
	checkflag ENGINE_UNOWN_DEX
	iffalse_jumptextfaceplayer .TooBusyText
	jumpthistextfaceplayer

	text "You're investigat-"
	line "ing the Unown too?"

	para "Maybe with your"
	line "help, I'll have"

	para "time to finish my"
	line "research on the"

	para "#mon fossils"
	line "around here."
	done

.CanResurrectFossils
	faceplayer
	opentext
	checkevent EVENT_CAN_RESURRECT_FOSSILS_IN_RUINS_OF_ALPH
	iftruefwd .SkipIntro
	writetext .IntroText
	waitbutton
	setevent EVENT_CAN_RESURRECT_FOSSILS_IN_RUINS_OF_ALPH
.SkipIntro
	writetext .QuestionText
	waitbutton
	loadmem wResurrectFossilScriptBank, BANK(.FaceUp)
	loadmem wResurrectFossilScript+0, LOW(.FaceUp)
	loadmem wResurrectFossilScript+1, HIGH(.FaceUp)
	farsjump AskResurrectFossilScript

.FaceUp:
	turnobject RUINSOFALPHRESEARCHCENTER_SCIENTIST4, UP
	end

.TooBusyText:
	text "We sometimes find"
	line "fossils in the"

	para "rocks that we"
	line "excavate here."

	para "I'm eager to study"
	line "them… but so far,"

	para "understanding the"
	line "ruins has kept me"
	cont "too busy."
	done

.IntroText:
	text "You're the kid who"
	line "figured out the"
	cont "Unown's secrets!"

	para "Thanks to you,"
	line "I've had time to"

	para "study my passion"
	line "of fossils."

	para "I found a way to"
	line "extract living"
	cont "#mon from them!"
	done

.QuestionText:
	text "If you find a"
	line "fossil in some"
	cont "rock, bring it"

	para "here and I'll re-"
	line "vive it for you."
	done

MapRuinsofAlphResearchCenterSignpost1Script:
	opentext
	checkevent EVENT_RUINS_OF_ALPH_RESEARCH_CENTER_SCIENTIST
	iffalsefwd .SkipChecking
	checkevent EVENT_DECO_UNOWN_DOLL
	iftruefwd .SkipChecking
	jumpthisopenedtext

	text "Ruins of Alph"

	para "Exploration"
	line "Year 10"
	done

.SkipChecking:
	readvar VAR_UNOWNCOUNT
	jumpopenedtext RuinsOfAlphResearchCenterComputerText_GotAllUnown

RuinsOfAlphResearchCenterApproachesComputerMovement:
	step_up
	step_up
	step_left
	turn_head_up
	step_end

RuinsOfAlphResearchCenterModifiedDexText:
	text "Done!"

	para "I modified your"
	line "#dex."

	para "I added an"
	line "optional #dex"

	para "to store Unown"
	line "data."

	para "It records them"
	line "in alphabetical"
	cont "order."
	done

RuinsOfAlphResearchCenterDexUpgradedText:
	text "<PLAYER>'s #dex"
	line "was upgraded."
	done

RuinsOfAlphResearchCenterScientist3Text:
	text "The Unown you"
	line "catch will all be"
	cont "recorded."

	para "Check to see how"
	line "many kinds exist."

	para "You're doing a"
	line "favor for us, so"

	para "I'll give you some-"
	line "thing nice if you"
	cont "find all of them."
	done

RuinsOfAlphResearchCenterScientist3_PrinterAvailable:
	text "You caught all the"
	line "Unown variations?"

	para "That's a great"
	line "achievement!"

	para "You've been very"
	line "helpful to our"
	cont "research."

	para "Let me give you"
	line "this."
	done

GotUnownDollText:
	text "<PLAYER> received"
	line "Unown Doll."
	done

UnownDollSentText:
	text "Unown Doll"
	line "was sent home."
	done

RuinsofAlphResearchCenterScientistRewardText:
	text "I designed that"
	line "doll myself!"
	done

RuinsofAlphResearchCenterScientistInterruptedText:
	text "You can--"
	done

RuinsofAlphResearchCenterScientistShockedText:
	text "What was THAT?!"
	done

RuinsOfAlphResearchCenterScientist1Text_GotAllUnown:
	text "Our investigation,"
	line "with your help, is"

	para "giving us insight"
	line "into the ruins."

	para "The ruins appear"
	line "to have been built"

	para "as a habitat for"
	line "#mon."
	done

RuinsOfAlphResearchCenterScientist2Text_RadioWaves:
	text "According to my"
	line "research…"

	para "Those mysterious"
	line "patterns appeared"

	para "when the #Com"
	line "Center was built."

	para "It must mean that"
	line "radio waves have"

	para "some sort of a"
	line "link…"
	done

RuinsOfAlphResearchCenterComputerText_GotAllUnown:
	text "Mystery #mon"
	line "Name: Unown"

	para "A total of "
	text_decimal hScriptVar, 1, 2
	line "kinds found."
	done

RuinsOfAlphResearchCenterPrinterText_DoesntWork:
	text "It's a printer."
	line "The display says"
	cont "“PC LOAD LETTER”."

	para "…What does that"
	line "mean?"
	done

RuinsOfAlphResearchCenterProfSilktreePhotoText:
	text "It's a photo of"
	line "the Research"

	para "Center's founder,"
	line "Prof.Silktree."
	done

RuinsOfAlphResearchCenterFossilComputer:
	showtext RuinsOfAlphResearchCenterFossilComputerText
	advflagcheck ADVF_ARCHIVE_DONE
	iffalse DoNothingScript
	farsjump AlphArchiveExhibitFar

RuinsOfAlphResearchCenterFossilComputerText:
	text "“Resurrecting"
	line "the Past”…"

	para "It's a paper on"
	line "#mon fossils."
	done

RuinsOfAlphResearchCenterAcademicBooksText:
	text "There are many"
	line "academic books."

	para "Ancient Ruins…"
	line "Mysteries of the"
	cont "Ancients…"
	done

RuinsOfAlphResearchCenterMollyScript:
; Link Edition: before Red, Molly is just Molly (data/events/alph.asm); after, the Spell of the Unown
	checkevent EVENT_GOT_MYSTICTICKET_FROM_RED
	iffalse RuinsOfAlphResearchCenterMollyEarlyScript
	faceplayer
	opentext
	checkevent EVENT_MOLLY_PATCH_PENDING
	iftruefwd .Patch
	checkevent EVENT_BEAT_MOLLY
	iftruefwd .Again
	advflagcheck ADVF_HALE_MET
	iftruefwd .MetIntro
	writetext .IntroText
	sjumpfwd .Ask
.MetIntro:
; R4-2 (ledger C9): the reading the player gave Hale is the first thing Molly says
	advflagcheck ADVF_INTERP_MESSAGE
	iftruefwd .MessageIntro
	advflagcheck ADVF_INTERP_PLACE
	iftruefwd .PlaceIntro
	advflagcheck ADVF_INTERP_MEMORY
	iffalsefwd .PlainMet
	writetext .MemoryIntroText
	sjumpfwd .Ask
.MessageIntro:
	writetext .MessageIntroText
	sjumpfwd .Ask
.PlaceIntro:
	writetext .PlaceIntroText
	sjumpfwd .Ask
.PlainMet:
	writetext .IntroMetText
	sjumpfwd .Ask

.Again:
	checkevent EVENT_RESCUED_PROF_HALE
	iffalse_jumpopenedtext .FindPapa
	writetext .AgainText
	yesorno
	iffalse_jumpopenedtext .Later
	writetext .Play
	sjumpfwd .Battle
.Ask:
	yesorno
	iffalse_jumpopenedtext .NoText
	writetext .GoText
.Battle:
	cry ENTEI
	waitbutton
	closetext
	checkevent EVENT_BEAT_MOLLY
	iftruefwd .StartBattle
	scene_title .Title
	scene_begin ; (the Unown's power gathers around her: engine/events/cinematic.asm)
	scene_tint TINT_PURPLE
	playsound SFX_PROTECT
	showemote EMOTE_SPARKLE_PURPLE, LAST_TALKED, 20
	earthquake 12
	scene_end
.StartBattle:
	winlosstext .BeatenText, 0
	loadtrainer LASS, MOLLY_HALE
	startbattle
	reloadmapafterbattle
	opentext
	checkevent EVENT_BEAT_MOLLY
	iftrue_jumpopenedtext .AfterText
	setevent EVENT_BEAT_MOLLY
	setevent EVENT_MOLLY_PATCH_PENDING
	writetext .FindPapa
	promptbutton
.Patch:
	writetext .ThanksText
	promptbutton
	verbosegiveitem ABILITYPATCH, iffalse_endtext
	clearevent EVENT_MOLLY_PATCH_PENDING
	endtext

.Title:
	db "SPELL OF THE UNOWN@"

.IntroText:
	text "I'm Molly. Papa"
	line "went into the"
	cont "Ruins to study"
	cont "the Unown…"

	para "…and he never"
	line "came back."
	para "His notebook said"
	line "the Unown listen"
	cont "when you dream."
	para "I asked for him."
	line "They sent Entei."
	para "He says I can stay"
	line "in the dream."
	cont "Everyone stays."

	para "Will you play"
	line "with us?"
	done

.IntroMetText:
	text "Molly: Oh! It's"
	line "you! Papa said you"
	cont "keep a journal."

	para "Papa went into the"
	line "Ruins to study the"
	cont "Unown…"

	para "…and he never came"
	line "back."
	para "I asked for him."
	line "They sent Entei."
	para "He says I can stay"
	line "in the dream."
	cont "Everyone stays."

	para "Will you play"
	line "with us?"
	done

.MessageIntroText:
	text "Molly: Oh! It's"
	line "you! You said the"
	cont "Unown were a"
	cont "message. Papa went"
	cont "to read it."

	para "Papa went into the"
	line "Ruins to find out"
	cont "what they meant…"

	para "…and he never came"
	line "back."
	para "I asked for him."
	line "They sent Entei."
	para "He says I can stay"
	line "in the dream."
	cont "Everyone stays."

	para "Will you play"
	line "with us?"
	done

.PlaceIntroText:
	text "Molly: Oh! It's"
	line "you! You said they"
	cont "point at a place."
	cont "Papa went to find"
	cont "it."

	para "Papa went into the"
	line "Ruins to find out"
	cont "what they meant…"

	para "…and he never came"
	line "back."
	para "I asked for him."
	line "They sent Entei."
	para "He says I can stay"
	line "in the dream."
	cont "Everyone stays."

	para "Will you play"
	line "with us?"
	done

.MemoryIntroText:
	text "Molly: Oh! It's"
	line "you! You said they"
	cont "remember. Papa"
	cont "went to ask them."

	para "Papa went into the"
	line "Ruins to find out"
	cont "what they meant…"

	para "…and he never came"
	line "back."
	para "I asked for him."
	line "They sent Entei."
	para "He says I can stay"
	line "in the dream."
	cont "Everyone stays."

	para "Will you play"
	line "with us?"
	done

.AgainText:
	text "Molly: Last night"
	line "Papa knocked on my"
	cont "door. Three times."
	para "I knocked back."
	line "We both laughed."

	para "Want to battle my"
	line "dream team again?"
	done

.Later:
	text "Come play again!"
	done

.Play:
	text "Molly: Entei!"
	line "Come play!"
	done

.NoText:
	text "Molly: Then don't"
	line "come into my"
	cont "dream!"
	done

.GoText:
	text "Molly: Entei, my"
	line "Papa, help me!"
	done

.BeatenText:
	text "The Unown's spell"
	line "is fading…"
	done

.ThanksText:
	text "Molly: I made a"
	line "world just for me,"
	cont "but it was lonely."

	para "Real friends are"
	line "better than dream"
	cont "ones. Thank you!"

	para "The Unown left"
	line "this behind."
	cont "Take it!"
	done

.AfterText:
	text "Molly: I'm going"
	line "to be a #mon"
	cont "trainer one day,"
	cont "just like you!"
	done

.FindPapa:
	text "Molly: Listen! The"
	line "knocking is real!"
	para "In the big chamber"
	line "by the ladder, try"
	cont "the nearer statue"
	cont "on its left!"
	done

RuinsOfAlphResearchCenterHaleNotes:
	checkevent EVENT_GOT_MYSTICTICKET_FROM_RED
	iffalse_jumptext RuinsOfAlphResearchCenterAcademicBooksText
	jumpthistext

	text "Hale's field notes"
	para "The letters gather"
	line "around sounds: my"
	cont "pen, my footsteps."
	para "They copied three"
	line "knocks today. Only"
	cont "Molly knows those."
	done

RuinsOfAlphResearchCenterMollyEarlyScript:
	farsjump AlphMollyEarlyScriptFar

RuinsOfAlphResearchCenterHaleScript:
	farsjump AlphHaleScriptFar
