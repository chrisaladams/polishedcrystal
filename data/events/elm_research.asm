; Prof. Elm's field research (The Awakening of Johto): the journal request, the Research Wall, and the
; research questions he asks by phone. He asks only for looking, never for fetching: the answers are
; things the player sees (Route 30 and Route 31 observation spots) and writes in the Field Notes.

ElmResearchTalk:
; farscall from ProfElmScript, text window open. Returns hScriptVar = TRUE if Elm said something of his
; research (the conversation is over), FALSE to go on with his usual talk.
	advflagcheck ADVF_ELM_JOURNAL
	iftruefwd .HaveJournal
	advflagcheck ADVF_DAWN_SEEN
	iffalsefwd .Nothing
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
	iffalsefwd .Nothing
	advflagcheck ADVF_ELM_Q3_TALKED
	iftruefwd .Nothing
	advflagset ADVF_ELM_Q3_TALKED
	writetext ElmQ3Text
.Handled:
	waitbutton
	closetext
	setval TRUE
	end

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
