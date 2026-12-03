ClearSprites::
; Erase OAM data
IF DEF(OBJ16)
	; whatever draws next is 8x8 unless it says otherwise (the overworld says so every frame). The size
	; change is left to the next VBlank that pushes this cleared OAM, so it never shows with the old one.
	ldh a, [hOBJ16]
	and a
	jr z, .obj16_off
	ld a, 1
	ldh [hOBJ16], a
.obj16_off
ENDC
	ld hl, wShadowOAM
	ld bc, wShadowOAMEnd - wShadowOAM
	xor a
	rst ByteFill
	ret

ClearNormalSprites::
	ldh a, [hUsedOAMIndex]
	ld c, a
	; a = OAM_SIZE - a
	cpl
	add OAM_SIZE + 1
	ld h, HIGH(wShadowOAM)
	ld l, a
	xor a
	ld b, a
	rst ByteFill
	ret

HideSprites::
; Set all OAM y-positions to 160 to hide them offscreen
	ld hl, wShadowOAM
	ld b, OAM_COUNT
HideSpritesInRange::
	ld de, OBJ_SIZE
	ld a, OAM_YCOORD_HIDDEN
.loop
	ld [hl], a
	add hl, de
	dec b
	jr nz, .loop
	ret

HidePlayerSprite::
; Set player sprite to 160 to hide it offscreen
	ld a, [wPlayerCurrentOAMSlot]
	cp (OAM_COUNT - 4) * OBJ_SIZE + 1
	ret nc
	ld h, HIGH(wShadowOAM)
	ld l, a
	ld de, OBJ_SIZE
	ld b, 4
IF DEF(OBJ16)
	ldh a, [hOBJ16]
	bit 1, a
	jr z, .obj16_body
	ld b, 2 ; an 8x16 frame draws the player in two OBJs
.obj16_body
ENDC
	ld a, OAM_YCOORD_HIDDEN
.loop
	ld [hl], a
	add hl, de
	dec b
	jr nz, .loop
	ret


FadeToMenu_BackupSprites::
	call FadeToMenu
BackupSprites::
; Copy wShadowOAM to wShadowOAMBackup
	ldh a, [rWBK]
	push af
	ld a, BANK(wShadowOAMBackup)
	ldh [rWBK], a
	ld hl, wShadowOAM
	ld de, wShadowOAMBackup
	ld bc, wShadowOAMEnd - wShadowOAM
	rst CopyBytes
	pop af
	ldh [rWBK], a
	ret

RestoreSprites::
	; Copy wShadowOAMBackup to wShadowOAM
	ldh a, [rWBK]
	push af
	ld a, BANK(wShadowOAMBackup)
	ldh [rWBK], a
	ld hl, wShadowOAMBackup
	ld de, wShadowOAM
	ld bc, wShadowOAMEnd - wShadowOAM
	rst CopyBytes
	pop af
	ldh [rWBK], a
	ret
