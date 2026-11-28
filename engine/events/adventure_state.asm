; Adventure state: counters and flags beyond the event flags.
; See constants/adventure_constants.asm and docs/adventure-state.md.
; The state lives in WRAM bank 5 (wAdventureState) and is saved in a record
; of its own that engine/menus/save.asm keeps in step with the save.
;
; Counter routines: c = counter, b = value; the result of a get is in a. They
; ignore a counter outside 0 to NUM_ADV_COUNTERS - 1, so a bad index in a
; script cannot write past the array. Clobbers a, b, hl.
; Flag routines: b = SET_FLAG, RESET_FLAG or CHECK_FLAG, de = flag number,
; as EventFlagAction; a flag outside the array reads as clear and is not set.

InitAdventureState::
; New game, or a save that has no record: every counter and flag clear.
	ld a, BANK(wAdventureState)
	call StackCallInWRAMBankA
	ld hl, wAdventureState
	ld bc, ADV_PAYLOAD_LENGTH
	xor a
	rst ByteFill
	ld [wAdventureLoaded], a
	ret

GetAdventureCounter::
	ld a, BANK(wAdventureCounters)
	call StackCallInWRAMBankA
	ld a, c
	cp NUM_ADV_COUNTERS
	jr nc, .none
	ld hl, wAdventureCounters
	ld b, 0
	add hl, bc
	ld a, [hl]
	ret
.none
	xor a
	ret

SetAdventureCounter::
	ld a, BANK(wAdventureCounters)
	call StackCallInWRAMBankA
	ld a, c
	cp NUM_ADV_COUNTERS
	ret nc
	ld hl, wAdventureCounters
	ld a, b
	ld b, 0
	add hl, bc
	ld [hl], a
	ret

RaiseAdventureCounter::
; Story progress only moves forward: the counter becomes the larger of its
; value and b.
	ld a, BANK(wAdventureCounters)
	call StackCallInWRAMBankA
	ld a, c
	cp NUM_ADV_COUNTERS
	ret nc
	ld hl, wAdventureCounters
	ld a, b
	ld b, 0
	add hl, bc
	cp [hl]
	ret c
	ld [hl], a
	ret

AdventureFlagAction::
	ld a, BANK(wAdventureFlags)
	call StackCallInWRAMBankA
	ld a, d
	cp HIGH(NUM_ADV_FLAGS)
	jr nc, .out_of_range
	ld hl, wAdventureFlags
	jmp FlagAction
.out_of_range
	xor a
	ld c, a
	ret ; z: clear

SetAdventureLoaded::
; a is lost: the state now counts as loaded from a record (b = 1) or as not
; (b = 0).
	ld a, BANK(wAdventureLoaded)
	call StackCallInWRAMBankA
	ld a, b
	ld [wAdventureLoaded], a
	ret

GetAdventureLoaded:
	ld a, BANK(wAdventureLoaded)
	call StackCallInWRAMBankA
	ld a, [wAdventureLoaded]
	and a
	ret

FinishAdventureLoad::
; After a save's data is loaded (engine/menus/save.asm): a save that had no
; record starts with every adventure unstarted, and the rows of
; AdventureMigrations raise the counters its existing progress logically
; implies. A save that had a record is left exactly as saved.
	call GetAdventureLoaded
	ret nz
	ld b, 1
	call SetAdventureLoaded
	ld hl, AdventureMigrations
.loop
	ld a, [hli]
	cp -1
	ret z
	ld c, a ; counter
	ld a, [hli]
	push af ; value
	ld a, [hli]
	ld e, a
	ld a, [hli]
	ld d, a ; event flag
	push hl
	push bc
	ld b, CHECK_FLAG
	call EventFlagAction ; (wEventFlags is in the default WRAM bank, which is selected here)
	pop bc
	jr z, .next
	pop hl
	pop af
	ld b, a
	push hl
	call RaiseAdventureCounter
	pop hl
	jr .loop
.next
	pop hl
	pop af
	jr .loop

AdventureMigrations:
; counter, value, event flag: raise the counter to the value if the event is
; set. Only for progress a vanilla save really implies. A new adventure is
; never marked finished because the save has badges; at most it is marked
; "available" or "its prerequisite is done". A row names an existing event;
; EventFlagAction reads wEventFlags, which is in WRAM bank 1.
	db ADVC_MIGRATION_TEST, 1
	dw EVENT_BEAT_FALKNER
	db -1
