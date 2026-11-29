; Adventure conclusions and repeat interactions can invoke the same reward.
; Each implemented reward checks its own eligibility and successful claim.

RewardPointFar:
; hScriptVar = the reward point (REWARD_*)
	ifequalfwd REWARD_WRECK, WreckChinchouEgg
	ifequalfwd REWARD_ECHO2_SHAPES, FireNightKeepsake
	ifequalfwd REWARD_ECHO3_WATER, WellSlowpokeReward
	ifequal REWARD_BOTTLES, CoveHorseaReward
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
