; Prof. Elm's field research (The Awakening of Johto): the journal request, the Research Wall, and the
; research questions he asks by phone. He asks only for looking, never for fetching: the answers are
; things the player sees (Route 30 and Route 31 observation spots) and writes in the Field Notes.

ElmResearchTalk:
; farscall from ProfElmScript, text window open. Returns hScriptVar = TRUE if Elm said something of his
; research (the conversation is over), FALSE to go on with his usual talk.
	advflagcheck ADVF_ELM_JOURNAL
	iftruefwd .HaveJournal
	advflagcheck ADVF_DAWN_SEEN
	iffalse .Nothing
	writetext ElmJournalText1
	promptbutton
	closetext
	advflagset ADVF_ELM_JOURNAL
	advflagset ADVF_NOTE_JOURNAL
	advraise ADVC_ELM_RESEARCH, 1
	farscall ElmPutUpWall
	opentext
	writetext ElmJournalText2
	waitbutton
	closetext
	specialphonecall SPECIALCALL_ELM_RESEARCH
	setval TRUE
	end

.HaveJournal:
	advflagcheck ADVF_NOTE_ODD_BIRDS
	iffalsefwd .Q2
	advflagcheck ADVF_ELM_Q1_TALKED
	iftruefwd .Q2
	advflagset ADVF_ELM_Q1_TALKED
	writetext ElmQ1Text
	sjumpfwd .Handled
.Q2:
	advflagcheck ADVF_NOTE_OLD_TREE
	iffalsefwd .Q3
	advflagcheck ADVF_ELM_Q2_TALKED
	iftruefwd .Q3
	advflagset ADVF_ELM_Q2_TALKED
	writetext ElmQ2Text
	sjumpfwd .Handled
.Q3:
	advflagcheck ADVF_NOTE_SHORE
	iffalsefwd .React
	advflagcheck ADVF_ELM_Q3_TALKED
	iftruefwd .React
	advflagset ADVF_ELM_Q3_TALKED
	writetext ElmQ3Text
.Handled:
	waitbutton
	closetext
	setval TRUE
	end

; Elm reads the player's journal on his wall. When the player has written down a discovery, he reacts to it, once.
.React:
	advflagcheck ADVF_NOTE_BELLS_RESTORED
	iffalsefwd .RKurt
	advflagcheck ADVF_ELM_R_BELLS
	iftruefwd .RKurt
	advflagset ADVF_ELM_R_BELLS
	writetext ElmReactBellsText
	sjump .Handled
.RKurt:
	advflagcheck ADVF_NOTE_KURT_FIXED
	iffalsefwd .RLost
	advflagcheck ADVF_ELM_R_KURT
	iftruefwd .RLost
	advflagset ADVF_ELM_R_KURT
	writetext ElmReactKurtText
	sjump .Handled
.RLost:
	advflagcheck ADVF_NOTE_LOST_SOLVED
	iffalsefwd .RAlph
	advflagcheck ADVF_ELM_R_LOST
	iftruefwd .RAlph
	advflagset ADVF_ELM_R_LOST
	writetext ElmReactLostText
	sjump .Handled
.RAlph:
	advflagcheck ADVF_NOTE_ALPH_READING
	iffalsefwd .RHall
	advflagcheck ADVF_ELM_R_ALPH
	iftruefwd .RHall
	advflagset ADVF_ELM_R_ALPH
	writetext ElmReactAlphText
	sjump .Handled
.RHall:
	advflagcheck ADVF_ELM_R_HALL
	iftruefwd .RBreath
	advflagcheck ADVF_HALL_DISTURBED
	iftruefwd .RHallDisturbed
	advflagcheck ADVF_HALL_LEFT
	iftruefwd .RHallLeft
	advflagcheck ADVF_HALL_LISTENED
	iffalsefwd .RBreath
	advflagset ADVF_ELM_R_HALL
	writetext ElmReactHallListenedText
	sjump .Handled
.RHallDisturbed:
	advflagset ADVF_ELM_R_HALL
	writetext ElmReactHallDisturbedText
	sjump .Handled
.RHallLeft:
	advflagset ADVF_ELM_R_HALL
	writetext ElmReactHallLeftText
	sjump .Handled
.RBreath:
	advflagcheck ADVF_NOTE_BREATH
	iffalsefwd .RQuiet
	advflagcheck ADVF_ELM_R_BREATH
	iftruefwd .RQuiet
	advflagset ADVF_ELM_R_BREATH
	writetext ElmReactBreathText
	sjump .Handled
.RQuiet:
	advflagcheck ADVF_NOTE_QUIET_WATER
	iffalsefwd .RRecords
	advflagcheck ADVF_ELM_R_QUIET
	iftruefwd .RRecords
	advflagset ADVF_ELM_R_QUIET
	writetext ElmReactQuietText
	sjump .Handled
.RRecords:
	advflagcheck ADVF_RECORDS_GIVEN
	iffalsefwd .RVigil
	advflagcheck ADVF_ELM_R_RECORDS
	iftruefwd .RVigil
	advflagset ADVF_ELM_R_RECORDS
	writetext ElmReactRecordsText
	sjump .Handled
.RVigil:
	advflagcheck ADVF_NOTE_VIGIL
	iffalsefwd .Lead
	advflagcheck ADVF_ELM_R_VIGIL
	iftruefwd .RAwakening
	advflagset ADVF_ELM_R_VIGIL
	writetext ElmReactVigilText
	sjump .Handled
.RAwakening:
; R4-1 (data/events/awakening.asm): after the vigil and his reaction to it, Elm presents the Album, once
	advflagcheck ADVF_AWAKENING
	iftruefwd .Lead
	advflagset ADVF_AWAKENING
	closetext
	farscall ElmAwakeningFar
	setval TRUE
	end

; With nothing to react to, Elm points the player at somewhere worth a look: one hint at a time, only once the player is far
; enough along to get there, and only for what the player has not found yet.
.Lead:
	advflagcheck ADVF_ELM_L_ALPH
	iftruefwd .LEchoes
	advflagcheck ADVF_HALE_MET
	iftruefwd .LEchoes
	advflagset ADVF_ELM_L_ALPH
	writetext ElmLeadAlphText
	sjump .Handled
.LEchoes:
	checkflag ENGINE_HIVEBADGE
	iffalsefwd .LKurt
	advflagcheck ADVF_ELM_L_ECHOES
	iftruefwd .LKurt
	advatleast ADVC_ECHOES, 1
	iftruefwd .LKurt
	advflagset ADVF_ELM_L_ECHOES
	writetext ElmLeadEchoesText
	sjump .Handled
.LKurt:
	checkflag ENGINE_HIVEBADGE
	iffalsefwd .LLost
	advflagcheck ADVF_ELM_L_KURT
	iftruefwd .LLost
	advflagcheck ADVF_NOTE_KURT_FIXED
	iftruefwd .LLost
	advflagset ADVF_ELM_L_KURT
	writetext ElmLeadKurtText
	sjump .Handled
.LLost:
	checkflag ENGINE_PLAINBADGE
	iffalsefwd .LSea
	advflagcheck ADVF_ELM_L_LOST
	iftruefwd .LSea
	advflagcheck ADVF_NOTE_LOST_CLUES
	iftruefwd .LSea
	advflagset ADVF_ELM_L_LOST
	writetext ElmLeadLostText
	sjump .Handled
.LSea:
	checkflag ENGINE_FOGBADGE
	iffalsefwd .LVigil
	advflagcheck ADVF_ELM_L_SEA
	iftruefwd .LVigil
	advflagcheck ADVF_NOTE_BEACON
	iftruefwd .LVigil
	advflagset ADVF_ELM_L_SEA
	writetext ElmLeadSeaText
	sjump .Handled
.LVigil:
	advflagcheck ADVF_FEATHER_RAIN
	iffalsefwd .LStation
	advflagcheck ADVF_ELM_L_VIGIL
	iftruefwd .LStation
	advflagcheck ADVF_NOTE_VIGIL
	iftruefwd .LStation
	advflagset ADVF_ELM_L_VIGIL
	writetext ElmLeadVigilText
	sjump .Handled
.LStation:
	checkflag ENGINE_GLACIERBADGE
	iffalsefwd .Nothing
	advflagcheck ADVF_ELM_L_STATION
	iftruefwd .Nothing
	advflagcheck ADVF_NOTE_STATION_FOUND
	iftruefwd .Nothing
	advflagset ADVF_ELM_L_STATION
	writetext ElmLeadStationText
	sjump .Handled

.Nothing:
	setval FALSE
	end

ElmPutUpWall:
	; the wall goes up while the player watches
	showemote EMOTE_SPARKLE, PLAYER, 10
	changeblock 4, 0, $3e
	changeblock 6, 0, $3f
	reanchormap
	refreshmap
	advflagset ADVF_WALL_SHOWN
	end

ElmResearchPhoneScript:
	advatleast ADVC_ELM_RESEARCH, 4
	iftruefwd .Bells
	advatleast ADVC_ELM_RESEARCH, 3
	iftruefwd .Q3
	advatleast ADVC_ELM_RESEARCH, 2
	iftruefwd .Q2
	farwritetext ElmPhoneQ1Text
	sjumpfwd .Done
.Q2:
	farwritetext ElmPhoneQ2Text
	sjumpfwd .Done
.Q3:
	farwritetext ElmPhoneQ3Text
	sjumpfwd .Done
.Bells:
	farwritetext ElmPhoneBellsText
.Done:
	specialphonecall SPECIALCALL_NONE
	end

ElmJournalText1:
	text "Prof. Elm:"
	line "<PLAYER>! Lyra"
	cont "just burst in"
	cont "babbling about a"
	cont "rainbow and a"
	cont "giant shadow!"
	para "Wait. A feather?!"
	line "May I see it? …Oh"
	cont "my. I have no name"
	cont "for this. None!"
	cont "Isn't that"
	cont "wonderful?"
	para "I won't ask you for"
	line "answers. I'd like"
	cont "you to keep a"
	cont "journal. Just what"
	cont "you see: where,"
	cont "when, and in what"
	cont "light."
	para "It's in your Field"
	line "Book, under Field"
	cont "Notes. I'll pin"
	cont "mine to the wall!"
	done

ElmJournalText2:
	text "Prof. Elm: There!"
	line "Mine are up. Yours"
	cont "will join them as"
	cont "you write."
	para "I'll call when I"
	line "have a question."
	cont "And please keep"
	cont "that feather away"
	cont "from Lyra. She'll"
	cont "want to wave it"
	cont "around!"
	done

ElmQ1Text:
	text "Prof. Elm: Hm!"
	line "Pidgey and Sentret"
	cont "that stop eating"
	cont "and stare up?"
	para "Whatever flew"
	line "over, they felt it"
	cont "from the ground."
	cont "Isn't that"
	cont "fascinating?"
	done

ElmQ2Text:
	text "Prof. Elm: All the"
	line "Hoothoot facing"
	cont "east? Not a single"
	cont "one turned away?"
	para "That's a VERY"
	line "specific habit!"
	cont "Keep writing,"
	cont "<PLAYER>."
	done

ElmQ3Text:
	text "Prof. Elm: Birds,"
	line "owls, and now a"
	cont "pond, all pointing"
	cont "at Violet City!"
	para "Three small facts,"
	line "one direction. The"
	cont "oldest tower in"
	cont "Johto is there."
	cont "Ask the sages"
	cont "about its bells."
	done

ElmReactBellsText:
	text "Prof. Elm: The"
	line "sages of Sprout"
	cont "Tower wrote to me!"
	cont "The bells rang"
	cont "together? Oh, I"
	cont "wish I'd heard it."
	para "It's all in your"
	line "notes. Of course"
	cont "it is. Wonderful"
	cont "work!"
	done

ElmReactKurtText:
	text "Prof. Elm:"
	line "Propping a flue"
	cont "open, that's all it"
	cont "took? The best"
	cont "answers are always"
	cont "small."
	para "Poor Kurt. I bet"
	line "he's still"
	cont "grumbling about"
	cont "it!"
	done

ElmReactLostText:
	text "Prof. Elm: A"
	line "Meowth with a nest"
	cont "of lost scarves!"
	cont "I've lost three"
	cont "pens in Goldenrod."
	cont "I'm going to look"
	cont "for them."
	para "…Don't tell Lyra I"
	line "said that."
	done

ElmReactAlphText:
	text "Prof. Elm: Hale"
	line "wrote that you"
	cont "compared the"
	cont "records together."
	cont "“Nobody agrees,”"
	cont "he said, and he"
	cont "sounded thrilled."
	para "That's science for"
	line "you!"
	done

ElmReactHallDisturbedText:
	text "Prof. Elm: You"
	line "woke something"
	cont "under the Whirl"
	cont "Islands?! That was"
	cont "brave. Or"
	cont "reckless. Probably"
	cont "both."
	para "I'm glad you're in"
	line "one piece,"
	cont "<PLAYER>."
	done

ElmReactHallLeftText:
	text "Prof. Elm: You"
	line "found a sealed"
	cont "hall under the"
	cont "Whirl Islands, and"
	cont "you left it"
	cont "sleeping?"
	para "That might be the"
	line "wisest note on my"
	cont "wall. Some"
	cont "questions can"
	cont "wait."
	done

ElmReactHallListenedText:
	text "Prof. Elm: You"
	line "stood in a sealed"
	cont "hall and listened"
	cont "to the sea"
	cont "breathe? Only you,"
	cont "<PLAYER>."
	para "I'd have talked the"
	line "whole time. I"
	cont "always do."
	done

ElmReactBreathText:
	text "Prof. Elm: A lake"
	line "in the Dragon's Den"
	cont "that answers"
	cont "patience, not"
	cont "power? I should"
	cont "tell my students."
	para "They'd never"
	line "believe it."
	done

ElmReactQuietText:
	text "Prof. Elm:"
	line "Suicune, at dawn,"
	cont "because you stood"
	cont "still?! Eusine"
	cont "will faint."
	para "I'll mail him a"
	line "card. A very large"
	cont "card."
	done

ElmReactRecordsText:
	text "Prof. Elm: The"
	line "Station records."
	cont "I've read them"
	cont "twice now. Forced"
	cont "evolution, and the"
	cont "Cinnabar lab"
	cont "behind it all."
	para "It's awful. I'll"
	line "keep them safe."
	cont "Thank you for"
	cont "bringing them to"
	cont "me."
	done

ElmReactVigilText:
	text "Prof. Elm: You"
	line "were at the top of"
	cont "the Tin Tower at"
	cont "dawn?! What was it"
	cont "like?"
	para "…No, wait. I read"
	line "your note. I'm"
	cont "very, very"
	cont "jealous."
	done

ElmLeadAlphText:
	text "Prof. Elm: Have"
	line "you met Prof. Hale"
	cont "at the Ruins of"
	cont "Alph? He studies"
	cont "the Unown."
	para "He's written to me"
	line "three times about"
	cont "a hum at night."
	cont "Take your journal!"
	done

ElmLeadEchoesText:
	text "Prof. Elm: The"
	line "charcoal burners"
	cont "in Ilex Forest say"
	cont "the old shrine's"
	cont "bell tells them"
	cont "the hour. At first"
	cont "light, they say."
	para "Maybe bring that"
	line "feather along. I'd"
	cont "love to know what"
	cont "you see."
	done

ElmLeadKurtText:
	text "Prof. Elm: I hear"
	line "Kurt's oven in"
	cont "Azalea has gone"
	cont "cold. There's a"
	cont "charcoal pit in"
	cont "Ilex Forest that"
	cont "might explain why."
	para "Just a hunch."
	line "Hunches are"
	cont "allowed."
	done

ElmLeadLostText:
	text "Prof. Elm: A man"
	line "at Goldenrod"
	cont "Station swears his"
	cont "gloves keep"
	cont "vanishing. Neatly"
	cont "bitten ones."
	cont "Nobody believes"
	cont "him."
	para "I believe him. Go"
	line "and look,"
	cont "<PLAYER>."
	done

ElmLeadSeaText:
	text "Prof. Elm: The old"
	line "Olivine Lighthouse"
	cont "has three mirrors"
	cont "on its upper"
	cont "floors. Sailors"
	cont "say the beam"
	cont "answers, if you"
	cont "set them just"
	cont "right."
	para "I'd love to know"
	line "who answers."
	done

ElmLeadVigilText:
	text "Prof. Elm: You've"
	line "held the feather"
	cont "in the rain? Then"
	cont "try the top of the"
	cont "Tin Tower at first"
	cont "light."
	para "If I were a"
	line "feather, that's"
	cont "where I'd want to"
	cont "be."
	done

ElmLeadStationText:
	text "Prof. Elm: My"
	line "radio hisses"
	cont "whenever I pass"
	cont "the Lake of Rage"
	cont "in a thunderstorm."
	cont "It's very odd."
	para "Static usually"
	line "comes from"
	cont "somewhere. Be"
	cont "careful out there."
	done

