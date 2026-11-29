; The Tin Tower dawn vigil (The Awakening of Johto, section 8): an optional dawn on the roof, after the feather has been held up in
; the rain. The scene is assembled from segments, one for each thing the player found or someone they helped; a player who found
; nothing gets a short, quiet dawn that ends the same way. Ho-Oh arrives, acts and leaves and does not explain itself. No battle is
; started or blocked, and nothing here is required by anything else.

DEF VIGIL_HOOH EQU 1 ; the roof's Ho-Oh object (TINTOWERROOF_HO_OH in maps/TinTowerRoof.asm: its first object)

TinTowerDawnVigilFar:
	advflagcheck ADVF_VIGIL_DONE
	iffalsefwd .Check
	end
.Check:
	readvar VAR_TIMEOFDAY
	ifnotequal MORN, .No
	advatleast ADVC_FEATHER, 1
	iffalsefwd .No
	advflagcheck ADVF_FEATHER_RAIN
	iffalsefwd .No
	; the old Ho-Oh waits (or not) as the map decided; the vigil borrows its figure and gives it back
	opentext
	writetext VigilBeginText
	waitbutton
	closetext
	scene_begin
	musicfadeout MUSIC_NONE, 16
	scene_tint TINT_GOLD
	pause 25
	; --- the segments ---
	showtext VigilFeatherText
	scene_pulse TINT_GOLD
	advatleast ADVC_SPROUT_BELLS, 3
	iffalsefwd .NoBells
	showtext VigilBellsText
	scene_pulse TINT_WHITE
.NoBells:
	advatleast ADVC_ECHO_FIRE, 2
	iffalsefwd .NoFire
	showtext VigilFireText
	scene_pulse TINT_RED
.NoFire:
	advatleast ADVC_ECHOES, 2
	iffalsefwd .NoForest
	showtext VigilForestText
	scene_pulse TINT_GREEN
.NoForest:
	advatleast ADVC_ALPH_RECORDS, 1
	iffalsefwd .NoAlph
	showtext VigilAlphText
	scene_pulse TINT_PURPLE
.NoAlph:
	advatleast ADVC_BEASTS, 1
	iffalsefwd .NoBeasts
	showtext VigilBeastsText
	scene_pulse TINT_BLUE
.NoBeasts:
	advflagcheck ADVF_NOTE_LYRA_SAW
	iffalsefwd .NoLyra
	showtext VigilLyraText
	scene_pulse TINT_WHITE
.NoLyra:
	advatleast ADVC_ELM_RESEARCH, 1
	iffalsefwd .NoElm
	showtext VigilElmText
.NoElm:
	farscall VigilChordsFar ; (R4-1, data/events/awakening.asm: the sea, the dragons and the quiet places)
	; --- Ho-Oh ---
	scene_tint TINT_DARK
	scene_pan UP, 5
	pause 20
	cry HO_OH
	scene_flash 2
	appear VIGIL_HOOH
	scene_pulse TINT_GOLD
	earthquake 20
	showtext VigilHoOhText
	scene_flash 3
	disappear VIGIL_HOOH
	scene_pan_back UP, 5
	scene_end
	advflagset ADVF_VIGIL_DONE
	advflagset ADVF_NOTE_VIGIL
	advraise ADVC_DAWN, 1
	reward_point REWARD_VIGIL
	; give the figure back to the map as it decided (Ho-Oh waits on the roof with the Rainbow Wing, until fought)
	checkevent EVENT_FOUGHT_HO_OH
	iftruefwd .Done
	checkkeyitem RAINBOW_WING
	iffalsefwd .Done
	appear VIGIL_HOOH
.Done:
	end
.No:
	end

VigilBeginText:
	text "Dawn, after rain."
	line "The feather in"
	cont "your pocket is"
	cont "warm."

	para "You wait at the"
	line "top of the tower."
	done

VigilFeatherText:
	text "The feather shim-"
	line "mers in the light."
	done

VigilBellsText:
	text "Far below, the"
	line "Sprout Tower bells"
	cont "ring together."
	done

VigilFireText:
	text "You remember the"
	line "fire night, and"
	cont "three tellings."
	done

VigilForestText:
	text "A leaf drifts up"
	line "from Ilex, green"
	cont "in the gold."
	done

VigilAlphText:
	text "Letters from the"
	line "records float in"
	cont "the light, then"
	cont "fade."
	done

VigilBeastsText:
	text "Three shapes cross"
	line "the far roads,"
	cont "small as sparks."
	done

VigilLyraText:
	text "You think of Lyra,"
	line "who saw it too."
	done

VigilElmText:
	text "Elm's note comes"
	line "to mind: keep"
	cont "looking."
	done

VigilHoOhText:
	text "A vast shape"
	line "crosses the rising"
	cont "sun. Light falls"
	cont "on everything you"
	cont "carried here."

	para "Then it is gone."
	line "It never said why."
	done
