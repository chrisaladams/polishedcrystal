ScriptCheckLegendaryAcquisition:
; hScriptVar takes an exact ENGINE_PLAYER_CAUGHT_* flag. The historical,
; directly caught bits remain a source of truth and retain their story uses.
	ldh a, [hScriptVar]
	call CheckLegendaryAcquisition
	ld a, 0
	jr z, .done
	inc a
.done
	ldh [hScriptVar], a
	ret

CheckLegendaryAcquisition:
; a = an exact capture flag. Returns nz if the individual was acquired.
	ld e, a
	ld d, 0
	push de
	ld b, CHECK_FLAG
	farcall EngineFlagAction
	pop de
	ret nz
	ld a, e
	ld b, CHECK_FLAG
	jr LegendaryHistoryAction

LegendaryHistoryAction:
; a = exact capture flag, b = action.
	assert ENGINE_PLAYER_CAUGHT_GALARIAN_MOLTRES - ENGINE_PLAYER_CAUGHT_HO_OH < LEGENDARY_ACQUIRED_BYTES * 8
	sub ENGINE_PLAYER_CAUGHT_HO_OH
	ld e, a
	ld d, 0
	ld hl, ADVF_LEGENDARY_ACQUIRED
	add hl, de
	ld e, l
	ld d, h
	farjp AdventureFlagAction

GetAcquiredLegendaryMask:
; First eight canonical identities, in the original wPlayerCaught bit order.
	assert PLAYER_CAUGHT_HO_OH_F == 0
	assert ENGINE_PLAYER_CAUGHT_RAIKOU - ENGINE_PLAYER_CAUGHT_HO_OH == PLAYER_CAUGHT_RAIKOU_F
	assert ENGINE_PLAYER_CAUGHT_MOLTRES - ENGINE_PLAYER_CAUGHT_HO_OH == PLAYER_CAUGHT_MOLTRES_F
	ld a, BANK(wAdventureState)
	ld hl, wAdventureState + ADV_LEGENDARY_OFFSET
	call GetFarWRAMByte
	ld hl, wPlayerCaught
	or [hl]
	ret

RetireAcquiredRoamers:
; Called when restoring or trading a party and when releasing the beasts.
; Roamer encounter checks and movement keep using the existing structs.
	call GetAcquiredLegendaryMask
	ld b, a
	bit PLAYER_CAUGHT_RAIKOU_F, b
	jr z, .entei
	xor a
	ld [wRoamMon1Species], a
	ld a, GROUP_N_A
	ld [wRoamMon1MapGroup], a
	ld a, MAP_N_A
	ld [wRoamMon1MapNumber], a
.entei
	bit PLAYER_CAUGHT_ENTEI_F, b
	jr z, .suicune
	xor a
	ld [wRoamMon2Species], a
	ld a, GROUP_N_A
	ld [wRoamMon2MapGroup], a
	ld a, MAP_N_A
	ld [wRoamMon2MapNumber], a
.suicune
	bit PLAYER_CAUGHT_SUICUNE_F, b
	ret z
	xor a
	ld [wRoamMon3Species], a
	ld a, GROUP_N_A
	ld [wRoamMon3MapGroup], a
	ld a, MAP_N_A
	ld [wRoamMon3MapNumber], a
	ret

RecordPartyLegendaryHistory:
; The same party that is about to be saved after a completed link trade.
	ld a, [wPartyCount]
	and a
	ret z
	cp PARTY_LENGTH + 1
	ret nc
	ld b, a
	ld hl, wPartyMons
.party
	push bc
	push hl
	call RecordLegendaryMon
	pop hl
	ld bc, PARTYMON_STRUCT_LENGTH
	add hl, bc
	pop bc
	dec b
	jr nz, .party
	ret

MigrateLegendaryHistory:
; Call after loading the party and restoring the current PC directory.
; Classify real Pokémon and forms once. Species-only Dex flags are not used.
	ld de, ADVF_LEGENDARY_MIGRATED
	ld b, CHECK_FLAG
	farcall AdventureFlagAction
	ret nz
	call RecordPartyLegendaryHistory
	ld a, [wDayCareMan]
	bit DAYCAREMAN_HAS_MON_F, a
	ld hl, wBreedMon1
	call nz, RecordLegendaryMon
	ld a, [wDayCareLady]
	bit DAYCARELADY_HAS_MON_F, a
	ld hl, wBreedMon2
	call nz, RecordLegendaryMon
	ld b, 1
.box
	ld c, 1
.slot
	push bc
	farcall GetStorageBoxMon
	jr c, .next
	ld hl, wTempMon
	call nz, RecordLegendaryMon
.next
	pop bc
	inc c
	ld a, c
	cp MONS_PER_BOX + 1
	jr nz, .slot
	inc b
	ld a, b
	cp NUM_BOXES + 1
	jr nz, .box
	ld de, ADVF_LEGENDARY_MIGRATED
	ld b, SET_FLAG
	farjp AdventureFlagAction

RecordLegendaryMon:
; hl = party, Day Care or decoded box structure. Reject Eggs and extended
; species before comparing the low species byte to the Johto/Kanto roster.
	ld a, [hl]
	ld de, MON_FORM
	add hl, de
	bit MON_IS_EGG_F, [hl]
	ret nz
	bit MON_EXTSPECIES_F, [hl]
	ret nz
	ld c, a
	ld a, [hl]
	and FORM_MASK
	ld d, a
	ld hl, LegendaryCaptureFlags
.find
	ld a, [hli]
	and a
	ret z
	cp c
	ld a, [hli]
	jr nz, .find
	cp ENGINE_PLAYER_CAUGHT_ARTICUNO
	jr c, .record
	cp ENGINE_PLAYER_CAUGHT_MOLTRES + 1
	jr nc, .record
	ld e, a
	ld a, d
	cp GALARIAN_FORM
	ld a, e
	jr nz, .record
	assert ENGINE_PLAYER_CAUGHT_GALARIAN_ZAPDOS - ENGINE_PLAYER_CAUGHT_GALARIAN_ARTICUNO == ENGINE_PLAYER_CAUGHT_ZAPDOS - ENGINE_PLAYER_CAUGHT_ARTICUNO
	assert ENGINE_PLAYER_CAUGHT_GALARIAN_MOLTRES - ENGINE_PLAYER_CAUGHT_GALARIAN_ARTICUNO == ENGINE_PLAYER_CAUGHT_MOLTRES - ENGINE_PLAYER_CAUGHT_ARTICUNO
	add ENGINE_PLAYER_CAUGHT_GALARIAN_ARTICUNO - ENGINE_PLAYER_CAUGHT_ARTICUNO
.record
	ld b, SET_FLAG
	jmp LegendaryHistoryAction

LegendaryCaptureFlags:
	db HO_OH, ENGINE_PLAYER_CAUGHT_HO_OH
	db LUGIA, ENGINE_PLAYER_CAUGHT_LUGIA
	db RAIKOU, ENGINE_PLAYER_CAUGHT_RAIKOU
	db ENTEI, ENGINE_PLAYER_CAUGHT_ENTEI
	db SUICUNE, ENGINE_PLAYER_CAUGHT_SUICUNE
	db ARTICUNO, ENGINE_PLAYER_CAUGHT_ARTICUNO
	db ZAPDOS, ENGINE_PLAYER_CAUGHT_ZAPDOS
	db MOLTRES, ENGINE_PLAYER_CAUGHT_MOLTRES
	db MEW, ENGINE_PLAYER_CAUGHT_MEW
	db MEWTWO, ENGINE_PLAYER_CAUGHT_MEWTWO
	db CELEBI, ENGINE_PLAYER_CAUGHT_CELEBI
	db 0
