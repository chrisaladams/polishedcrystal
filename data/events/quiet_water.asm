; The Three Beasts: Suicune, the Quiet Water (The Awakening of Johto, section 6.D): waiting as a mechanic. Eusine's notebook page (which
; reaches the player after a Suicune sighting) says the water answers only when you stop. At dawn on the south shore of the Lake of Rage the
; player stands still for about ten seconds, touching nothing; then the water clears. No battle, no encounter: the player not acting is the scene.

DEF QUIET_FRAMES EQU 600

QuietWait::
; hScriptVar = 1 if the player stood still (no button) for QUIET_FRAMES frames after letting go of everything, else 0
	xor a
	ldh [hScriptVar], a
	; first, let go of everything (up to a second)
	ld b, 60
.release
	call DelayFrame
	push bc
	call GetJoypad
	pop bc
	ldh a, [hJoyDown]
	and a
	jr z, .released
	dec b
	jr nz, .release
	ret ; still holding something
.released
	ld hl, QUIET_FRAMES
.wait
	call DelayFrame
	push hl
	call GetJoypad
	pop hl
	ldh a, [hJoyDown]
	and a
	ret nz ; moved
	dec hl
	ld a, h
	or l
	jr nz, .wait
	ld a, TRUE
	ldh [hScriptVar], a
	ret

QuietWaterFar:
	advflagcheck ADVF_QUIET_DONE
	iffalsefwd .NotYet
; the water has cleared once: at dawn the flat stones under it lead out to the cove (data/events/suicune_cove.asm)
	readvar VAR_TIMEOFDAY
	ifnotequal MORN, .Again
	opentext
	writetext QuietWaterPathText
	yesorno
	iffalse_endtext
	closetext
	warp SUICUNE_COVE, 7, 13
	end
.Again:
	jumptext QuietWaterAgainText
.NotYet:
	advflagcheck ADVF_EUSINE_PAGE
	iffalse_jumptext QuietWaterPlainText
	readvar VAR_TIMEOFDAY
	ifnotequal MORN, .NotDawn
	opentext
	writetext QuietWaterOfferText
	yesorno
	iffalse_endtext
	closetext
.Try:
	callasm QuietWait
	iftruefwd .Clear
	opentext
	writetext QuietWaterMovedText
	yesorno
	iftruefwd .TryAgain
	closetext
	end
.TryAgain:
	closetext
	sjump .Try
.Clear:
	scene_begin
	musicfadeout MUSIC_NONE, 16
	scene_tint TINT_BLUE
	pause 30
	showemote EMOTE_SPARKLE_GREEN, PLAYER, 20
	scene_pulse TINT_WHITE
	pokepic SUICUNE
	cry SUICUNE
	waitsfx
	pause 30
	closepokepic
	scene_pulse TINT_BLUE
	scene_end
	showtext QuietWaterClearText
	checkflag ENGINE_PLAYER_CAUGHT_SUICUNE
	iftruefwd .Owned
	showtext QuietWaterMorningText
	sjumpfwd .Done
.Owned:
	showtext QuietWaterOwnedText
.Done:
	advflagset ADVF_QUIET_DONE
	reward_point REWARD_QUIET_WATER
	advflagset ADVF_NOTE_QUIET_WATER
	advflagset ADVF_NOTE_EUSINE_MORNING
	advraise ADVC_QUIET, 1
	end
.NotDawn:
	jumptext QuietWaterLaterText

QuietWaterPlainText:
	text "The lake's far"
	line "shore, cold and"
	cont "grey."
	done

QuietWaterAgainText:
	text "The water lies"
	line "clear to the"
	cont "bottom, and quiet."
	done

QuietWaterLaterText:
	text "The water is dark"
	line "and busy with the"
	cont "wind. It is not"
	cont "the hour to wait"
	cont "here."
	done

QuietWaterOfferText:
	text "Dawn. The lake is"
	line "perfectly still."
	para "Eusine's notebook"
	line "said Suicune only"
	cont "shows up when you"
	cont "stop moving. Stand"
	cont "still and touch"
	cont "nothing. Wait?"
	done

QuietWaterMovedText:
	text "You moved! The"
	line "water ripples and"
	cont "closes up again."
	para "Try again?"
	done

QuietWaterClearText:
	text "The water goes"
	line "clear to the"
	cont "bottom. Something"
	cont "pale and blue"
	cont "stands on the far"
	cont "shore, then is"
	cont "gone in a splash"
	cont "of light!"
	done

QuietWaterMorningText:
	text "You can't wait to"
	line "tell Eusine. He'd"
	cont "go wild over this!"
	done

QuietWaterOwnedText:
	text "The Suicune you"
	line "carry stirs. It"
	cont "knows this place,"
	cont "and keeps very"
	cont "quiet."
	para "You wonder what"
	line "Eusine would ask"
	cont "it."
	done

QuietWaterPathText:
	text "The water lies"
	line "clear to the"
	cont "bottom, and flat"
	cont "stones lead out"
	cont "into it like"
	cont "steps."
	para "Follow them?"
	done
