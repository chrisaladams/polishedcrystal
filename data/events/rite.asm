; The Dragon Legacy, the Rite of Scales (The Awakening of Johto, section 6.G): the Trial of Breath at the Dragon's Den lake.
; The water gives a slow pattern of four beats (a crest, then 50, 50 and 90 frames later) and the player answers it with the A
; button, starting wherever they like: the first press is the first beat, the next three must fall where the pattern's do
; (within 14 frames). No battle, no timer on the whole; try as often as wanted. Needs the Rising Badge (Clair's gym).

DEF BREATH_TOLERANCE EQU 14

BreathPattern:
	db 50, 100, 190 ; frames after the first beat

BreathPlay::
; the water's pattern, as four soft crests
	ld de, SFX_TALLY
	call PlaySFX
	ld c, 50
	call DelayFrames
	ld de, SFX_TALLY
	call PlaySFX
	ld c, 50
	call DelayFrames
	ld de, SFX_TALLY
	call PlaySFX
	ld c, 90
	call DelayFrames
	ld de, SFX_TALLY
	jmp PlaySFX

BreathListen::
; hScriptVar = 1 if the player answered with the pattern, 0 if not (or no answer in about ten seconds)
; (the joypad is read here every frame: nothing else polls it while the pattern plays)
	xor a
	ldh [hScriptVar], a
	call DelayFrame
	call GetJoypad
	ld hl, 600
.wait_first
	call DelayFrame
	push hl
	call GetJoypad
	pop hl
	ldh a, [hJoyPressed]
	and PAD_A
	jr nz, .first
	dec hl
	ld a, h
	or l
	jr nz, .wait_first
	ret
.first
	ld de, SFX_TALLY
	call PlaySFX
	ld b, 0 ; frames since the first beat
	ld c, 0 ; beats matched after it
.loop
	call DelayFrame
	push bc
	call GetJoypad
	pop bc
	inc b
	ld a, b
	cp 250
	ret nc
	ld hl, BreathPattern
	ld e, c
	ld d, 0
	add hl, de
	ld a, [hl] ; where the next beat belongs
	ld e, a
	ldh a, [hJoyPressed]
	and PAD_A
	jr nz, .pressed
	; too late to be that beat?
	ld a, e
	add BREATH_TOLERANCE
	cp b
	jr nc, .loop
	ret ; passed its window without a press: not it
.pressed
	; |b - e| <= tolerance
	ld a, b
	sub e
	jr nc, .diff
	cpl
	inc a
.diff
	cp BREATH_TOLERANCE + 1
	ret nc
	ld de, SFX_TALLY
	push bc
	call PlaySFX
	pop bc
	inc c
	ld a, c
	cp 3
	jr nz, .loop
	ld a, TRUE
	ldh [hScriptVar], a
	ret

DragonLakeFar:
	checkflag ENGINE_RISINGBADGE
	iffalse_jumptext DragonLakePlainText
	advflagcheck ADVF_BREATH_DONE
	iffalsefwd .Trial
; the trial done and the feather in the pocket: the water remembers its first rite (Echoes 4, data/events/echoes_scale.asm)
	advatleast ADVC_ECHO_SCALE, 3
	iftrue_jumptext DragonLakeDoneText
	advatleast ADVC_FEATHER, 1
	iffalse_jumptext DragonLakeDoneText
	opentext
	writetext EchoScaleOfferText
	yesorno
	iffalse_endtext
	closetext
	advflagset ADVF_ECHO4_ENTERED
	advatleast ADVC_ECHO_SCALE, 1
	iftruefwd .Go
	advraise ADVC_ECHO_SCALE, 1
.Go:
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_GREEN
	showemote EMOTE_SPARKLE_GREEN, PLAYER, 20
	cry CELEBI
	scene_tint TINT_WHITE
	playsound SFX_WARP_TO
	special Special_FadeBlackQuickly
	special Special_ReloadSpritesNoPalettes
	scene_end
	warp DRAGONS_DEN_PAST, 7, 17
	end
.Trial:
	opentext
	writetext DragonLakeOfferText
	yesorno
	iffalse_endtext
	closetext
.Try:
	pause 20
	callasm BreathPlay
	callasm BreathListen
	iftruefwd .Pass
	opentext
	writetext DragonLakeFailText
	yesorno
	iftruefwd .TryAgain
	closetext
	end
.TryAgain:
	closetext
	sjump .Try
.Pass:
	scene_begin
	musicfadeout MUSIC_NONE, 8
	scene_tint TINT_BLUE
	showemote EMOTE_SPARKLE_GREEN, PLAYER, 15
	scene_pulse TINT_GOLD
	scene_pulse TINT_WHITE
	scene_end
	showtext DragonLakePassText
	advflagset ADVF_BREATH_DONE
	advflagset ADVF_NOTE_BREATH
	advraise ADVC_RITE, 1
	end

DragonLakePlainText:
	text "The lake is black"
	line "and still. The"
	cont "stone at its edge"
	cont "is worn smooth."
	done

DragonLakeDoneText:
	text "The water rises"
	line "and falls, slow,"
	cont "in its old way."
	done

DragonLakeOfferText:
	text "A worn flat stone."
	line "The water rises"
	cont "and falls, slow."

	para "Hear its pattern,"
	line "then press A to"
	cont "repeat it, in your"
	cont "own time. Try?"
	done

DragonLakeFailText:
	text "The water is not"
	line "answered. It waits"
	cont "Try again?"
	done

DragonLakePassText:
	text "The water rises"
	line "and answers back:"
	cont "once, twice,"
	cont "and again."

	para "The Trial of"
	line "Breath is done. It"
	cont "was never about"
	cont "force."
	done
