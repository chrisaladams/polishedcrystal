; Echoes of the Forest, episode 2 redesigned: The Fire Night (The Awakening of Johto; docs/celebi-design.md). The Bell Tower is burning, and
; three people are trapped in its hall with one stair down: a boy, a sage and a trainer. The player gets each of them to the stair, in the
; order they choose, and the fire gets closer after each (a flash, a roar, new flames: the hall shrinks). When the third is out the rain
; comes, the fire dies and three shapes rise out of the ashes and run into the storm: the beasts, seen, not told. Nothing is lost on the
; way (no failing); what is lost cannot be undone. The verb is rescue; the tone is danger, courage, then a hush. A slip: no saving.
; State: ADVF_ECHO2_BOY / SAGE / TRAINER = got out, ADVC_ECHO_FIRE 1 slipped, 2 all three out, 3 the present's wall. (Objects of
; maps/FireTowerPast.asm: the boy, the sage, the trainer, Celebi, three fires, then three more that spread, then the three shapes.)

DEF FIRERESCUE_BOY EQU 1
DEF FIRERESCUE_SAGE EQU 2
DEF FIRERESCUE_TRAINER EQU 3
DEF FIRERESCUE_CELEBI EQU 4
DEF FIRERESCUE_SPREAD1 EQU 8
DEF FIRERESCUE_SPREAD2 EQU 9
DEF FIRERESCUE_SPREAD3 EQU 10
DEF FIRERESCUE_SHAPE1 EQU 11
DEF FIRERESCUE_SHAPE2 EQU 12
DEF FIRERESCUE_SHAPE3 EQU 13

MACRO fire_rescue
; \1 = who (flag), \2 = their object, \3 = the text before, \4 = the text as they run, \5 = their path, \6 = the fire that spreads,
; \7, \8 = the path's net displacement (scene_move skips the run, and they leave unseen, if the player stands where it would leave the update window)
	faceplayer
	advflagcheck \1
	iftrue_jumptextfaceplayer FireRescueGoneText
	showtext \3
	scene_begin
	scene_tint TINT_RED
	pause 10
	scene_move \2, \5, \7, \8
	scene_flash 1
	disappear \2
	scene_end
	showtext \4
	advflagset \1
	advraise ADVC_ECHO_FIRE, 1
	appear \6
	scene_begin
	scene_tint TINT_DARK
	scene_flash 2
	earthquake 14
	scene_pulse TINT_RED
	scene_end
	showtext FireRescueSpreadText
	sjumpfwd FireRescueCheckAllOut
ENDM

FireRescueBoyFar:
	fire_rescue ADVF_ECHO2_BOY, FIRERESCUE_BOY, FireRescueBoyText, FireRescueBoyRunText, FireRescueBoyPath, FIRERESCUE_SPREAD1, 3, 2

FireRescueSageFar:
	fire_rescue ADVF_ECHO2_SAGE, FIRERESCUE_SAGE, FireRescueSageText, FireRescueSageRunText, FireRescueSagePath, FIRERESCUE_SPREAD2, -5, 2

FireRescueTrainerFar:
	fire_rescue ADVF_ECHO2_TRAINER, FIRERESCUE_TRAINER, FireRescueTrainerText, FireRescueTrainerRunText, FireRescueTrainerPath, FIRERESCUE_SPREAD3, 0, 5

FireRescueBoyPath:
	step_right
	step_right
	step_right
	step_down
	step_down
	step_end

FireRescueSagePath:
	step_left
	step_left
	step_left
	step_left
	step_left
	step_down
	step_down
	step_end

FireRescueTrainerPath:
	step_down
	step_down
	step_down
	step_down
	step_down
	step_end

FireRescueCheckAllOut:
	advflagcheck ADVF_ECHO2_BOY
	iffalsefwd .Done
	advflagcheck ADVF_ECHO2_SAGE
	iffalsefwd .Done
	advflagcheck ADVF_ECHO2_TRAINER
	iffalsefwd .Done
	; all three are out: the rain, and three shapes out of the ashes
	scene_begin
	musicfadeout MUSIC_NONE, 16
	scene_tint TINT_BLUE
	pause 30
	scene_flash 2
	showemote EMOTE_DROPS, PLAYER, 25
	scene_place FIRERESCUE_SHAPE1, -2, -2
	scene_place FIRERESCUE_SHAPE2, 0, -2
	scene_place FIRERESCUE_SHAPE3, 2, -2
	appear FIRERESCUE_SHAPE1
	appear FIRERESCUE_SHAPE2
	appear FIRERESCUE_SHAPE3
	scene_silhouette
	cry ENTEI
	pause 10
	cry RAIKOU
	pause 10
	cry SUICUNE
	scene_move FIRERESCUE_SHAPE1, FireRescueShapeLeft, -3, 0
	scene_move FIRERESCUE_SHAPE2, FireRescueShapeUp, 0, -3
	scene_move FIRERESCUE_SHAPE3, FireRescueShapeRight, 4, 0
	disappear FIRERESCUE_SHAPE1
	disappear FIRERESCUE_SHAPE2
	disappear FIRERESCUE_SHAPE3
	scene_pulse TINT_WHITE
	scene_end
	showtext FireRescueShapesText
	advflagset ADVF_ECHO2_SHAPES
	advflagset ADVF_NOTE_ECHO2_RESCUE
	advraise ADVC_ECHO_FIRE, 2
	reward_point REWARD_ECHO2_SHAPES
.Done:
	end

FireRescueShapeLeft:
	big_step_left
	big_step_left
	big_step_left
	step_end

FireRescueShapeUp:
	big_step_up
	big_step_up
	big_step_up
	step_end

FireRescueShapeRight:
	big_step_right
	big_step_right
	big_step_right
	big_step_right
	step_end

FireRescueGoneText:
	text "The hall is a"
	line "little emptier,"
	cont "and a little"
	cont "hotter."
	done

FireRescueBoyText:
	text "Boy: The stairs! I"
	line "can see them, but"
	cont "the fire's between"
	cont "us! Please!"
	para "Stay low and stay"
	line "with me. I know"
	cont "the way."
	done

FireRescueBoyRunText:
	text "The boy bolts for"
	line "the stairs, and"
	cont "you hear his feet"
	cont "hammering all the"
	cont "way down."
	para "Boy: Thank you!"
	line "I'll tell everyone!"
	done

FireRescueSageText:
	text "Sage: I won't leave"
	line "the bells! I rang"
	cont "for the town when"
	cont "I saw the first"
	cont "flame, and I'll"
	cont "ring again!"
	para "…No. You're right."
	line "The bells can"
	cont "burn. I can't. Lead"
	cont "the way."
	done

FireRescueSageRunText:
	text "The sage hurries"
	line "for the stairs,"
	cont "her sleeves"
	cont "smoking, one hand"
	cont "on her beads. She"
	cont "doesn't look back."
	cont "She's crying."
	para "Sage: May the rain"
	line "come soon."
	done

FireRescueTrainerText:
	text "Trainer: My"
	line "Pokémon are still"
	cont "in the lower hall!"
	cont "I can't find them!"
	cont "Please, help me!"
	para "…They're out? Good."
	line "Good! Then I can"
	cont "stop shouting."
	done

FireRescueTrainerRunText:
	text "The trainer"
	line "sprints for the"
	cont "stairs with his"
	cont "hat in his hand,"
	cont "calling a name"
	cont "down the"
	cont "stairwell."
	para "Trainer: I'm"
	line "coming! Don't you"
	cont "dare go back in!"
	done

FireRescueSpreadText:
	text "CRACK! A beam"
	line "gives way and a"
	cont "wall of flame"
	cont "jumps closer. The"
	cont "hall is smaller"
	cont "than it was."
	done

FireRescueShapesText:
	text "The rain comes,"
	line "hissing on the"
	cont "embers, and the"
	cont "fire sinks to ash"
	cont "all at once."
	para "Out of the ash"
	line "three shapes rise."
	cont "They are small,"
	cont "then very much"
	cont "bigger. They shake"
	cont "out their wet"
	cont "coats and run into"
	cont "the storm, and are"
	cont "gone."
	para "You're sure you've"
	line "seen them"
	cont "somewhere before."
	done

