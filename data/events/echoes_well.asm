; Echoes of the Forest, episode 3 redesigned: The Well Before the Well (The Awakening of Johto; docs/celebi-design.md). A dry hillside in the
; diggers' summer. A trench runs from the dry spring down to a shaft, with four stones across it. Pushing a stone aside moves its neighbours
; too (a small puzzle: free the ends and the middle follows); when all four are aside the water runs down the trench (the trench's blocks
; change) and a Slowpoke, very slowly, arrives. The child's pebble then answers from the shaft, late: the diggers' signal. The verb is a
; puzzle; the tone is wonder and a slow joke. A slip: no saving. State: ADVC_ECHO_WELL 1 slipped, 2 water and pebble, 3 the present's lip.
; (Objects of maps/WellHillPast.asm: the Keeper, the digger, the child, Celebi, the four stones, the Slowpoke.)

DEF WELLHILL_G1 EQU 5
DEF WELLHILL_G2 EQU 6
DEF WELLHILL_G3 EQU 7
DEF WELLHILL_G4 EQU 8
DEF WELLHILL_O1 EQU 9 ; the same stones, pushed aside (drawn grey with damp)
DEF WELLHILL_O2 EQU 10
DEF WELLHILL_O3 EQU 11
DEF WELLHILL_O4 EQU 12
DEF WELLHILL_SLOWPOKE EQU 13

MACRO ew_toggle
; the stone \1 changes places (aside, back)
	advflagcheck \1
	iftruefwd .c\@
	advflagset \1
	sjumpfwd .d\@
.c\@
	advflagclear \1
.d\@
ENDM

MACRO ew_show
; the stone's objects follow its flag: the brown stone while it lies across the trench, the grey one once it is pushed aside
	advflagcheck \1
	iftruefwd .a\@
	appear \2
	disappear \3
	sjumpfwd .d\@
.a\@
	disappear \2
	appear \3
.d\@
ENDM

EchoWellSync:
	ew_show ADVF_ECHO3_G1, WELLHILL_G1, WELLHILL_O1
	ew_show ADVF_ECHO3_G2, WELLHILL_G2, WELLHILL_O2
	ew_show ADVF_ECHO3_G3, WELLHILL_G3, WELLHILL_O3
	ew_show ADVF_ECHO3_G4, WELLHILL_G4, WELLHILL_O4
	end

EchoWellGate1Far:
	opentext
	writetext EchoWellStoneText
	yesorno
	iffalse_endtext
	closetext
	ew_toggle ADVF_ECHO3_G1
	ew_toggle ADVF_ECHO3_G2
	sjumpfwd EchoWellPushed

EchoWellGate2Far:
	opentext
	writetext EchoWellStoneText
	yesorno
	iffalse_endtext
	closetext
	ew_toggle ADVF_ECHO3_G1
	ew_toggle ADVF_ECHO3_G2
	ew_toggle ADVF_ECHO3_G3
	sjumpfwd EchoWellPushed

EchoWellGate3Far:
	opentext
	writetext EchoWellStoneText
	yesorno
	iffalse_endtext
	closetext
	ew_toggle ADVF_ECHO3_G2
	ew_toggle ADVF_ECHO3_G3
	ew_toggle ADVF_ECHO3_G4
	sjumpfwd EchoWellPushed

EchoWellGate4Far:
	opentext
	writetext EchoWellStoneText
	yesorno
	iffalse_endtext
	closetext
	ew_toggle ADVF_ECHO3_G3
	ew_toggle ADVF_ECHO3_G4

EchoWellPushed:
	playsound SFX_STRENGTH
	earthquake 8
	scall EchoWellSync
	advflagcheck ADVF_ECHO3_WATER
	iftrue_jumptext EchoWellShiftedText
	advflagcheck ADVF_ECHO3_G1
	iffalsefwd .NotYet
	advflagcheck ADVF_ECHO3_G2
	iffalsefwd .NotYet
	advflagcheck ADVF_ECHO3_G3
	iffalsefwd .NotYet
	advflagcheck ADVF_ECHO3_G4
	iffalsefwd .NotYet
	; all four are aside: the water comes down the trench
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_BLUE
	playsound SFX_SURF
	pause 20
	scall EchoWellFloodTilesScript
	reanchormap
	refreshmap
	scene_pulse TINT_BLUE
	scene_flash 1
	scene_end
	advflagset ADVF_ECHO3_WATER
	showtext EchoWellWaterText
	scene_begin
	scene_place WELLHILL_SLOWPOKE, 0, 2
	appear WELLHILL_SLOWPOKE
	scene_move WELLHILL_SLOWPOKE, EchoWellSlowpokeMovement, -2, 0
	cry SLOWPOKE
	scene_end
	showtext EchoWellSlowpokeText
	end
.NotYet:
	jumptext EchoWellShiftedText

EchoWellFloodTilesScript:
; the trench's dry bed (blocks 3 and 4 of rows 1 to 7) becomes water
	changeblock 6, 2, $58
	changeblock 8, 2, $59
	changeblock 6, 4, $58
	changeblock 8, 4, $59
	changeblock 6, 6, $58
	changeblock 8, 6, $59
	changeblock 6, 8, $58
	changeblock 8, 8, $59
	changeblock 6, 10, $58
	changeblock 8, 10, $59
	changeblock 6, 12, $58
	changeblock 8, 12, $59
	changeblock 6, 14, $58
	changeblock 8, 14, $59
	end

EchoWellSlowpokeMovement:
	slow_step_left
	slow_step_left
	step_end

EchoWellKeeperFar:
	faceplayer
	advflagcheck ADVF_ECHO3_WATER
	iftrue_jumptextfaceplayer EchoWellKeeperDoneText
	advflagset ADVF_ECHO3_KEEPER
	jumptextfaceplayer EchoWellKeeperText

EchoWellDiggerFar:
	faceplayer
	advflagcheck ADVF_ECHO3_WATER
	iftrue_jumptextfaceplayer EchoWellDiggerDoneText
	advflagset ADVF_ECHO3_DIGGER
	jumptextfaceplayer EchoWellDiggerText

EchoWellChildFar:
	faceplayer
	advflagcheck ADVF_ECHO3_WATER
	iftrue_jumptextfaceplayer EchoWellChildDoneText
	advflagset ADVF_ECHO3_CHILD
	jumptextfaceplayer EchoWellChildText

EchoWellSlowpokeFar:
	cry SLOWPOKE
	jumptext EchoWellSlowpokeAfterText

EchoWellShaftFar:
	advflagcheck ADVF_ECHO3_WATER
	iffalse_jumptext EchoWellShaftDryText
	advflagcheck ADVF_ECHO3_SHAFT
	iftrue_jumptext EchoWellShaftSeenText
	showtext EchoWellShaftText
	scene_begin
	playsound SFX_SURF
	pause 25
	scene_pulse TINT_BLUE
	scene_end
	showtext EchoWellShaftEchoText
	advflagset ADVF_ECHO3_SHAFT
	advflagset ADVF_NOTE_ECHO3_DIG
	advraise ADVC_ECHO_WELL, 2
	reward_point REWARD_ECHO3_WATER
	end

EchoWellStoneText:
	text "A heavy stone lies"
	line "across the trench."
	cont "Push it aside?"
	done

EchoWellShiftedText:
	text "The ground"
	line "grumbles. The"
	cont "stones next to it"
	cont "shift too."
	done

EchoWellWaterText:
	text "A sound like a"
	line "long breath, and"
	cont "then water! It"
	cont "comes down the"
	cont "trench in a"
	cont "bright, bubbling"
	cont "line and fills it"
	cont "to the brim."
	para "The Keeper's face"
	line "crumples into a"
	cont "grin."
	done

EchoWellSlowpokeText:
	text "…A Slowpoke has"
	line "wandered up to the"
	cont "water. It stares"
	cont "at it for a very"
	cont "long time."
	para "Then, slowly, it"
	line "looks pleased. You"
	cont "can tell."
	cont "Probably."
	done

EchoWellSlowpokeAfterText:
	text "The Slowpoke is"
	line "still looking"
	cont "pleased. It's been"
	cont "a while. It doesn't"
	cont "mind."
	done

EchoWellKeeperText:
	text "Keeper: The spring"
	line "failed three dry"
	cont "summers running."
	cont "We wouldn't leave"
	cont "the glen, so we"
	cont "dug a trench for"
	cont "the water to run"
	cont "in, if it ever"
	cont "comes back."
	para "The digger built"
	line "the stones. Ask"
	cont "him how they work."
	cont "Don't ask him"
	cont "twice."
	done

EchoWellKeeperDoneText:
	text "Keeper: Water! In"
	line "the glen again! I'm"
	cont "not crying. It's"
	cont "the dust."
	done

EchoWellDiggerText:
	text "Digger: I built"
	line "those four stones"
	cont "myself, and every"
	cont "one of them has"
	cont "opinions."
	para "Shift one and its"
	line "neighbors go with"
	cont "it. So free the"
	cont "ends, and the"
	cont "middle comes"
	cont "along. That's not"
	cont "luck. That's"
	cont "engineering."
	done

EchoWellDiggerDoneText:
	text "Digger: Told you."
	line "Engineering. Don't"
	cont "tell the stones I"
	cont "said they had"
	cont "opinions."
	done

EchoWellChildText:
	text "Kid: Will the"
	line "water really come"
	cont "back? I saved a"
	cont "pebble for the"
	cont "shaft. If it's deep"
	cont "enough, it'll come"
	cont "back late."
	para "Ask me after the"
	line "stones are gone."
	done

EchoWellChildDoneText:
	text "Kid: The pebble!"
	line "Drop it down the"
	cont "shaft, at the"
	cont "bottom of the"
	cont "trench! Listen for"
	cont "it to come back!"
	done

EchoWellShaftDryText:
	text "The shaft is dry"
	line "and dark. No water"
	cont "yet to answer"
	cont "anything."
	done

EchoWellShaftText:
	text "You drop the"
	line "child's pebble down"
	cont "the shaft. It"
	cont "falls, and falls…"
	done

EchoWellShaftEchoText:
	text "…and comes back"
	line "late, from far"
	cont "below, in a ring"
	cont "of water."
	para "That's what the"
	line "diggers built it"
	cont "for: so they'd know"
	cont "the water was"
	cont "still there."
	done

EchoWellShaftSeenText:
	text "The shaft answers,"
	line "late and bright."
	done

