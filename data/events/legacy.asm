; The Dragon Legacy: the Elders' Hall (The Awakening of Johto; decisions D6, D9, docs/story-arcs-design.md). After the Trial of Breath and with the
; Rising Badge, a Dragon Shrine elder opens the way to the Elders' Hall, where the clan weighs whether Clair should take the Masters' seat. The
; Elder shows the rite of the torches and the player repeats its order (a memory puzzle; a wrong torch only starts it again). The torches lit,
; Lance arrives late on purpose and says almost nothing. Clair asks the player to duel her honestly (a normal duel against her gym team: losing
; changes nothing but a retry), then asks what she should do: take the seat, travel on, or "I don't know" (she decides by what the player has
; learned: if the player has been to the first rite, she remembers). A festival follows (torches, the lake, a Dratini rising, a stone set in
; the clan's wall); Silver stands at the edge pretending he is not there. Arcs by action: Clair's pride and doubt, Lance present and silent,
; Silver unwilling to be seen to care. State: ADVC_LEGACY 1 entered, 2 torches, 3 duel, 4 done; flags ADVF_LEGACY_*, ADVF_CLAIR_STAYED/WENT.
; (Objects of maps/EldersHall.asm: three Elders, Clair, Lance, Silver, three torches, two decorative fires.)

DEF LEGACY_TORCH1 EQU 7
DEF LEGACY_TORCH2 EQU 8
DEF LEGACY_TORCH3 EQU 9
DEF LEGACY_LANCE EQU 5
DEF LEGACY_SILVER EQU 6

LegacyEntryFar:
; farsjump from the Dragon Shrine's third elder, once the Trial of Breath is passed and the Rising Badge is held
	faceplayer
	advatleast ADVC_LEGACY, 4
	iftrue_jumptextfaceplayer LegacyEntryDoneText
	opentext
	writetext LegacyEntryText
	yesorno
	iffalse_endtext
	closetext
	advatleast ADVC_LEGACY, 1
	iftruefwd .Go
	advraise ADVC_LEGACY, 1
.Go:
	warp ELDERS_HALL, 7, 17
	end

LegacyDemoRite:
; the rite's order, shown by the torches going dark and lighting again: 2, 1, 3
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_DARK
	pause 30
	disappear LEGACY_TORCH2
	playsound SFX_TALLY
	pause 25
	appear LEGACY_TORCH2
	pause 20
	disappear LEGACY_TORCH1
	playsound SFX_TALLY
	pause 25
	appear LEGACY_TORCH1
	pause 20
	disappear LEGACY_TORCH3
	playsound SFX_TALLY
	pause 25
	appear LEGACY_TORCH3
	pause 30
	scene_end
	end

LegacyElderFar:
	faceplayer
	advflagcheck ADVF_LEGACY_DONE
	iftruefwd .Done
	advflagcheck ADVF_LEGACY_PUZZLE
	iftrue_jumptextfaceplayer LegacyElderLitText
	advflagcheck ADVF_LEGACY_TALKED
	iftruefwd .Again
	showtext LegacyElderText
	advflagset ADVF_LEGACY_TALKED
	scall LegacyDemoRite
	jumptext LegacyElderYourTurnText
.Done:
	showtext LegacyElderDoneText
	reward_point REWARD_LEGACY_DONE
	end
.Again:
	opentext
	writetext LegacyElderAgainText
	yesorno
	iffalse_endtext
	closetext
	scall LegacyDemoRite
	jumptext LegacyElderYourTurnText

MACRO legacy_torch
; \1 = this torch (1-3). The rite's order is torch 2, torch 1, torch 3.
LegacyTorch\1Far:
	advflagcheck ADVF_LEGACY_PUZZLE
	iftrue_jumptext LegacyTorchLitText
	advflagcheck ADVF_LEGACY_TALKED
	iffalse_jumptext LegacyTorchColdText
	advflagcheck ADVF_LEGACY_S1
	iffalsefwd .Step1
	advflagcheck ADVF_LEGACY_S2
	iffalsefwd .Step2
	IF \1 == 3
		sjumpfwd LegacyTorchSolved
	ELSE
		sjumpfwd LegacyTorchWrong
	ENDC
.Step2:
	IF \1 == 1
		advflagset ADVF_LEGACY_S2
		sjumpfwd LegacyTorchRight
	ELSE
		sjumpfwd LegacyTorchWrong
	ENDC
.Step1:
	IF \1 == 2
		advflagset ADVF_LEGACY_S1
		sjumpfwd LegacyTorchRight
	ELSE
		sjumpfwd LegacyTorchWrong
	ENDC
ENDM

	legacy_torch 1
	legacy_torch 2
	legacy_torch 3

LegacyTorchRight:
	scene_begin
	playsound SFX_TALLY
	scene_pulse TINT_GOLD
	scene_end
	jumptext LegacyTorchRightText

LegacyTorchWrong:
	advflagclear ADVF_LEGACY_S1
	advflagclear ADVF_LEGACY_S2
	advflagclear ADVF_LEGACY_S3
	scene_begin
	scene_tint TINT_DARK
	pause 15
	scene_restore
	scene_end
	jumptext LegacyTorchWrongText

LegacyTorchSolved:
	advflagset ADVF_LEGACY_S3
	advflagset ADVF_LEGACY_PUZZLE
	advflagset ADVF_NOTE_LEGACY_HALL
	advraise ADVC_LEGACY, 2
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_GOLD
	playsound SFX_TALLY
	scene_pulse TINT_GOLD
	scene_flash 2
	scene_end
	showtext LegacyTorchSolvedText
	; Lance arrives late, on purpose
	scene_begin
	scene_enter LEGACY_LANCE, DOWN
	scene_end
	showtext LegacyLanceArrivesText
	end

LegacyLanceFar:
	faceplayer
	advflagcheck ADVF_LEGACY_DONE
	iffalsefwd .Before
	advflagcheck ADVF_CLAIR_STAYED
	iftrue_jumptextfaceplayer LegacyLanceStayedText
	jumptextfaceplayer LegacyLanceWentText
.Before:
	jumptextfaceplayer LegacyLanceWaitText

LegacyClairFar:
	faceplayer
	advflagcheck ADVF_LEGACY_DONE
	iftruefwd .After
	advflagcheck ADVF_LEGACY_PUZZLE
	iffalse_jumptextfaceplayer LegacyClairNervousText
	advflagcheck ADVF_LEGACY_DUEL
	iftruefwd .Choice
	showtext LegacyClairDuelText
	showtext LegacyLanceBeginText
.Duel:
	winlosstext LegacyClairBeatenText, LegacyClairWonText
	loadtrainer CLAIR, 1
	loadvar VAR_BATTLETYPE, BATTLETYPE_CANLOSE
	startbattle
	reloadmapafterbattle
	iftruefwd .Lost
	advflagset ADVF_LEGACY_DUEL
	advraise ADVC_LEGACY, 3
.Choice:
	opentext
	writetext LegacyClairAskText
	loadmenu .Menu
	verticalmenu
	closewindow
	ifequalfwd 1, .Stay
	ifequalfwd 2, .Go
	; "I don't know": she decides by what the player has learned
	advatleast ADVC_ECHO_SCALE, 2
	iftruefwd .Remembers
	writetext LegacyClairDecidesGoText
	waitbutton
	closetext
	sjumpfwd .Went
.Remembers:
	writetext LegacyClairRemembersText
	waitbutton
	closetext
	sjumpfwd .Stayed
.Stay:
	writetext LegacyClairStayText
	waitbutton
	closetext
.Stayed:
	advflagset ADVF_CLAIR_STAYED
	sjumpfwd .Festival
.Go:
	writetext LegacyClairGoText
	waitbutton
	closetext
.Went:
	advflagset ADVF_CLAIR_WENT
.Festival:
	scene_begin
	musicfadeout MUSIC_NONE, 16
	scene_tint TINT_GOLD
	pause 30
	scene_pulse TINT_GOLD
	pokepic DRATINI
	cry DRATINI
	scene_flash 2
	waitsfx
	pause 30
	closepokepic
	scene_pulse TINT_WHITE
	scene_end
	showtext LegacyFestivalText
	advflagset ADVF_LEGACY_DONE
	advflagset ADVF_NOTE_LEGACY_DONE
	advraise ADVC_LEGACY, 4
	appear LEGACY_SILVER
	jumptext LegacySilverAppearsText
.Lost:
	jumptextfaceplayer LegacyClairAgainText
.After:
	advflagcheck ADVF_CLAIR_STAYED
	iftrue_jumptextfaceplayer LegacyClairStayedText
	jumptextfaceplayer LegacyClairWentText
.Menu:
	db MENU_BACKUP_TILES
	menu_coords 0, 0, 17, 9
	dw .Choices
	db 1
.Choices:
	db STATICMENU_CURSOR
	db 3
	db "Take the seat@"
	db "Go travelling@"
	db "I don't know@"

LegacySilverFar:
	faceplayer
	advflagcheck ADVF_SILVER_LEGACY
	iftruefwd .Again
	advflagset ADVF_SILVER_LEGACY
	jumptextfaceplayer LegacySilverText
.Again:
	jumptextfaceplayer LegacySilverAgainText

LegacyEntryText:
	text "Elder: Is a door a"
	line "door if no one"
	cont "opens it? The"
	cont "Elders will"
	cont "receive you in the"
	cont "Hall. Clair is"
	cont "waiting."
	para "Follow me?"
	done

LegacyEntryDoneText:
	text "Elder: The Hall"
	line "remembers you. So"
	cont "do we."
	done

LegacyElderText:
	text "Elder: A stranger"
	line "at the clan's hall."
	cont "Is a stranger ever"
	cont "only a stranger?"
	para "Clair has come for"
	line "the Masters' seat."
	cont "She has the badge."
	cont "But is a badge a"
	cont "seat?"
	para "So we ask the old"
	line "rite. The torches"
	cont "answer when they"
	cont "are called in the"
	cont "order the first"
	cont "Master called"
	cont "them. Watch, then"
	cont "answer in kind."
	done

LegacyElderYourTurnText:
	text "Elder: Did you see"
	line "it? Then go to the"
	cont "flames."
	done

LegacyElderAgainText:
	text "Elder: Shall I"
	line "show the rite"
	cont "again?"
	done

LegacyElderLitText:
	text "Elder: The torches"
	line "have answered."
	cont "Clair waits at the"
	cont "water. A duel is"
	cont "the second half of"
	cont "the rite."
	done

LegacyElderDoneText:
	text "Elder: A festival"
	line "is a rite too. Is"
	cont "it not?"
	done

LegacyTorchColdText:
	text "A cold torch. The"
	line "Elder hasn't asked"
	cont "the rite of you"
	cont "yet."
	done

LegacyTorchRightText:
	text "The flame answers,"
	line "warm and gold."
	done

LegacyTorchWrongText:
	text "The flames gutter,"
	line "all three at once."
	cont "Whatever the order"
	cont "was, that wasn't"
	cont "it."
	para "Ask the Elder to"
	line "show the rite"
	cont "again."
	done

LegacyTorchLitText:
	text "The torch burns"
	line "steady."
	done

LegacyTorchSolvedText:
	text "The third flame"
	line "answers, and light"
	cont "runs from torch to"
	cont "torch, across the"
	cont "lake and up the"
	cont "wall of scales."
	cont "The whole hall"
	cont "turns gold."
	done

LegacyLanceArrivesText:
	text "Lance: …I'm late."
	line "Good. I wanted to"
	cont "see this part."
	done

LegacyLanceWaitText:
	text "Lance: Don't mind"
	line "me. I came to"
	cont "watch her."
	done

LegacyLanceStayedText:
	text "Lance: She stays."
	line "Good. The clan"
	cont "needs someone who"
	cont "argues with the"
	cont "Elders."
	para "You were at the"
	line "Lake of Rage. The"
	cont "red Gyarados. I"
	cont "remember."
	done

LegacyLanceWentText:
	text "Lance: She goes."
	line "She'll be back."
	cont "They always come"
	cont "back. I did."
	para "You were at the"
	line "Lake of Rage. The"
	cont "red Gyarados. I"
	cont "remember."
	done

LegacyClairNervousText:
	text "Clair: …Don't look"
	line "at me like that."
	cont "I'm not nervous. I'm"
	cont "concentrating."
	para "Go and talk to the"
	line "Elder. Please."
	done

LegacyClairDuelText:
	text "Clair: The Elders"
	line "want to know if a"
	cont "Master is made of"
	cont "rites or of"
	cont "battles. So."
	para "One duel. Honest."
	line "No holding back,"
	cont "or I'll know."
	done

LegacyLanceBeginText:
	text "Lance: Begin."
	done

LegacyClairBeatenText:
	text "Clair: …Tch. All"
	line "right. You beat"
	cont "me, fairly."
	done

LegacyClairWonText:
	text "Clair: Not yet."
	line "Come at me again"
	cont "when you're ready."
	done

LegacyClairAgainText:
	text "Clair: Whenever"
	line "you're ready. I'm"
	cont "not going"
	cont "anywhere."
	cont "Apparently that's"
	cont "the point."
	done

LegacyClairAskText:
	text "Clair: A badge is"
	line "a badge. A seat is"
	cont "for someone who"
	cont "isn't afraid of"
	cont "being wrong."
	para "I'm afraid of being"
	line "wrong. I've been"
	cont "afraid for years."
	cont "Everyone thinks I"
	cont "was born sure."
	para "What would you do?"
	line "Don't say “whatever"
	cont "you like.” Pick."
	done

LegacyClairStayText:
	text "Clair: Stay. …Yes."
	line "Someone has to"
	cont "argue with the"
	cont "Elders."
	done

LegacyClairGoText:
	text "Clair: Go. …I'll"
	line "come back."
	cont "Probably. With"
	cont "stories."
	done

LegacyClairRemembersText:
	text "Clair: You don't"
	line "know. That's"
	cont "honest. …The first"
	cont "scale. Someone"
	cont "helped her, didn't"
	cont "they? Whoever she"
	cont "was."
	para "I'll stay. I'll let"
	line "someone help me,"
	cont "too."
	done

LegacyClairDecidesGoText:
	text "Clair: You don't"
	line "know. That's"
	cont "honest. Fine. Then"
	cont "I decide."
	para "I'm going. The Den"
	line "isn't going"
	cont "anywhere, and"
	cont "neither am I, not"
	cont "really."
	done

LegacyClairStayedText:
	text "Clair: The Elders"
	line "are insufferable."
	cont "I love it. Don't"
	cont "tell them."
	done

LegacyClairWentText:
	text "Clair: Blackthorn"
	line "will wait. I'll be"
	cont "back for the"
	cont "festival."
	cont "Probably."
	done

LegacyFestivalText:
	text "The Elders strike"
	line "a bell, and the"
	cont "whole hall"
	cont "answers: torches,"
	cont "lake and wall."
	cont "Dratini rise out"
	cont "of the water, one"
	cont "after another, as"
	cont "if the lake were"
	cont "counting."
	para "The clan cheers."
	line "Clair doesn't. She's"
	cont "busy not crying."
	cont "Lance claps once,"
	cont "very slowly."
	para "A new stone is set"
	line "into the wall of"
	cont "scales. It has her"
	cont "name on it, and"
	cont "below, in smaller"
	cont "letters, a second"
	cont "name: yours."
	done

LegacySilverAppearsText:
	text "Somebody at the"
	line "edge of the crowd"
	cont "is pretending very"
	cont "hard not to be"
	cont "there."
	done

LegacySilverText:
	text "Silver: …Don't. I"
	line "was passing."
	para "Tch. Don't look at"
	line "me like that."
	done

LegacySilverAgainText:
	text "Silver: …That"
	line "duel. Your Pokémon"
	cont "listen to you."
	para "Don't get used to"
	line "hearing that."
	done

