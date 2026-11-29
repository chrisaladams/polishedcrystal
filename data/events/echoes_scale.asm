; Echoes of the Forest, episode 4: The First Scale (The Awakening of Johto, the Celebi episodes; docs/celebi-design.md). After the Trial of
; Breath, with the feather, the Dragon's Den lake remembers its first rite and Celebi carries the player there. A young master (Rin,
; Clair's ancestor: proud, prickly, afraid of failing) cannot answer the water's beats; the Elder will not help; the player counts the
; beats with her, as often as it takes. When the water answers, a Dratini rises. The verb is the Trial of Breath's own rhythm, here as
; its origin and for someone else. A slip: no saving, Celebi brings the player home on request. (Objects of maps/DragonsDenPast.asm: the
; Elder, Rin, Celebi, a Dratini, then the torches.)

DEF SCALEPAST_DRATINI EQU 4

EchoScaleElderFar:
	faceplayer
	advflagcheck ADVF_ECHO4_DONE
	iftruefwd .Done
	advflagset ADVF_ECHO4_ELDER
	jumptextfaceplayer EchoScaleElderText
.Done:
	jumptextfaceplayer EchoScaleElderDoneText

EchoScaleRinFar:
	faceplayer
	advflagcheck ADVF_ECHO4_DONE
	iftruefwd .After
	opentext
	advflagcheck ADVF_ECHO4_ELDER
	iftruefwd .Ready
	writetext EchoScaleRinTooSoonText
	waitbutton
	closetext
	end
.Ready:
	writetext EchoScaleRinIntroText
	promptbutton
	closetext
	pause 20
	callasm BreathPlay
	opentext
	writetext EchoScaleRinFailText
	promptbutton
	writetext EchoScaleRinAskText
	yesorno
	iffalse_endtext
	closetext
.Try:
	pause 20
	callasm BreathPlay
	callasm BreathListen
	iftruefwd .Pass
	opentext
	writetext EchoScaleRinAgainText
	yesorno
	iftruefwd .TryAgain
	closetext
	end
.TryAgain:
	closetext
	sjump .Try
.Pass:
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_BLUE
	showemote EMOTE_SPARKLE_GREEN, PLAYER, 15
	scene_pulse TINT_GOLD
	appear SCALEPAST_DRATINI
	pokepic DRATINI
	cry DRATINI
	scene_pulse TINT_WHITE
	waitsfx
	pause 20
	closepokepic
	scene_flash 1
	scene_end
	showtext EchoScaleRinWinText
	advflagset ADVF_ECHO4_DONE
	advflagset ADVF_NOTE_ECHO4_RITE
	advraise ADVC_ECHO_SCALE, 2
	reward_point REWARD_ECHO4_SCALE
	end
.After:
	jumptextfaceplayer EchoScaleRinAfterText

EchoScaleDratiniFar:
	cry DRATINI
	jumptext EchoScaleDratiniText

EchoScalePresentFar:
	advatleast ADVC_ECHO_SCALE, 3
	iftrue_jumptext EchoScalePresentSeenText
	showtext EchoScalePresentText
	advflagset ADVF_ECHO4_PRESENT
	advflagset ADVF_NOTE_ECHO4_NOW
	advraise ADVC_ECHO_SCALE, 3
	end

EchoScaleOfferText:
	text "The water rises"
	line "and falls, slow,"
	cont "as it always has."
	cont "The feather in"
	cont "your pocket warms."
	para "Something here"
	line "remembers the"
	cont "first time. Hold"
	cont "still?"
	done

EchoScaleElderText:
	text "Elder: Tonight the"
	line "youngest of us"
	cont "answers the water,"
	cont "as every Master"
	cont "has, since the"
	cont "first."
	para "She has failed"
	line "twice. I will not"
	cont "help her. If she"
	cont "cannot answer it,"
	cont "she cannot lead."
	para "…You may talk to"
	line "her. A stranger is"
	cont "not help. A"
	cont "stranger is only"
	cont "company."
	done

EchoScaleElderDoneText:
	text "Elder: The water"
	line "answered. I did"
	cont "not help, and"
	cont "neither, strictly,"
	cont "did you."
	para "Let her think so."
	line "Let the clan"
	cont "remember a scale"
	cont "was given tonight."
	done

EchoScaleRinTooSoonText:
	text "Rin: Who are you?"
	line "Don't answer. I'm"
	cont "busy."
	para "Go and talk to the"
	line "Elder if you want"
	cont "to be useful."
	done

EchoScaleRinIntroText:
	text "Rin: Fine. You may"
	line "watch. You may NOT"
	cont "laugh."
	para "The water gives"
	line "four beats. I"
	cont "answer them. That's"
	cont "all. Listen."
	done

EchoScaleRinFailText:
	text "Rin: …Too early."
	line "Again too early!"
	cont "The water's beat is"
	cont "slower than I"
	cont "think it is."
	para "It's always slower"
	line "than I think it"
	cont "is."
	done

EchoScaleRinAskText:
	text "Rin: Could you"
	line "count with me? Not"
	cont "help. Count."
	para "Don't tell the"
	line "Elder."
	done

EchoScaleRinAgainText:
	text "The water stays"
	line "still. Rin glares"
	cont "at it, not at you."
	para "Rin: Again."
	line "Please?"
	done

EchoScaleRinWinText:
	text "The water answers"
	line "back, once, twice,"
	cont "and again, and a"
	cont "thin blue shape"
	cont "rises out of the"
	cont "lake and looks at"
	cont "Rin."
	para "Rin: …It's a"
	line "Dratini. It's"
	cont "looking at me. Why"
	cont "is it looking at"
	cont "me?"
	para "Rin: I did it. We"
	line "did it. Don't tell"
	cont "anyone. I mean it."
	cont "…Thank you."
	done

EchoScaleRinAfterText:
	text "Rin: I'm going to"
	line "name it something"
	cont "dignified. Don't"
	cont "ask what."
	para "And if anyone"
	line "asks, I answered"
	cont "the water by"
	cont "myself."
	done

EchoScaleDratiniText:
	text "The little Dratini"
	line "peeks at you from"
	cont "the water, then"
	cont "flicks its tail"
	cont "and ducks back"
	cont "down."
	done

EchoScalePresentText:
	text "A stone shaped"
	line "like a scale is"
	cont "set into the"
	cont "shrine's wall. It's"
	cont "old and smooth,"
	cont "and one edge is"
	cont "worn the way a"
	cont "thumb would wear"
	cont "it."
	para "You know who gave"
	line "it, and who"
	cont "pretended she"
	cont "hadn't."
	done

EchoScalePresentSeenText:
	text "The scale-shaped"
	line "stone, worn at one"
	cont "edge by an old"
	cont "thumb."
	done

