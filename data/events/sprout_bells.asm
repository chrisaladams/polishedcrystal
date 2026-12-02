; Violet City, Sprout Tower: the bells (a local adventure of The Awakening of Johto).
; Three bronze bells hang in the Bellsprout statues, one to a floor. They have not rung together for years.
; The tower's sages tell the story; the order is read from the light: in the morning it walks down the
; tower, from the top floor to the first. Rung in that order (3F, 2F, 1F), the bells answer together.

SproutBellRing::
; hScriptVar = the bell rung (1 to 3); returns hScriptVar = SPROUT_BELL_*
	ld c, ADVC_SPROUT_BELLS
	call GetAdventureCounter ; a = how far the story is
	cp 3
	jr c, .not_done
	ld a, SPROUT_BELL_DONE
	jr .out
.not_done
	ldh a, [hScriptVar]
	ld c, a ; the bell
	ld a, BANK(wBellSequence)
	call StackCallInWRAMBankA
	ld a, [wBellSequence]
	ld b, a ; how many right so far
	ld a, 3
	sub b ; the bell that is next: 3, 2, 1
	cp c
	jr nz, .wrong
	inc b
	ld a, b
	ld [wBellSequence], a
	cp 3
	jr z, .complete
	cp 2
	ld a, SPROUT_BELL_RIGHT_1
	jr nz, .out
	ld a, SPROUT_BELL_RIGHT_2
	jr .out
.complete
	xor a
	ld [wBellSequence], a
	ld a, SPROUT_BELL_COMPLETE
	jr .out
.wrong
	xor a
	ld [wBellSequence], a
	ld a, SPROUT_BELL_WRONG
.out
	ldh [hScriptVar], a
	ret

SproutBell1ScriptFar:
	playsound SFX_SPROUT_BELL_1
	setval 1
	sjumpfwd SproutBellCommon
SproutBell2ScriptFar:
	playsound SFX_SPROUT_BELL_2
	setval 2
	sjumpfwd SproutBellCommon
SproutBell3ScriptFar:
	playsound SFX_SPROUT_BELL_3
	setval 3
SproutBellCommon:
	callasm SproutBellRing
	waitsfx
	ifequalfwd SPROUT_BELL_DONE, .Done
	ifequalfwd SPROUT_BELL_COMPLETE, .Complete
	ifequalfwd SPROUT_BELL_RIGHT_2, .Right2
	ifequalfwd SPROUT_BELL_RIGHT_1, .Right1
	jumptext SproutBellWrongText
.Right1:
	jumptext SproutBellRight1Text
.Right2:
	jumptext SproutBellRight2Text
.Done:
	jumptext SproutBellDoneText
.Complete:
	; all three answer together
	scene_begin
	musicfadeout MUSIC_NONE, 8
	playsound SFX_SPROUT_BELL_1
	pause 12
	playsound SFX_SPROUT_BELL_2
	pause 12
	playsound SFX_SPROUT_BELL_3
	scene_pulse TINT_GOLD
	scene_flash 1
	showtext SproutBellCompleteText
	advraise ADVC_SPROUT_BELLS, 3
	advflagset ADVF_NOTE_BELLS_RESTORED
	scene_end
	end

; ---- the sages' words

SproutSageUmeScriptFar:
	faceplayer
	opentext
	advatleast ADVC_SPROUT_BELLS, 3
	iftruefwd .Restored
	writetext SproutSageUmeText
	waitbutton
	closetext
	advflagset ADVF_NOTE_BELLS_SILENT
	advraise ADVC_SPROUT_BELLS, 1
	end
.Restored:
	advflagcheck ADVF_SPROUT_LESSON_CLAIMED
	iftrue_jumpopenedtext SproutSageUmeRestoredText
	writetext SproutSageUmeRestoredText
	promptbutton
	writethistext
		text "The bells wait"
		line "between each note."
		para "A #mon can"
		line "learn that pause."
		para "May I teach one"
		line "of yours Protect?"
		done
	yesorno
	iffalse_endtext
	try_adventure_lesson PROTECT
	advflagset ADVF_SPROUT_LESSON_CLAIMED
	endtext

SproutSageRenScriptFar:
	faceplayer
	opentext
	advatleast ADVC_SPROUT_BELLS, 3
	iftruefwd .Restored
	writetext SproutSageRenText
	waitbutton
	closetext
	advflagset ADVF_NOTE_BELLS_ORDER
	advraise ADVC_SPROUT_BELLS, 2
	end
.Restored:
	jumpopenedtext SproutSageRenRestoredText

SproutTower3FPaintingScriptFar:
; the feather in the morning light shows a second line on the painting (or the painting alone)
	advatleast ADVC_FEATHER, 1
	iffalse_jumptext SproutPaintingPlainText
	readvar VAR_TIMEOFDAY
	ifnotequal MORN, .Plain
	advflagcheck ADVF_NOTE_FEATHER_TOWER
	iftruefwd .Seen
	scene_begin
	scene_pulse TINT_GOLD
	showtext SproutPaintingRevealText
	advflagset ADVF_NOTE_FEATHER_TOWER
	advflagset ADVF_NOTE_BELLS_ORDER
	advraise ADVC_SPROUT_BELLS, 2
	scene_end
	end
.Seen:
	jumptext SproutPaintingSeenText
.Plain:
	jumptext SproutPaintingPlainText

SproutBellWrongText:
	text "The bell rings"
	line "dull and short,"
	cont "like a stone"
	cont "dropped in a pail."
	cont "Clunk."
	para "That wasn't right."
	done

SproutBellRight1Text:
	text "The bell rings out"
	line "clear, and the"
	cont "tower goes quiet,"
	cont "as if listening."
	done

SproutBellRight2Text:
	text "The second bell"
	line "joins the first!"
	cont "One more."
	done

SproutBellDoneText:
	text "The bell rings"
	line "clear and long."
	done

SproutBellCompleteText:
	text "The third bell"
	line "answers! All three"
	cont "ring at once, and"
	cont "the whole tower"
	cont "rings back."
	para "Dust falls from"
	line "the beams. Up"
	cont "above, the"
	cont "Bellsprout statues"
	cont "seem to sway"
	cont "along."
	done

SproutSageUmeText:
	text "Sage: Those"
	line "statues hold"
	cont "bronze bells, one"
	cont "to a floor."
	para "They haven't rung"
	line "together since the"
	cont "wind changed. They"
	cont "only ring true in"
	cont "the right order."
	para "Ren, upstairs,"
	line "knows it."
	done

SproutSageUmeRestoredText:
	text "Sage: Listen! The"
	line "tower sounds like"
	cont "itself again."
	done

SproutSageRenText:
	text "Sage: The order?"
	line "Watch the morning"
	cont "light. It walks"
	cont "down the tower,"
	cont "from the top floor"
	cont "to the bottom."
	para "The bells were"
	line "rung as it walked."
	done

SproutSageRenRestoredText:
	text "Sage: You rang"
	line "them as the light"
	cont "walks. Well done!"
	done

SproutPaintingRevealText:
	text "In the morning"
	line "light the feather"
	cont "warms in your"
	cont "pocket."
	para "A second line of"
	line "writing shows on"
	cont "the painting: a"
	cont "light stepping"
	cont "down three floors."
	done

SproutPaintingPlainText:
; the map's own painting text, read from its own bank: jumptext reads text from
; the script's bank, and this script's bank isn't SproutTower3F's, so naming
; SproutTower3FPaintingText here read garbage and crashed the game (found by the
; cinematic review: a new game examining the painting before the feather)
	text_far SproutTower3FPaintingText
	text_end

SproutPaintingSeenText:
	text "The painting's"
	line "second line: the"
	cont "light steps down"
	cont "the tower."
	done
