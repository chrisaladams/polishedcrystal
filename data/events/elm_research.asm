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
	text "Prof. Elm: <PLAYER>!"
	line "Lyra burst in a"
	cont "minute ago, talk-"
	cont "ing about a rain-"
	cont "bow and a shadow."

	para "A feather? May I"
	line "see it?"

	para "…Remarkable. I've"
	line "no name for it."

	para "I won't ask you"
	line "to find answers."
	cont "I'd like you to"
	cont "keep a journal."

	para "What you actually"
	line "see: where, when,"
	cont "and in what light."

	para "It's in your Field"
	line "Book under Field"
	cont "Notes. I'll put"
	cont "mine on the wall."
	done

ElmJournalText2:
	text "Prof. Elm: There."

	para "Mine are up. Yours"
	line "will join them as"
	cont "you write them."

	para "I'll call when I"
	line "have a question."
	done

ElmQ1Text:
	text "Prof. Elm: Birds"
	line "that stop feeding"
	cont "and look up."

	para "Whatever passed"
	line "over, they felt"
	cont "it from below."
	done

ElmQ2Text:
	text "Prof. Elm: All the"
	line "Hoothoot facing"
	cont "east? Not one"
	cont "turned away?"

	para "That is a very"
	line "specific habit."
	cont "Keep writing."
	done

ElmQ3Text:
	text "Prof. Elm: Birds,"
	line "owls and now a"
	cont "pond, all toward"
	cont "Violet City."

	para "That's three small"
	line "facts pointing the"
	cont "same way."

	para "The oldest tower"
	line "in Johto is there."
	cont "Ask the sages"
	cont "about its bells."
	done
