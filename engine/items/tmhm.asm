CanLearnTMHMMove:
	ld a, [wCurPartySpecies]
	ld [wCurSpecies], a
	call GetBaseData
	ld hl, wBaseTMHM
	push hl

	ld a, [wPutativeTMHMMove]
	ld b, a
	ld c, 0
	ld hl, TMHMMoves
.loop
	ld a, [hli]
	and a
	jr z, .end
	cp b
	jr z, .found
	inc c
	jr .loop

.found
	pop hl
	ld b, CHECK_FLAG
	push de
	ld d, 0
	farcall SmallFlagAction
	pop de
	ret

.end
	pop hl
; These lessons have no TM slot. Use the same list for party-menu hints
; and the tutor's actual check, without adding compatibility bits to species.
	ld hl, .EncoreSpecies
	ld a, b
	cp ENCORE
	jr z, .story_move
	ld hl, .MachPunchSpecies
	cp MACH_PUNCH
	jr z, .story_move
	ld hl, .DragonBreathSpecies
	cp DRAGONBREATH
	jr nz, .incompatible
.story_move
	ld a, [wCurForm]
	ld c, 0
	bit MON_EXTSPECIES_F, a
	jr z, .base_species
	inc c
.base_species
	ld a, [wCurPartySpecies]
	ld b, a
.species_loop
	ld a, [hli]
	and a
	jr z, .incompatible
	cp b
	ld a, [hli]
	jr nz, .species_loop
	cp c
	jr nz, .species_loop
	ld c, 1
	ret
.incompatible
	ld c, 0
	ret

.EncoreSpecies
	dw PSYDUCK, GOLDUCK, POLIWAG, POLIWHIRL, POLIWRATH, POLITOED
	dw LEDYBA, LEDIAN, PICHU, PIKACHU, RAICHU, HOPPIP, SKIPLOOM, JUMPLUFF
	db 0
.MachPunchSpecies
	dw MACHOP, MACHOKE, MACHAMP, TYROGUE, HITMONLEE, HITMONCHAN, HITMONTOP
	dw MAGBY, MAGMAR, MAGMORTAR
	db 0
.DragonBreathSpecies
	dw HORSEA, SEADRA, KINGDRA, CHARMANDER, CHARMELEON, CHARIZARD
	db 0

GetTMHMMove:
	ld a, [wTempTMHM]
	dec a
	ld hl, TMHMMoves
	ld b, 0
	ld c, a
	add hl, bc
	ld a, [hl]
	ld [wTempTMHM], a
	ret

INCLUDE "data/moves/tmhm_moves.asm"
