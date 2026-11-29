; The Ember Hollow (The Awakening of Johto, the Three Beasts): Entei's own place, under the Burned Tower. The ash opens onto it once
; Entei's tracks have been followed to the end (data/events/beast_ends.asm). Three stone hearths have gone cold. The player takes a spark
; from the fire that burns by the steps and carries it to each hearth in turn, as often as it takes: once all three burn, Entei comes out
; of the dark and settles by the fire. No battle; a place, a task with a verb of its own (carrying fire), and a conclusion.
; (Objects of maps/EmberHollow.asm, in order: the fire by the steps, the three lit hearths, Entei.)

DEF EMBER_FIRE1 EQU 2
DEF EMBER_FIRE2 EQU 3
DEF EMBER_FIRE3 EQU 4
DEF EMBER_ENTEI EQU 5

EmberSeeFar:
; the first step down into the hollow
	advflagcheck ADVF_EMBER_SEEN
	iftrue_jumptext EmberHollowEmptyText
	advflagset ADVF_EMBER_SEEN
	advflagset ADVF_NOTE_EMBER_HOLLOW
	jumptext EmberSeeText

EmberSourceFar:
	advflagcheck ADVF_EMBER_DONE
	iftrue_jumptext EmberSourceDoneText
	advflagcheck ADVF_EMBER_SPARK
	iftrue_jumptext EmberHaveSparkText
	opentext
	writetext EmberSourceText
	yesorno
	iffalse_endtext
	writetext EmberTakeSparkText
	waitbutton
	closetext
	advflagset ADVF_EMBER_SPARK
	end

MACRO ember_hearth
; \1 = the hearth's number, \2 = its flag, \3 = its lit object
EmberHearth\1Far:
	advflagcheck \2
	iftrue_jumptext EmberHearthLitText
	advflagcheck ADVF_EMBER_SPARK
	iffalse_jumptext EmberHearthColdText
	scene_begin
	scene_tint TINT_GOLD
	pause 15
	appear \3
	scene_flash 1
	scene_pulse TINT_RED
	scene_end
	advflagclear ADVF_EMBER_SPARK
	advflagset \2
	showtext EmberHearthLightsText
	sjumpfwd EmberCheckAllLit
ENDM

	ember_hearth 1, ADVF_EMBER_H1, EMBER_FIRE1
	ember_hearth 2, ADVF_EMBER_H2, EMBER_FIRE2
	ember_hearth 3, ADVF_EMBER_H3, EMBER_FIRE3

EmberCheckAllLit:
	advflagcheck ADVF_EMBER_H1
	iffalsefwd .Done
	advflagcheck ADVF_EMBER_H2
	iffalsefwd .Done
	advflagcheck ADVF_EMBER_H3
	iffalsefwd .Done
	; all three burn: Entei comes out of the dark
	scene_begin
	musicfadeout MUSIC_NONE, 16
	scene_tint TINT_RED
	pause 30
	scene_pulse TINT_GOLD
	appear EMBER_ENTEI
	pokepic ENTEI
	cry ENTEI
	waitsfx
	pause 30
	closepokepic
	scene_flash 1
	scene_end
	showtext EmberEnteiText
	advflagset ADVF_EMBER_DONE
	advflagset ADVF_NOTE_EMBER_ENTEI
	reward_point REWARD_EMBER_ENTEI
.Done:
	end

EmberEnteiFar:
	cry ENTEI
	jumptext EmberEnteiAfterText

EmberSeeText:
	text "Warm rock, red"
	line "light, and the"
	cont "smell of old"
	cont "smoke."
	para "Three stone"
	line "hearths stand dark"
	cont "in the cave. By"
	cont "the steps, one"
	cont "fire burns bright"
	cont "and alone."
	done

EmberHollowEmptyText:
	text "The cave is warm,"
	line "the way a kitchen"
	cont "is warm."
	done

EmberSourceText:
	text "A fire burns here,"
	line "steady and bright,"
	cont "the only one in"
	cont "the cave."
	para "Take a spark from"
	line "it?"
	done

EmberTakeSparkText:
	text "You cup a spark in"
	line "your hands. It"
	cont "glows and stays"
	cont "warm. Quick, to a"
	cont "cold hearth!"
	done

EmberHaveSparkText:
	text "You're already"
	line "carrying a spark."
	cont "It's warm, and it's"
	cont "waiting for a"
	cont "hearth."
	done

EmberSourceDoneText:
	text "The fire by the"
	line "steps burns warm"
	cont "and content."
	done

EmberHearthColdText:
	text "A cold stone"
	line "hearth, black with"
	cont "old ash. A fire"
	cont "from the steps"
	cont "might wake it up."
	done

EmberHearthLightsText:
	text "The spark catches,"
	line "and the hearth"
	cont "blazes!"
	para "The whole cave"
	line "gets a little"
	cont "warmer."
	done

EmberHearthLitText:
	text "The hearth glows,"
	line "warm and orange."
	done

EmberEnteiText:
	text "Something big"
	line "moves in the red"
	cont "light. Entei steps"
	cont "out of the dark,"
	cont "fire in its mane,"
	cont "and stops."
	para "It looks at the"
	line "three hearths."
	cont "Then it looks at"
	cont "you. It sits down"
	cont "by the warmest"
	cont "fire and lets out"
	cont "a long, warm"
	cont "breath, as if it"
	cont "had been waiting"
	cont "for someone to"
	cont "bring the warmth"
	cont "back."
	done

EmberEnteiAfterText:
	text "Entei's warm breath"
	line "fogs the cold air."
	cont "It doesn't mind if"
	cont "you stay."
	done

