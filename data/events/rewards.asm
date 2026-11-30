; Adventure conclusions and repeat interactions can invoke the same reward.
; Each implemented reward checks its own eligibility and successful claim.

RewardPointFar:
; hScriptVar = the reward point (REWARD_*)
	ifequalfwd REWARD_WRECK, WreckChinchouEgg
	ifequalfwd REWARD_ECHO2_SHAPES, FireNightKeepsake
	ifequalfwd REWARD_ECHO3_WATER, WellSlowpokeReward
	ifequal REWARD_BOTTLES, CoveHorseaReward
	ifequal REWARD_ARCHIVE, ArchiveFossilReward
	ifequal REWARD_THEATRE, TheatreEncoreLesson
	ifequal REWARD_MORTAR, MortarMachPunchLesson
	ifequal REWARD_SIGNAL, StationGrimerReward
	ifequal REWARD_WHIRL_LUGIA, TideGaugeReward
	ifequal REWARD_PARK, ParkMeadowHint
	ifequal REWARD_LEGACY_DONE, DragonBreathLesson
	end

WreckChinchouEgg:
	advflagcheck ADVF_WRECK_DONE
	iffalse DoNothingScript
	advflagcheck ADVF_WRECK_EGG_CLAIMED
	iftrue DoNothingScript
	opentext
	writethistext
		text "Jasmine: The"
		line "Lanturn left this"
		cont "Egg in the tank."
		para "It moved when you"
		line "opened the hatch."
		para "Would you take it"
		line "with you? I think"
		cont "it remembers you."
		done
	yesorno
	iffalse_endtext
	readvar VAR_PARTYCOUNT
	ifequalfwd PARTY_LENGTH, .Full
	givepoke CHINCHOU, PLAIN_FORM | IS_EGG_MASK, EGG_LEVEL, NO_ITEM, POKE_BALL, AGILITY
	claim_adventure_reward ADVF_WRECK_EGG_CLAIMED
	endtext

.Full:
	jumpthisopenedtext

	text "Oh… Your party's"
	line "full. I'll keep the"
	cont "Egg warm here."
	done

FireNightKeepsake:
	advflagcheck ADVF_ECHO2_PRESENT
	iffalse DoNothingScript
	advflagcheck ADVF_FIRE_KEEPSAKE_CLAIMED
	iftrue DoNothingScript
	opentext
	writethistext
		text "Behind the beam is"
		line "the trainer's old"
		cont "escape pouch."
		para "The Smoke Ball in"
		line "it still works."
		done
	promptbutton
	verbosegiveitem SMOKE_BALL, claim_adventure_reward ADVF_FIRE_KEEPSAKE_CLAIMED
	endtext

WellSlowpokeReward:
	advflagcheck ADVF_ECHO3_PRESENT
	iffalse DoNothingScript
	advflagcheck ADVF_WELL_SLOWPOKE_CLAIMED
	iftrue DoNothingScript
	opentext
	writethistext
		text "A Slowpoke rests"
		line "by the smooth"
		cont "stone."
		para "It keeps watch"
		line "over the others."
		para "It looks up at"
		line "you. Take it with"
		cont "you?"
		done
	yesorno
	iffalse_endtext
	readvar VAR_PARTYCOUNT
	ifequalfwd PARTY_LENGTH, .Full
	givepoke SLOWPOKE, PLAIN_FORM, 10, NO_ITEM, POKE_BALL, SAFEGUARD
	claim_adventure_reward ADVF_WELL_SLOWPOKE_CLAIMED
	endtext

.Full:
	jumpthisopenedtext

	text "Slowpoke settles"
	line "by the stone."
	para "It can wait while"
	line "you make room."
	done

CoveHorseaReward:
	advflagcheck ADVF_BOTTLES_DONE
	iffalse DoNothingScript
	advflagcheck ADVF_COVE_HORSEA_CLAIMED
	iftrue DoNothingScript
	opentext
	writethistext
		text "Lyra: Look! The"
		line "bottle drifted by"
		cont "a little Horsea!"
		para "It followed it all"
		line "the way back."
		para "It likes you."
		line "Take it with you?"
		done
	yesorno
	iffalse_endtext
	readvar VAR_PARTYCOUNT
	ifequalfwd PARTY_LENGTH, .Full
	givepoke HORSEA, PLAIN_FORM, 5, NO_ITEM, POKE_BALL, DISABLE
	claim_adventure_reward ADVF_COVE_HORSEA_CLAIMED
	endtext

.Full:
	jumpthisopenedtext

	text "Lyra: Horsea can"
	line "hide in the cove"
	cont "till you're back."
	done

KurtKilnServiceFar:
; The traditional orders at the counter continue to use the original menus.
	advatleast ADVC_ECHOES, 3
	iffalse DoNothingScript
	checkkeyitem APRICORN_BOX
	iffalse DoNothingScript
	opentext
	writethistext
		text "Kurt: The old kiln"
		line "burns evenly now."
		para "Two Blu Apricorns"
		line "make a Dive Ball"
		cont "at this heat."
		para "Shall I make one?"
		done
	yesorno
	iffalse_endtext
	readmem wApricorns + BLU_APRICORN - 1
	ifless 2, .Short
	verbosegiveitem DIVE_BALL, iffalse_endtext
	callasm .Spend
	endtext

.Short:
	jumpthisopenedtext

	text "I'll need two Blu"
	line "Apricorns. You can"
	cont "bring them by."
	done

.Spend:
	ld hl, wApricorns + BLU_APRICORN - 1
	dec [hl]
	dec [hl]
	ret

ArchiveFossilReward:
	advflagcheck ADVF_ARCHIVE_DONE
	iffalse DoNothingScript
	advflagcheck ADVF_ARCHIVE_FOSSIL_CLAIMED
	iftruefwd .Taken
	opentext
	writethistext
		text "Hale's label:"
		line "A spiral shell"
		cont "from the masonry"
		cont "behind the letter."
		para "A cast is on show."
		line "The real fossil is"
		cont "yours to take."
		done
	promptbutton
	verbosegiveitem HELIX_FOSSIL, claim_adventure_reward ADVF_ARCHIVE_FOSSIL_CLAIMED
	endtext

.Taken:
	jumpthistext

	text "A cast of the"
	line "Archive's spiral"
	cont "shell lies here."
	done

TheatreEncoreLesson:
	advflagcheck ADVF_THEATRE_DONE
	iffalse DoNothingScript
	advflagcheck ADVF_THEATRE_LESSON_CLAIMED
	iftrue DoNothingScript
	opentext
	writethistext
		text "In our dance, one"
		line "step calls for"
		cont "another just like"
		cont "it."
		para "Shall I teach one"
		line "of yours Encore?"
		done
	yesorno
	iffalse_endtext
	try_adventure_lesson ENCORE
	advflagset ADVF_THEATRE_LESSON_CLAIMED
	endtext

MortarMachPunchLesson:
	advflagcheck ADVF_MORTAR_DONE
	iffalse DoNothingScript
	opentext
	advflagcheck ADVF_MORTAR_LESSON_CLAIMED
	iftruefwd .Paid
	writethistext
		text "Kiyo: You earned"
		line "a lesson today!"
		para "Want to learn how"
		line "to Mach Punch?"
		done
	yesorno
	iffalse_endtext
	try_adventure_lesson MACH_PUNCH
	advflagset ADVF_MORTAR_LESSON_CLAIMED
	endtext
.Paid:
	writethistext
		text "Kiyo: More Mach"
		line "Punch training?"
		para "One Silver Leaf."
		line "I use it to mark"
		cont "the striking pad."
		done
	yesorno
	iffalse_endtext
	checkitem SILVER_LEAF
	iffalsefwd .NoLeaf
	try_adventure_lesson MACH_PUNCH
	takeitem SILVER_LEAF
	endtext
.NoLeaf:
	jumpthisopenedtext

	text "No Silver Leaf?"
	para "Come back when"
	line "you have one."
	done

StationGrimerReward:
	advflagcheck ADVF_SIGNAL_OFF
	iffalse DoNothingScript
	advflagcheck ADVF_LANCE_STATION
	iffalse DoNothingScript
	advflagcheck ADVF_STATION_GRIMER_CLAIMED
	iftrue DoNothingScript
	opentext
	writethistext
		text "Lance: One more"
		line "#mon was hiding"
		cont "in the filters."
		para "A Grimer. Its"
		line "colors remind me"
		cont "of Alola."
		para "It cleared the"
		line "smoke from the"
		cont "room. Will you"
		cont "look after it?"
		done
	yesorno
	iffalse_endtext
	readvar VAR_PARTYCOUNT
	ifequalfwd PARTY_LENGTH, .Full
	givepoke GRIMER, ALOLAN_FORM, 15, NO_ITEM, POKE_BALL, HAZE
	claim_adventure_reward ADVF_STATION_GRIMER_CLAIMED
	endtext
.Full:
	jumpthisopenedtext

	text "Lance: I'll stay"
	line "with it till you"
	cont "have room."
	done

TideGaugeReward:
	advflagcheck ADVF_RUN_DONE
	iffalsefwd .Gauge
	advflagcheck ADVF_TIDE_CACHE_CLAIMED
	iftruefwd .Gauge
	opentext
	writethistext
		text "The tide dropped."
		para "The old gauge has"
		line "a stone wedged in"
		cont "its lower notch."
		para "The stone is still"
		line "wet to the touch."
		done
	promptbutton
	verbosegiveitem DAMP_ROCK, claim_adventure_reward ADVF_TIDE_CACHE_CLAIMED
	endtext
.Gauge:
	jumpthistext

	text "An old tide gauge."
	line "Salt marks ring"
	cont "its lower notches."
	done

ParkMeadowHint:
	advflagcheck ADVF_PARK_HERACROSS_CAUGHT
	iftrue DoNothingScript
	jumpthistext

	text "One more change:"
	line "I marked the roots"
	cont "by the Pidgey's"
	cont "meadow up north."
	para "I saw a little"
	line "horn sticking out."
	done

DragonBreathLesson:
	advflagcheck ADVF_LEGACY_DONE
	iffalse DoNothingScript
	advflagcheck ADVF_BREATH_DONE
	iffalse DoNothingScript
	advflagcheck ADVF_DRAGON_LESSON_CLAIMED
	iftrue DoNothingScript
	advflagcheck ADVF_ECHO4_PRESENT
	iffalsefwd .Scale
	opentext
	writethistext
		text "Elder: You heard"
		line "Rin answer the"
		cont "water. We call"
		cont "it DragonBreath."
		para "Would one of your"
		line "#mon like to"
		cont "learn that breath?"
		done
	yesorno
	iffalse_endtext
	try_adventure_lesson DRAGONBREATH
	advflagset ADVF_DRAGON_LESSON_CLAIMED
	endtext
.Scale:
	jumpthistext

	text "Elder: There is"
	line "a stone shaped"
	cont "like the first"
	cont "scale in the Den."
	para "Listen for the"
	line "rest of the rite."
	done
