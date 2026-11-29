; Eusine's morning (The Awakening of Johto; decision D6, docs/story-arcs-design.md). Eusine has chased Suicune for ten years and, in Polished
; Crystal, is back in Celadon researching the beasts. When the player has given Suicune a drink at its cove, Eusine hears of it and asks to
; see it; he waits at the cove at the next dawn, behind the trees, and meets Suicune at last: no battle, no speech about legends, one very
; long silence from a man who never stops talking. His arc is carried by action and a few lines. (Objects of maps/SuicuneCove.asm: Suicune,
; Eusine.) State: ADVF_EUSINE_ASKED, ADVF_EUSINE_COVE.

EusineCoveAskFar:
; farsjump from Eusine's Celadon script once the cove is done and his morning has not happened
	faceplayer
	advflagcheck ADVF_EUSINE_ASKED
	iftruefwd .Again
	advflagset ADVF_EUSINE_ASKED
	jumptextfaceplayer EusineCoveAskText
.Again:
	jumptextfaceplayer EusineCoveAgainText

EusineCoveFar:
	faceplayer
	advflagcheck ADVF_EUSINE_COVE
	iftrue_jumptextfaceplayer EusineCoveAfterText
	showtext EusineCoveWhisperText
	scene_begin
	musicfadeout MUSIC_NONE, 16
	scene_tint TINT_BLUE
	pause 40
	showemote EMOTE_SHOCK, LAST_TALKED, 20
	pokepic SUICUNE
	cry SUICUNE
	waitsfx
	pause 40
	closepokepic
	scene_pulse TINT_WHITE
	scene_end
	showtext EusineCoveSilenceText
	showtext EusineCoveThanksText
	advflagset ADVF_EUSINE_COVE
	advflagset ADVF_NOTE_EUSINE_COVE
	reward_point REWARD_EUSINE_COVE
	end

EusineCoveAskText:
	text "Eusine: <PLAYER>!"
	line "Is it true? Elm"
	cont "says Suicune came"
	cont "to you at the Lake"
	cont "of Rage because"
	cont "you stood STILL?"
	para "…And there's a"
	line "cove? And it"
	cont "drinks? Ten years"
	cont "I chased it, and I"
	cont "never once brought"
	cont "a drink!"
	para "I'm going there. At"
	line "dawn. I'll hide"
	cont "behind the trees"
	cont "and I won't make a"
	cont "sound. Don't tell"
	cont "it I'm coming!"
	done

EusineCoveAgainText:
	text "Eusine: Dawn. The"
	line "cove. Behind the"
	cont "trees. I'll be"
	cont "quiet. …Probably."
	done

EusineCoveWhisperText:
	text "Eusine: Shh! Over"
	line "here! Don't startle"
	cont "it!"
	para "I've been here"
	line "since before dawn."
	cont "My legs fell"
	cont "asleep. That's the"
	cont "price of science."
	done

EusineCoveSilenceText:
	text "Eusine looks at"
	line "Suicune for a very"
	cont "long time, and"
	cont "doesn't say"
	cont "anything at all."
	para "For Eusine, that"
	line "is a very long"
	cont "time."
	done

EusineCoveThanksText:
	text "Eusine: Ten years"
	line "of mornings, and"
	cont "it was never about"
	cont "running faster."
	para "Thank you,"
	line "<PLAYER>. I mean"
	cont "it. Here, take my"
	cont "notebook. The last"
	cont "page is blank. You"
	cont "write it."
	para "…I'm staying a bit"
	line "longer. Go on. I'm"
	cont "not crying. It's"
	cont "pollen."
	done

EusineCoveAfterText:
	text "Eusine: Shh! It's"
	line "drinking. I'm not"
	cont "crying. It's"
	cont "pollen."
	done

