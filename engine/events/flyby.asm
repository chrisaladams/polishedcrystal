; Link Edition: the legendary passes of The Power of One (maps/ShamoutiShrineRuins.asm, utils/cinematic/make_flybys.py): Moltres, Zapdos and Articuno cross the real
; map, and Lugia rises out of the water in front of the player. The same machinery as Ho-Oh's flight (engine/events/flight.asm: borrowed sprite palettes, tiles in
; VRAM bank 1's sprite half, its own frame loop), generalized to a pass read from ROM: header, tiles, then one 20-byte record per frame. Per frame: an actor of 4x4
; sprites (with an optional water's-edge clip: rows below it are not drawn), its shadow, four particles. 24 sprites in all.

DEF FLYBY_OAM_SLOTS EQU 34
DEF FLYBY_HEADER EQU 8
DEF FLYBY_RECORD EQU 19

FlybyTable:
	dba FlybyMoltres
	dba FlybyZapdos
	dba FlybyArticuno
	dba FlybyEmerge
	dba FlybyHover
	dba FlybyRise

CinematicFlyby::
IF DEF(OBJ16)
	call OBJ16BeginDirect
ENDC
; hScriptVar = the pass (0 Moltres, 1 Zapdos, 2 Articuno, 3 Lugia). The creatures of the road are out of sight already (FlightHideNext); this hides any left.
	call FlightHideMobs
	ldh a, [hScriptVar]
	ld e, a
	ld d, 0
	ld hl, FlybyTable
	add hl, de
	add hl, de
	add hl, de
	ld a, [hli]
	ld [wFlybyBank], a
	ld a, [hli]
	ld [wFlybyPtr], a
	ld a, [hl]
	ld [wFlybyPtr + 1], a
	; the header and palettes
	ld a, [wFlybyPtr]
	ld l, a
	ld a, [wFlybyPtr + 1]
	ld h, a
	ld de, wFlybyHdr
	ld bc, FLYBY_HEADER + 32
	ld a, [wFlybyBank]
	call FarCopyBytes
	; the pointer now: the tiles follow the header and palettes
	ld a, [wFlybyPtr]
	ld l, a
	ld a, [wFlybyPtr + 1]
	ld h, a
	ld bc, FLYBY_HEADER + 32
	add hl, bc
	ld a, l
	ld [wFlybyPtr], a
	ld a, h
	ld [wFlybyPtr + 1], a
	call FlightFindPals
	call FlightPalsIn
	ld a, 1
	ldh [rVBK], a
	ld hl, vTiles0
	ld a, [wFlybyPtr]
	ld e, a
	ld a, [wFlybyPtr + 1]
	ld d, a
	ld a, [wFlybyBank]
	ld b, a
	ld a, [wFlybyHdr + 4]
	ld c, a
	call Get2bpp
	xor a
	ldh [rVBK], a
	; the timeline starts after the tiles (tile count x 16 bytes)
	ld a, [wFlybyHdr + 4]
	swap a
	ld c, a
	and $0f
	ld b, a
	ld a, c
	and $f0
	ld c, a
	ld a, [wFlybyPtr]
	ld l, a
	ld a, [wFlybyPtr + 1]
	ld h, a
	add hl, bc
	ld a, l
	ld [wFlybyPtr], a
	ld a, h
	ld [wFlybyPtr + 1], a
	ld a, [wFlybyHdr]
	ld [wFlightCount], a
	ld a, [wFlybyHdr + 1]
	ld [wFlightCount + 1], a
.frame
	; this frame's record, from its bank
	ld a, [wFlybyPtr]
	ld l, a
	ld a, [wFlybyPtr + 1]
	ld h, a
	ld de, wFlightCur
	ld bc, FLYBY_RECORD
	ld a, [wFlybyBank]
	call FarCopyBytes
	call FlybyDrawFrame
	call DelayFrame
	call FlybyEvents
	ld a, [wFlybyPtr]
	ld l, a
	ld a, [wFlybyPtr + 1]
	ld h, a
	ld bc, FLYBY_RECORD
	add hl, bc
	ld a, l
	ld [wFlybyPtr], a
	ld a, h
	ld [wFlybyPtr + 1], a
	ld a, [wFlightCount]
	sub 1
	ld [wFlightCount], a
	ld a, [wFlightCount + 1]
	sbc 0
	ld [wFlightCount + 1], a
	ld b, a
	ld a, [wFlightCount]
	or b
	jr nz, .frame
	; the actors away, the palettes given back
	ld hl, wShadowOAMSprite00
	ld a, [wFlybyHdr + 6]
	add a
	add a
	ld b, a
	ld a, [wFlybyHdr + 7]
	add b
	add 4
	ld c, a ; (the slots this pass used: particles, actor, shadow)
.clear
	ld a, OAM_YCOORD_HIDDEN
	ld [hli], a
	xor a
	ld [hli], a
	ld [hli], a
	ld [hli], a
	dec c
	jr nz, .clear
IF DEF(OBJ16)
	call OBJ16EndDirect
ENDC
	jmp FlightPalsBack

FlybyDrawFrame:
; the 24 sprites from OAM slot 0: four particles, the actor (16), its shadow (4)
	ld hl, wShadowOAMSprite00
	ld de, wFlightCur + 7
	ld a, [wFlybyHdr + 7]
	ld c, a
.particle
	ld a, [de]
	inc de
	ld [wFlightX], a
	ld a, [de]
	inc de
	ld [wFlightY], a
	ld a, [de]
	inc de
	ld [wFlightTile], a
	and a
	jr nz, .on
	ld [wFlightX], a
.on
	ld a, 1
	ld [wFlightCols], a
	ld [wFlightRows], a
	ld a, [wFlightPals + 2]
	or OAM_BANK1
	ld [wFlightAttr], a
	push de
	push bc
	call FlightPlace
	pop bc
	pop de
	dec c
	jr nz, .particle
	; the actor (none in an effects-only pass: the real map object is the creature)
	ld a, [wFlybyHdr + 6]
	and a
	jr z, .shadow
	ld a, [wFlightCur]
	ld [wFlightX], a
	ld a, [wFlightCur + 1]
	ld [wFlightY], a
	ld a, [wFlightCur + 2]
	and 1
	jr z, .pose0
	ld a, [wFlybyHdr + 6]
	add a
	add a ; (cols x 4 tiles a pose)
.pose0
	ld [wFlightTile], a
	ld a, [wFlybyHdr + 6]
	ld [wFlightCols], a
	ld a, 4
	ld [wFlightRows], a
	ld a, [wFlightPals]
	or OAM_BANK1
	ld [wFlightAttr], a
	push hl
	call FlightPlace
	; the water's edge: sprite rows at or below the clip are not drawn
	ld a, [wFlightCur + 5]
	and a
	jr z, .no_clip
	ld b, a
	pop hl ; the actor's first entry
	ld a, [wFlybyHdr + 6]
	add a
	add a
	ld c, a ; (cols x 4 rows entries)
.clip
	ld a, [hl]
	cp OAM_YCOORD_HIDDEN
	jr z, .next
	cp b
	jr c, .next
	ld a, OAM_YCOORD_HIDDEN
	ld [hl], a
.next
	inc hl
	inc hl
	inc hl
	inc hl
	dec c
	jr nz, .clip
	jr .shadow
.no_clip
	pop de ; (the pushed hl: the actor's first entry; hl is already past the actor)
.shadow
	; the shadow
	ld a, [wFlightCur + 3]
	ld [wFlightX], a
	ld a, [wFlightCur + 4]
	ld [wFlightY], a
	ld a, [wFlightCur + 2]
	srl a
	and 1
	add a
	add a
	ld c, a
	ld a, [wFlybyHdr + 6]
	add a
	add a
	add a ; (the shadow's tiles follow the actor's two poses)
	add c
	ld [wFlightTile], a
	ld a, 4
	ld [wFlightCols], a
	ld a, 1
	ld [wFlightRows], a
	ld a, [wFlightPals + 1]
	or OAM_BANK1
	ld [wFlightAttr], a
	jmp FlightPlace

FlybyEvents:
; the frame's sounds: bit 0 the cry, bit 1 thunder, bit 2 the element's sound (from the header)
	ld a, [wFlightCur + 6]
	and a
	ret z
	ld b, a
	bit 0, b
	jr z, .no_cry
	push bc
	ld a, [wFlybyHdr + 2]
	ld c, a
	ld a, [wFlybyHdr + 3]
	ld b, a
	call PlayMonCry2
	pop bc
.no_cry
	bit 1, b
	jr z, .no_thunder
	push bc
	ld de, SFX_THUNDER_OW
	call PlaySFX
	pop bc
.no_thunder
	bit 2, b
	ret z
	ld a, [wFlybyHdr + 5]
	ld e, a
	ld d, 0
	jmp PlaySFX

; ---------------------------------------------------------------- the flood: a temporary pond where the ground was, for Lugia to rise from
; Six blocks of the plaza north of the player (three wide, two deep) turn to water, one stage at a time; the water is the tileset's own, so it animates by
; itself. ShamoutiPool: hScriptVar 1 = the front middle block, 2 = the front row, 3 = all six, 0 = every block put back. The original blocks are kept in
; wPoolSaved. Collision follows the blocks (water), which is why the pond is put back before the scene ends.

DEF POOL_WATER_BLOCK EQU 53 ; the Shamouti tileset's all-water block

PoolCells:
	db  0, -1
	db -1, -1
	db  1, -1
	db  0, -2
	db -1, -2
	db  1, -2

ShamoutiPool::
	ldh a, [hScriptVar]
	ld b, a
	and a
	jr z, .restore
	cp 1
	jr nz, .no_save
	call .Save
.no_save
	ld a, b
	ld c, 1
	cp 1
	jr z, .go
	ld c, 3
	cp 2
	jr z, .go
	ld c, 6
.go
	ld hl, PoolCells
.set
	push bc
	push hl
	call .CellAddress
	ld [hl], POOL_WATER_BLOCK
	pop hl
	inc hl
	inc hl
	pop bc
	dec c
	jr nz, .set
	jr .redraw

.restore
	ld hl, PoolCells
	ld c, 6
	ld de, wPoolSaved
.put
	push bc
	push hl
	push de
	call .CellAddress
	pop de
	ld a, [de]
	inc de
	ld [hl], a
	pop hl
	inc hl
	inc hl
	pop bc
	dec c
	jr nz, .put
.redraw
	xor a
	assert NO_BG_MAP_TRANSFER == 0
	ldh [hBGMapMode], a
	call LoadMapPart
	farjp ReloadMapPart

.Save
	ld hl, PoolCells
	ld c, 6
	ld de, wPoolSaved
.save
	push bc
	push hl
	push de
	call .CellAddress
	ld a, [hl]
	pop de
	ld [de], a
	inc de
	pop hl
	inc hl
	inc hl
	pop bc
	dec c
	jr nz, .save
	ret

.CellAddress
; hl = PoolCells entry; returns hl = the address in wOverworldMapBlocks of the player's block plus that cell
	ld a, [hli]
	ld b, a ; dx (signed)
	ld c, [hl] ; dy (signed, negative)
	ld a, [wMapWidth]
	add 6
	ld e, a ; the row stride
	ld a, [wYCoord]
	srl a
	add 3
	ld d, a ; (the player's block row + 3)
	ld a, c
	add d
	ld d, a ; the cell's block row + 3
	ld hl, wOverworldMapBlocks
	ld a, d
	and a
	jr z, .row_done
.rows
	push de
	ld d, 0
	add hl, de
	pop de
	dec d
	jr nz, .rows
.row_done
	ld a, [wXCoord]
	srl a
	add 3
	add b
	ld e, a
	ld d, 0
	add hl, de
	ret
