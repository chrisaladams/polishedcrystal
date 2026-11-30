IndigoPlateauPokecenter1F_MapScriptHeader:
	def_scene_scripts
	scene_const SCENE_INDIGOPLATEAUPOKECENTER1F_RIVAL_BATTLE

	def_callbacks
	callback MAPCALLBACK_NEWMAP, PrepareEliteFourCallback

	def_warp_events
	warp_event  9, 13, INDIGO_PLATEAU, 1
	warp_event 10, 13, INDIGO_PLATEAU, 2
	warp_event  0, 13, POKECENTER_2F, 1
	warp_event 12,  3, WILLS_ROOM, 1

	def_coord_events
	coord_event 14,  4, SCENE_INDIGOPLATEAUPOKECENTER1F_RIVAL_BATTLE, PlateauRivalBattleTrigger1
	coord_event 15,  4, SCENE_INDIGOPLATEAUPOKECENTER1F_RIVAL_BATTLE, PlateauRivalBattleTrigger2

	def_bg_events
	bg_event 13,  7, BGEVENT_READ, PokemonJournalGiovanniScript

	def_object_events
	object_event 14,  9, SPRITE_RIVAL, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, ObjectEvent, EVENT_INDIGO_PLATEAU_POKECENTER_RIVAL
	object_event 14,  9, SPRITE_LYRA, SPRITEMOVEDATA_STANDING_UP, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, ObjectEvent, EVENT_INDIGO_PLATEAU_POKECENTER_LYRA
	object_event 10,  9, SPRITE_YELLOW, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, 0, OBJECTTYPE_SCRIPT, 0, IndigoPlateauYellowScript, EVENT_INDIGO_PLATEAU_POKECENTER_YELLOW
	pc_nurse_event  9, 7
	mart_clerk_event  1,  9, MARTTYPE_STANDARD, MART_INDIGO_PLATEAU
	object_event  6,  9, SPRITE_GRAMPS, SPRITEMOVEDATA_STANDING_DOWN, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, IndigoPlateauTeleportGuyScript, EVENT_TELEPORT_GUY
	pokemon_event  5,  9, ABRA, SPRITEMOVEDATA_POKEMON, -1, PAL_MON_BROWN, IndigoPlateauAbraText, EVENT_TELEPORT_GUY
	object_event  5, 12, SPRITE_ACE_TRAINER_M, SPRITEMOVEDATA_STANDING_RIGHT, 0, 0, -1, PAL_NPC_BLUE, OBJECTTYPE_SCRIPT, 0, IndigoPlateauWorldCup, -1

	object_const_def
	const INDIGOPLATEAUPOKECENTER1F_RIVAL
	const INDIGOPLATEAUPOKECENTER1F_LYRA
	const INDIGOPLATEAUPOKECENTER1F_YELLOW

PrepareEliteFourCallback:
	setmapscene WILLS_ROOM, SCENE_WILLSROOM_LOCK_DOOR
	setmapscene KOGAS_ROOM, SCENE_KOGASROOM_LOCK_DOOR
	setmapscene BRUNOS_ROOM, SCENE_BRUNOSROOM_LOCK_DOOR
	setmapscene KARENS_ROOM, SCENE_KARENSROOM_LOCK_DOOR
	setmapscene LANCES_ROOM, SCENE_LANCESROOM_LOCK_DOOR
	setmapscene HALL_OF_FAME, SCENE_HALLOFFAME_ENTER
	clearevent EVENT_WILLS_ROOM_ENTRANCE_CLOSED
	clearevent EVENT_WILLS_ROOM_EXIT_OPEN
	clearevent EVENT_KOGAS_ROOM_ENTRANCE_CLOSED
	clearevent EVENT_KOGAS_ROOM_EXIT_OPEN
	clearevent EVENT_BRUNOS_ROOM_ENTRANCE_CLOSED
	clearevent EVENT_BRUNOS_ROOM_EXIT_OPEN
	clearevent EVENT_KARENS_ROOM_ENTRANCE_CLOSED
	clearevent EVENT_KARENS_ROOM_EXIT_OPEN
	clearevent EVENT_LANCES_ROOM_ENTRANCE_CLOSED
	clearevent EVENT_LANCES_ROOM_EXIT_OPEN
	clearevent EVENT_BEAT_ELITE_4_WILL
	clearevent EVENT_BEAT_ELITE_4_KOGA
	clearevent EVENT_BEAT_ELITE_4_BRUNO
	clearevent EVENT_BEAT_ELITE_4_KAREN
	clearevent EVENT_BEAT_CHAMPION_LANCE
	setevent EVENT_LANCES_ROOM_OAK_AND_MARY
	endcallback

PlateauRivalBattleTrigger1:
	moveobject INDIGOPLATEAUPOKECENTER1F_RIVAL, 15, 9
	moveobject INDIGOPLATEAUPOKECENTER1F_LYRA, 15, 9
PlateauRivalBattleTrigger2:
	checkevent EVENT_FINAL_BATTLE_WITH_LYRA
	iftruefwd .LyraFight
	readvar VAR_WEEKDAY
	ifequalfwd MONDAY, .MaybeRivalFight
	ifequalfwd TUESDAY, .MaybeLyraFight
	ifequalfwd WEDNESDAY, .MaybeRivalFight
	ifequalfwd THURSDAY, .MaybeLyraFight
	ifequalfwd FRIDAY, .MaybeRivalFight
	ifequalfwd SATURDAY, .MaybeLyraFight
	end

.MaybeRivalFight:
	checkevent EVENT_BEAT_RIVAL_IN_MT_MOON
	iffalse DoNothingScript
	checkflag ENGINE_INDIGO_PLATEAU_RIVAL_FIGHT
	iftrue DoNothingScript
	turnobject PLAYER, DOWN
	showemote EMOTE_SHOCK, PLAYER, 15
	special Special_FadeOutMusic
	pause 15
	appear INDIGOPLATEAUPOKECENTER1F_RIVAL
	applymovement INDIGOPLATEAUPOKECENTER1F_RIVAL, PlateauRivalApproachesMovement
	playmusic MUSIC_RIVAL_ENCOUNTER
	faceobject INDIGOPLATEAUPOKECENTER1F_RIVAL, PLAYER
	faceobject PLAYER, INDIGOPLATEAUPOKECENTER1F_RIVAL
	showtext PlateauRivalText1
	setevent EVENT_INDIGO_PLATEAU_POKECENTER_RIVAL
	checkevent EVENT_GOT_TOTODILE_FROM_ELM
	iftruefwd .RivalTotodile
	checkevent EVENT_GOT_CHIKORITA_FROM_ELM
	iftruefwd .RivalChikorita
	; Cyndaquil
	winlosstext PlateauRivalWinText, PlateauRivalLoseText
	setlasttalked INDIGOPLATEAUPOKECENTER1F_RIVAL
	loadtrainer RIVAL2, 6
	startbattle
	dontrestartmapmusic
	reloadmapafterbattle
	sjumpfwd .RivalPostBattle

.RivalTotodile:
	winlosstext PlateauRivalWinText, PlateauRivalLoseText
	setlasttalked INDIGOPLATEAUPOKECENTER1F_RIVAL
	loadtrainer RIVAL2, 4
	startbattle
	dontrestartmapmusic
	reloadmapafterbattle
	sjumpfwd .RivalPostBattle

.RivalChikorita:
	winlosstext PlateauRivalWinText, PlateauRivalLoseText
	setlasttalked INDIGOPLATEAUPOKECENTER1F_RIVAL
	loadtrainer RIVAL2, 5
	startbattle
	dontrestartmapmusic
	reloadmapafterbattle
.RivalPostBattle:
	special DeleteSavedMusic
	playmusic MUSIC_RIVAL_AFTER
	showtext PlateauRivalText2
	advflagcheck ADVF_RECOG_SILVER ; (R4-2b: what he has not said, once)
	iftruefwd .SilverDone
	advflagcheck ADVF_SILVER_STATION
	iftruefwd .SilverStation
	advflagcheck ADVF_SILVER_LEGACY
	iffalsefwd .SilverDone
	advflagset ADVF_RECOG_SILVER
	showtext PlateauSilverFestivalText
	sjumpfwd .SilverDone
.SilverStation:
	advflagset ADVF_RECOG_SILVER
	showtext PlateauSilverStationText
.SilverDone:
	turnobject PLAYER, DOWN
	applymovement INDIGOPLATEAUPOKECENTER1F_RIVAL, PlateauRivalLeavesMovement
	disappear INDIGOPLATEAUPOKECENTER1F_RIVAL
	setscene SCENE_INDIGOPLATEAUPOKECENTER1F_RIVAL_BATTLE
	playmapmusic
	setflag ENGINE_INDIGO_PLATEAU_RIVAL_FIGHT
	end

.MaybeLyraFight:
	checkevent EVENT_BEAT_ELITE_FOUR_AGAIN
	iffalse DoNothingScript
	checkflag ENGINE_INDIGO_PLATEAU_LYRA_FIGHT
	iftrue DoNothingScript
.LyraFight:
	turnobject PLAYER, DOWN
	showemote EMOTE_SHOCK, PLAYER, 15
	special Special_FadeOutMusic
	pause 15
	appear INDIGOPLATEAUPOKECENTER1F_LYRA
	applymovement INDIGOPLATEAUPOKECENTER1F_LYRA, PlateauRivalApproachesMovement
	faceobject INDIGOPLATEAUPOKECENTER1F_LYRA, PLAYER
	faceobject PLAYER, INDIGOPLATEAUPOKECENTER1F_LYRA
	opentext
	writetext PlateauLyraText1
	waitbutton
	playmusic MUSIC_WALLY_BATTLE_ORAS
	writetext PlateauLyraText2
	waitbutton
	closetext
	setevent EVENT_INDIGO_PLATEAU_POKECENTER_LYRA
	checkevent EVENT_GOT_TOTODILE_FROM_ELM
	iftruefwd .LyraTotodile
	checkevent EVENT_GOT_CHIKORITA_FROM_ELM
	iftruefwd .LyraChikorita
	; Cyndaquil
	winlosstext PlateauLyraWinText, PlateauLyraLoseText
	setlasttalked INDIGOPLATEAUPOKECENTER1F_LYRA
	loadtrainer LYRA2, 1
	startbattle
	dontrestartmapmusic
	reloadmapafterbattle
	sjumpfwd .LyraPostBattle

.LyraTotodile:
	winlosstext PlateauRivalWinText, PlateauRivalLoseText
	setlasttalked INDIGOPLATEAUPOKECENTER1F_LYRA
	loadtrainer LYRA2, 2
	startbattle
	dontrestartmapmusic
	reloadmapafterbattle
	sjumpfwd .LyraPostBattle

.LyraChikorita:
	winlosstext PlateauRivalWinText, PlateauRivalLoseText
	setlasttalked INDIGOPLATEAUPOKECENTER1F_LYRA
	loadtrainer LYRA2, 3
	startbattle
	dontrestartmapmusic
	reloadmapafterbattle
.LyraPostBattle:
	special DeleteSavedMusic
	playmusic MUSIC_LYRA_DEPARTURE_HGSS
	showtext PlateauLyraText3
	turnobject PLAYER, DOWN
	applymovement INDIGOPLATEAUPOKECENTER1F_LYRA, PlateauRivalLeavesMovement
	disappear INDIGOPLATEAUPOKECENTER1F_LYRA
	setscene SCENE_INDIGOPLATEAUPOKECENTER1F_RIVAL_BATTLE
	playmapmusic
	setflag ENGINE_INDIGO_PLATEAU_LYRA_FIGHT
	clearevent EVENT_FINAL_BATTLE_WITH_LYRA
	end

PlateauRivalText1:
	text "Hold it."

	para "You're going to"
	line "take the #mon"

	para "League challenge"
	line "now?"

	para "That's not going"
	line "to happen."

	para "My super well-"
	line "trained #mon"

	para "are going to pound"
	line "you."

	para "<PLAYER>!"
	line "I challenge you!"
	done

PlateauRivalWinText:
	text "…"

	para "OK--I lost…"
	done

PlateauRivalText2:
	text "…Darn… I still"
	line "can't win…"

	para "I… I have to think"
	line "more about my"
	cont "#mon…"

	para "Humph! Try not to"
	line "lose!"
	done

PlateauRivalLoseText:
	text "…"

	para "Whew…"
	line "With my partners,"

	para "I'm going to be"
	line "the Champion!"
	done

PlateauLyraText1:
	text "<PLAYER>!"

	para "I've been travel-"
	line "ing around Johto,"

	para "earning Badges and"
	line "gaining strength."

	para "You know what"
	line "that's like,"
	cont "<PLAYER>."

	para "And now…"

	para "Here I am, at the"
	line "Indigo Plateau."

	para "Do you know what"
	line "this means?"

	para "I get to challenge"
	line "you, not only as"
	cont "my friend, but"
	done

PlateauLyraText2:
	text "as the #mon"
	line "League Champion!"
	done

PlateauLyraWinText:
	text "So you're still"
	line "stronger than me…"
	done

PlateauLyraLoseText:
	text "…I won?"
	done

PlateauLyraText3:
	text "I'm not angry that"
	line "I lost."

	para "I got to explore"
	line "Johto, meet new"
	cont "people, raise my"

	para "#mon to be"
	line "stronger than I"

	para "thought they could"
	line "ever be…"

	para "And I got to"
	line "battle you at my"
	cont "very best."

	para "You beat me--now"
	line "go beat the #-"
	cont "mon League!"
	done

PlateauRivalApproachesMovement:
	step_up
	step_up
	step_up
	step_up
	step_up
	step_end

PlateauRivalLeavesMovement:
	step_down
	step_down
	step_down
	step_down
	step_down
	step_end

PokemonJournalGiovanniScript:
	setflag ENGINE_READ_GIOVANNI_JOURNAL
	jumpthistext

	text "#mon Journal"

	para "Special Feature:"
	line "Boss Giovanni!"

	para "When police sear-"
	line "ched the abandoned"
	cont "Viridian Gym, they"

	para "discovered that"
	line "its Leader,"
	cont "Giovanni, had"

	para "also been the"
	line "Team Rocket Boss."
	done

IndigoPlateauYellowScript:
	faceplayer
	opentext
	checkevent EVENT_LISTENED_TO_YELLOW_INTRO
	iftruefwd .HeardIntro
	writetext .GreetingText
	waitbutton
	setevent EVENT_LISTENED_TO_YELLOW_INTRO
.HeardIntro
	writetext .QuestionText
	yesorno
	iffalse_jumpopenedtext .RefusedText
	writetext .GiveStarterText
	promptbutton
	waitsfx
	checkevent EVENT_GOT_BULBASAUR_FROM_IVY
	iftruefwd .Squirtle
	checkevent EVENT_GOT_CHARMANDER_FROM_IVY
	iftruefwd .Bulbasaur
	givepoke CHARMANDER, PLAIN_FORM, 10, SITRUS_BERRY
	iffalse_jumpopenedtext .PartyAndBoxFullText
	getmonname CHARMANDER, STRING_BUFFER_3
	sjumpfwd .Finish

.Bulbasaur:
	givepoke BULBASAUR, PLAIN_FORM, 10, SITRUS_BERRY
	iffalse_jumpopenedtext .PartyAndBoxFullText
	getmonname BULBASAUR, STRING_BUFFER_3
	sjumpfwd .Finish

.Squirtle:
	givepoke SQUIRTLE, PLAIN_FORM, 10, SITRUS_BERRY
	iffalse_jumpopenedtext .PartyAndBoxFullText
	getmonname SQUIRTLE, STRING_BUFFER_3
.Finish:
	writetext .GoodbyeText
	waitbutton
	closetext
	readvar VAR_FACING
	turnobject PLAYER, DOWN
	ifnotequal UP, .noleftstep
	applyonemovement INDIGOPLATEAUPOKECENTER1F_YELLOW, step_left
.noleftstep
	applymovement INDIGOPLATEAUPOKECENTER1F_YELLOW, .DownMovement
	playsound SFX_EXIT_BUILDING
	disappear INDIGOPLATEAUPOKECENTER1F_YELLOW
	setevent EVENT_GOT_A_POKEMON_FROM_YELLOW
	waitsfx
	end

.PartyAndBoxFullText:
	text "Yellow: Oh…"
	line "You can't carry"

	para "another #mon"
	line "either…"

	para "And your Box is"
	line "full, too…"
	done

.GreetingText:
	text "Yellow: Hi,"
	line "<PLAYER>!"

	para "I was watching the"
	line "Elite Four fight."

	para "They're so intense…"
	line "And they have such"

	para "strong bonds with"
	line "their #mon…"

	para "One day I'm going"
	line "to reach their"
	cont "level."
	done

.QuestionText:
	text "Yellow: <PLAYER>,"
	line "can you do me a"
	cont "favor?"

	para "I have a #mon"
	line "that I can't raise"
	cont "myself, and I don't"

	para "want to leave it"
	line "in PC storage."

	para "Will you take it,"
	line "please?"
	done

.GiveStarterText:
	text "Yellow: Thanks,"
	line "<PLAYER>! Here"
	cont "you go!"
	done

.RefusedText:
	text "Yellow: Oh…"
	line "But what about the"
	cont "#mon?"
	done

.GoodbyeText:
	text "Yellow: You take"
	line "good care of that"

	para ""
	text_ram wStringBuffer3
	text ","
	line "<PLAYER>!"

	para "I hope we'll meet"
	line "again."
	cont "Bye-bye!"
	done

.DownMovement:
	step_down
	step_down
	step_down
	step_down
	step_end

IndigoPlateauTeleportGuyScript:
	faceplayer
	opentext
	writetext .Text
	yesorno
	iffalse_jumpopenedtext .NoText
	writetext .YesText
	waitbutton
	closetext
	playsound SFX_WARP_TO
	special FadeOutPalettes
	waitsfx
	warp NEW_BARK_TOWN, 15, 6
	end

.Text:
	text "Ah! You're chal-"
	line "lenging the Elite"

	para "Four? Are you sure"
	line "you're ready?"

	para "If you need to"
	line "train some more,"

	para "my Abra can help"
	line "you."

	para "It can Teleport"
	line "you home."

	para "Would you like to"
	line "go home now?"
	done

.YesText:
	text_far SinjohRuinsHouseGrampsYesText
	text_end

.NoText:
	text_far SinjohRuinsHouseGrampsNoText
	text_end

IndigoPlateauAbraText::
	text "Abra: Aabra…"
	done

IndigoPlateauLinkedCup:
; Link Edition: a linked World Championship (engine/link/world_link.asm):
; this player's rounds against the visiting trainers, and how it ended.
	ifequalfwd WORLDDESK_WAIT, .Wait
	ifequalfwd WORLDDESK_OUT, .Out
	ifequalfwd WORLDDESK_OVER, .Over
	ifequalfwd WORLDDESK_CHAMPION, .Champion
	ifequalfwd WORLDDESK_RUNNER_UP, .RunnerUp
	ifequalfwd WORLDDESK_CLAIMED, .Claimed
	ifequalfwd WORLDDESK_QUARTERFINAL, .Quarterfinal
	ifequalfwd WORLDDESK_SEMIFINAL, .Semifinal
	callasm WorldLinkLastResult ; (who the finalist beat)
	iftruefwd .FinalUpset
	writetext .FinalText
	sjumpfwd .Ready
.FinalUpset:
	writetext .FinalUpsetText
	sjumpfwd .Ready
.Quarterfinal:
	writetext .QuarterfinalText
	sjumpfwd .Ready
.Semifinal:
	callasm WorldLinkLastResult ; (who the opponent beat)
	iftruefwd .SemifinalUpset
	writetext .SemifinalText
	sjumpfwd .Ready
.SemifinalUpset:
	writetext .SemifinalUpsetText
.Ready:
	yesorno
	iffalsefwd .NotNow
	loadmem wCupId, CUP_WORLD
	callasm CupSelectTeam
	ifnotequal CUPTEAM_OK, .WrongSize
	closetext
	callasm CupBegin
	callasm WorldLinkOpponent ; (the trainer again, after the party's swapped)
	winlosstext IndigoPlateauWorldCup.WinText, IndigoPlateauWorldCup.LossText
	loadvar VAR_BATTLETYPE, BATTLETYPE_CANLOSE
	startbattle
	reloadmap
	callasm WorldLinkResult
	callasm CupEnd
	opentext
	callasm WorldLinkOpponent
	sjump IndigoPlateauLinkedCup

.WrongSize:
	jumpopenedtext IndigoPlateauWorldCup.SizeText

.Wait:
	writetext .WaitText
	sjumpfwd .Withdraw
.Out:
	writetext .OutText
.Withdraw:
	promptbutton
	writetext .WithdrawText
	yesorno
	iffalse_endtext
	; (the record stays, closed: the partner hears it as a forfeit)
	callasm WorldLinkClose
	jumpopenedtext .WithdrawnText

.NotNow:
	writetext .WithdrawText
	yesorno
	iffalse_jumpopenedtext .LaterText
	callasm WorldLinkClose
	jumpopenedtext .WithdrawnText

.Over:
	callasm WorldLinkClose
	jumpopenedtext .OverText

.RunnerUp:
	callasm WorldLinkClose
	jumpopenedtext .RunnerUpText

.Claimed:
	jumpopenedtext .ClaimedText

.Champion:
	; the prize, and this game's receipt for it (engine/link/world_link.asm):
	; saved together, so the prize is kept or lost with the receipt, and a
	; game with the receipt never gets the prize again
	advflagset ADVF_WORLD_LINK_WIN
	loadmem wCupId, CUP_WORLD
	callasm CupWin
	iffalsefwd .RepeatPrize
	setevent EVENT_WORLD_CUP_PRIZE_PENDING ; (held at the desk if the Bag is full)
	callasm WorldLinkClaim
	writetext IndigoPlateauWorldCup.ChampionText
	promptbutton
	sjump IndigoPlateauWorldCup.FirstPrize
.RepeatPrize:
	writetext IndigoPlateauWorldCup.ChampionText
	promptbutton
	verbosegiveitem BOTTLE_CAP, iffalse_jumpopenedtext .MakeRoomText
	callasm WorldLinkClaim ; (only once it's in the Bag)
	jumpopenedtext IndigoPlateauWorldCup.ReturnText
.MakeRoomText:
	text_farend _WorldLinkMakeRoomText

.QuarterfinalText:
	text "Your bracket with"
	line "@"
	text_ram wStringBuffer3
	text "!"

	para "Quarterfinal:"
	line "@"
	text_ram wStringBuffer4
	text ". Ready?"
	done

.SemifinalText:
	text_farend _WorldLinkSemifinalText
.SemifinalUpsetText:
	text_farend _WorldLinkSemifinalUpsetText
.FinalText:
	text_farend _WorldLinkFinalText
.FinalUpsetText:
	text_farend _WorldLinkFinalUpsetText

.LaterText:
	text "Come back when"
	line "you're ready."
	done

.ClaimedText:
	text "You have your"
	line "prize. Save your"
	cont "game to keep it!"
	done

.WaitText:
	text "You made the"
	line "final!"

	para "Link up with"
	line "@"
	text_ram wStringBuffer3
	text " at a"

	para "Cable Club battle"
	line "desk: Championship"
	cont "rules."
	done

.OutText:
	text "You're out of"
	line "the bracket."

	para "Link up with"
	line "@"
	text_ram wStringBuffer3
	text " to hear"
	cont "how it went."
	done

.WithdrawText:
	text "Leave the bracket"
	line "with @"
	text_ram wStringBuffer3
	text "?"
	done

.WithdrawnText:
	text "You've left it."
	done

.OverText:
	text "You and @"
	text_ram wStringBuffer3
	line "are both out of"

	para "your bracket. Come"
	line "back for another!"
	done

.RunnerUpText:
	text "You were runner-"
	line "up in your bracket"
	cont "with @"
	text_ram wStringBuffer3
	text "!"

	para "Come back for"
	line "another!"
	done

IndigoPlateauWorldCup:
	faceplayer
	checkevent EVENT_GOT_MYSTICTICKET_FROM_RED
	iffalse_jumptext IndigoPlateauCooltrainermText
	opentext
	checkevent EVENT_WORLD_CUP_PRIZE_PENDING
	iftruefwd .FirstPrize
	callasm WorldLinkOpponent ; Link Edition: a linked bracket?
	ifnotequal WORLDDESK_NONE, IndigoPlateauLinkedCup
	writetext .WelcomeText
	yesorno
	iffalse_endtext
	loadmem wCupId, CUP_WORLD
	callasm CupSelectTeam
	ifnotequal CUPTEAM_OK, .WrongSize
	closetext
	callasm CupBegin
	callasm WorldCupDraw
	showtext .QuarterfinalText
	sjumpfwd .Bracket
.NextRound:
	callasm CupHealTeam
	readmem wWorldCupRoundSize
	ifequalfwd 2, .Final
	showtext .SemifinalText
	sjumpfwd .Bracket
.Final:
	showtext .FinalText
.Bracket:
	callasm WorldCupShowBracket ; (Link Edition: where everyone stands)
.Pairings:
	callasm WorldCupNextPair
	iffalsefwd .Battle
	showtext .PairText
	sjump .Pairings
.Battle:
	winlosstext .WinText, .LossText
	callasm WorldCupLoadOpponent
	loadvar VAR_BATTLETYPE, BATTLETYPE_CANLOSE
	startbattle
	reloadmap
	iftruefwd .Lost
	loadmem wWorldCupPairCursor, 2 ; (the trainers' own matches this round)
.Results:
	callasm WorldCupNextResult
	iffalsefwd .Advance
	ifequalfwd 2, .Upset
	showtext .ResultText
	sjump .Results
.Upset:
	showtext .UpsetText
	sjump .Results
.Advance:
	callasm WorldCupAdvance
	iftrue .NextRound
	callasm WorldCupShowBracket
	callasm CupEnd
	advflagset ADVF_WORLD_SOLO_WIN
	callasm CupWin
	opentext
	iffalsefwd .Again
	setevent EVENT_WORLD_CUP_PRIZE_PENDING
	writetext .ChampionText
	promptbutton
.FirstPrize:
	verbosegiveitem ABILITYPATCH, iffalse_jumpopenedtext .PendingText
	clearevent EVENT_WORLD_CUP_PRIZE_PENDING
	jumpopenedtext .ReturnText
.Again:
	writetext .ChampionText
	promptbutton
	verbosegiveitem BOTTLE_CAP, iffalse_endtext
	jumpopenedtext .ReturnText
.Lost:
	callasm CupEnd
	showtext .OutText
	; the rest of the bracket, played out: who became champion
	callasm WorldCupPlayOut
	callasm WorldCupShowBracket
	end
.WrongSize:
	jumpopenedtext .SizeText

.WelcomeText:
	text "Welcome to the"
	line "World Championship"
	para "Eight entrants."
	line "Six #mon each,"
	cont "at level 50."
	para "Win three rounds."
	line "We'll heal your"
	cont "team between them."
	para "Entry is free."
	line "Ready for a draw?"
	done
.SizeText:
	text "Bring a full team"
	line "of six #mon."
	para "Eggs can't enter."
	done
.QuarterfinalText:
	text "Quarterfinals"
	para "Your match comes"
	line "first in the draw."
	done
.SemifinalText:
	text "Semifinals"
	done
.FinalText:
	text "Championship Final"
	done
.PairText:
	text_ram wStringBuffer3
	line "vs. @"
	text_ram wStringBuffer4
	text_end
.ResultText:
	text_farend _WorldCupResultText
.UpsetText:
	text_farend _WorldCupUpsetText
.WinText:
	text "You had my number."
	done
.LossText:
	text "It was my round."
	done
.ChampionText:
	text "You won the"
	line "World Championship"
	done
.PendingText:
	text "I'll hold your"
	line "prize at the desk."
	done
.ReturnText:
	text "Come back anytime"
	line "for a new draw."
	done
.OutText:
	text "You're out of"
	line "this bracket."
	para "Your team is back"
	line "in good health."
	line "You can try again"
	cont "whenever you like."
	done

IndigoPlateauCooltrainermText:
	text "At the #mon"
	line "League, you'll get"

	para "tested by the"
	line "Elite Four."

	para "You have to beat"
	line "them all. If you"

	para "lose, you have to"
	line "start all over!"
	done

PlateauSilverFestivalText:
	text "...That festival."
	line "You didn't say"
	cont "anything."
	para "I'd have hit you if"
	line "you had."
	done

PlateauSilverStationText:
	text "...You left"
	line "something where I'd"
	cont "find it."
	para "I'm not thanking"
	line "you. I'm only"
	cont "telling you that I"
	cont "found it."
	done
