; The Storm Hollow (The Awakening of Johto, the Three Beasts): Raikou's own place, under the Burned Tower. The glass map in the stone
; opens onto a windy hill in a thunderstorm (data/events/beast_ends.asm). The verb is following the lightning: each bolt strikes where
; the player must go next, and the player walks to it; there is nothing to fail. After the fourth Raikou runs across the hill and the
; storm goes with it. (Objects of maps/StormHollow.asm, in order: four burning marks, Raikou.)

DEF STORM_MARK1 EQU 1
DEF STORM_MARK2 EQU 2
DEF STORM_MARK3 EQU 3
DEF STORM_MARK4 EQU 4
DEF STORM_RAIKOU EQU 5

StormHollowStorm::
; Called from SetCurrentWeather (engine/overworld/weather.asm) on every map of this group: carry and a = story weather, or no carry.
; Raikou's Storm Hollow: a thunderstorm until Raikou has been found. The Whirl Islands' Tide Run (data/events/tide_run.asm): a thunderstorm if
; the player disturbed the sealed hall, rain if they left it or listened, and clear once Lugia has risen.
	ld a, [wMapNumber]
	cp MAP_STORM_HOLLOW
	jr z, .hollow
	cp MAP_WHIRL_ISLAND_TIDE_RUN
	jr z, .run
	jr .cleared
.hollow
	ld de, ADVF_STORM_DONE
	ld b, CHECK_FLAG
	farcall AdventureFlagAction
	jr nz, .cleared
	ld a, OW_WEATHER_THUNDERSTORM
	scf
	ret
.run
	ld de, ADVF_RUN_DONE
	ld b, CHECK_FLAG
	farcall AdventureFlagAction
	jr nz, .cleared
	ld de, ADVF_HALL_DISTURBED
	ld b, CHECK_FLAG
	farcall AdventureFlagAction
	ld a, OW_WEATHER_THUNDERSTORM
	jr nz, .storm
	ld a, OW_WEATHER_RAIN
.storm
	scf
	ret
.cleared
	and a
	ret

StormSeeFar:
; the first step onto the hill: the first bolt strikes, to the west
	advflagcheck ADVF_STORM_SEEN
	iftrue_jumptext StormHollowAgainText
	advflagset ADVF_STORM_SEEN
	advflagset ADVF_NOTE_STORM_HOLLOW
	scene_begin
	scene_flash 2
	earthquake 12
	scene_end
	showtext StormSeeText
	scene_begin
	scene_tint TINT_DARK
	pause 10
	scene_flash 2
	appear STORM_MARK1
	earthquake 16
	scene_pulse TINT_PURPLE
	scene_end
	advflagset ADVF_STORM_1
	jumptext StormBolt1Text

MACRO storm_pad
; \1 = the pad (the square below mark \1); stepping on it strikes the next bolt. \2 = this mark's flag, \3 = the next mark's flag,
; \4 = the next mark, \5 = the text
StormPad\1Far:
	advflagcheck \2
	iffalsefwd .Done
	advflagcheck \3
	iftruefwd .Done
	scene_begin
	scene_tint TINT_DARK
	pause 10
	scene_flash 2
	appear \4
	earthquake 16
	scene_pulse TINT_PURPLE
	scene_end
	advflagset \3
	showtext \5
.Done:
	end
ENDM

	storm_pad 1, ADVF_STORM_1, ADVF_STORM_2, STORM_MARK2, StormBolt2Text
	storm_pad 2, ADVF_STORM_2, ADVF_STORM_3, STORM_MARK3, StormBolt3Text
	storm_pad 3, ADVF_STORM_3, ADVF_STORM_4, STORM_MARK4, StormBolt4Text

StormPad4Far:
; the fourth mark burns and the player stands beside it: Raikou crosses the hill
	advflagcheck ADVF_STORM_4
	iffalsefwd .Done
	advflagcheck ADVF_STORM_DONE
	iftruefwd .Done
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_DARK
	pause 15
	scene_flash 3
	appear STORM_RAIKOU
	pokepic RAIKOU
	cry RAIKOU
	earthquake 20
	scene_pulse TINT_PURPLE
	waitsfx
	closepokepic
	scene_move STORM_RAIKOU, StormRaikouRunMovement, -6, 0
	scene_flash 2
	disappear STORM_RAIKOU
	scene_weather OW_WEATHER_NONE
	scene_pulse TINT_WHITE
	scene_end
	showtext StormRaikouText
	advflagset ADVF_STORM_DONE
	advflagset ADVF_NOTE_STORM_RAIKOU
	callasm StormClearSky
	reward_point REWARD_STORM_RAIKOU
.Done:
	end

StormMarkFar:
	advflagcheck ADVF_STORM_DONE
	iftrue_jumptext StormMarkAfterText
	jumptext StormMarkText

StormClearSky:
; the storm is over: let the weather be decided again (SetCurrentWeather) without waiting for the next map change
	farjp SetCurrentWeather

StormRaikouRunMovement:
	big_step_left
	big_step_left
	big_step_left
	big_step_left
	big_step_left
	big_step_left
	step_end

StormSeeText:
	text "Wind, rain and"
	line "thunder! A bare"
	cont "hill lies in the"
	cont "middle of a storm,"
	cont "and the lightning"
	cont "keeps coming."
	para "Somewhere out"
	line "there, something"
	cont "fast is running."
	done

StormHollowAgainText:
	text "The storm rolls on"
	line "over the hill."
	done

StormBolt1Text:
	text "CRACK! A bolt hits"
	line "the hill to the"
	cont "west and the grass"
	cont "catches fire."
	cont "Something is"
	cont "showing you the"
	cont "way!"
	done

StormBolt2Text:
	text "CRACK! Another"
	line "bolt, far to the"
	cont "east, and another"
	cont "flame on the hill."
	cont "It wants you to"
	cont "keep coming!"
	done

StormBolt3Text:
	text "CRACK! This one"
	line "hits a long way to"
	cont "the west, up the"
	cont "slope. The air"
	cont "smells like a hot"
	cont "coin, and your"
	cont "hair is standing"
	cont "on end."
	done

StormBolt4Text:
	text "CRACK! The last"
	line "bolt hits to the"
	cont "east, near the"
	cont "top, and the"
	cont "thunder shakes"
	cont "your teeth."
	cont "Something is"
	cont "waiting there."
	done

StormMarkText:
	text "A burning scar in"
	line "the grass. The"
	cont "lightning has more"
	cont "to say."
	done

StormMarkAfterText:
	text "The fire has"
	line "burned down to"
	cont "glowing glass. It's"
	cont "still warm."
	done

StormRaikouText:
	text "A yellow streak"
	line "crosses the hill,"
	cont "thunder rolling in"
	cont "its wake. For a"
	cont "breath, Raikou"
	cont "looks right at"
	cont "you."
	para "Then it is gone,"
	line "and the clouds are"
	cont "going with it. The"
	cont "rain stops. The"
	cont "grass steams in"
	cont "the quiet."
	done

