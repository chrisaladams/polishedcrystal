; Link Edition: Ho-Oh's flight over Route 29, in the live map (scene_flight, docs/cinematic-phase2-ho-oh.md). The map stays on screen with the player and Lyra
; in it; the actors are sprites drawn by this routine, frame by frame, from a generated timeline (data/events/ho_oh_flight.asm): Ho-Oh itself (the follower's
; own side-facing art, doubled), its shadow (the same shape flattened) on the ground, golden sparkles from its tail, the Rainbow Feather falling from it, and a
; rainbow laid in the sky behind it from two BG tiles. Wild Pokemon and the follower are hidden for the length of the flight (the 40-sprite budget) and
; shown again at its end; the sprite tiles live in VRAM bank 1's sprite half, which the overworld leaves empty, and four sprite palettes that no visible
; sprite uses are borrowed and given back. Nothing here uses a random number.

INCLUDE "data/events/ho_oh_flight.asm"

DEF FLIGHT_SLOT_FEATHER EQU 0
DEF FLIGHT_FIRST_TILE_FEATHER EQU 51
DEF FLIGHT_OAM_SLOTS EQU 27 ; feather 4, sparkles 3, Ho-Oh 16, shadow 4

CinematicFlight::
IF DEF(OBJ16)
	call OBJ16BeginDirect ; the scene's sprites are 8x8 OAM entries
ENDC
	ld hl, FlightObjPals
	ld de, wFlybyPals
	ld bc, 32
	call CopyBytes
	call FlightHideMobs
	call FlightSetUp
	ld a, LOW(FLIGHT_FRAMES)
	ld [wFlightCount], a
	ld a, HIGH(FLIGHT_FRAMES)
	ld [wFlightCount + 1], a
	ld hl, RainbowCells
	ld a, l
	ld [wFlightCellPtr], a
	ld a, h
	ld [wFlightCellPtr + 1], a
	ld a, RAINBOW_CELL_COUNT
	ld [wFlightCellsLeft], a
	ld hl, FlightTimeline
.frame
	push hl
	call FlightDrawFrame
	call DelayFrame
	call FlightAfterFrame
	pop hl
	ld bc, FLIGHT_RECORD
	add hl, bc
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
	; the actors away (the landed feather's sprites stay for the script's appear to take over without a gap), the palettes given back; the hidden
	; Pokemon come back one at a time by the script (FlightShowNext)
.flush
	ld a, [wFlightCellsLeft]
	and a
	jr z, .flushed
	call DelayFrame
	xor a
	call FlightRainbowTo
	jr .flush
.flushed
	call FlightClearOAM
IF DEF(OBJ16)
	call OBJ16EndDirect
ENDC
	jmp FlightPalsBack

FlightHideInit::
	xor a
	ld [wFlightHide], a
	ld [wFlightHide + 1], a
	ret

FlightHideNext::
; the next wild Pokemon or the follower still in sight goes out of it (and into the mask); the script staggers the calls so they leave one by one
	ld hl, wObjectStructs
	ld de, 1 ; the bit of the struct
	ld c, NUM_OBJECT_STRUCTS
.loop
	ld a, [hl]
	cp SPRITE_WILD_MON
	jr z, .maybe
	cp SPRITE_FOLLOWER_MON
	jr nz, .next
.maybe
	push hl
	push bc
	ld bc, OBJECT_FLAGS1
	add hl, bc
	bit INVISIBLE_F, [hl]
	jr nz, .skip
	set INVISIBLE_F, [hl]
	ld a, [wFlightHide]
	or e
	ld [wFlightHide], a
	ld a, [wFlightHide + 1]
	or d
	ld [wFlightHide + 1], a
	pop bc
	pop hl
	jmp UpdateSprites
.skip
	pop bc
	pop hl
.next
	push bc
	ld bc, OBJECT_LENGTH
	add hl, bc
	pop bc
	sla e
	rl d
	dec c
	jr nz, .loop
	ret

FlightHideMobs:
; all that are still in sight, at once (the flight's own guarantee)
	ld a, [wFlightTmp2]
	push af
.again
	ld hl, wFlightHide
	ld a, [hli]
	ld b, a
	ld c, [hl]
	push bc
	call FlightHideNext
	pop bc
	ld hl, wFlightHide
	ld a, [hli]
	cp b
	jr nz, .again
	ld a, [hl]
	cp c
	jr nz, .again
	pop af
	ld [wFlightTmp2], a
	ret

FlightShowAll::
; every one still hidden comes back (the end of a scene: however many there were)
	ld a, [wFlightHide]
	ld b, a
	ld a, [wFlightHide + 1]
	or b
	ret z
	call FlightShowNext
	jr FlightShowAll

FlightShowNext::
; the first hidden one comes back
	ld hl, wObjectStructs
	ld de, 1
	ld c, NUM_OBJECT_STRUCTS
.loop
	ld a, [wFlightHide]
	and e
	ld b, a
	ld a, [wFlightHide + 1]
	and d
	or b
	jr z, .next
	push hl
	push bc
	ld bc, OBJECT_FLAGS1
	add hl, bc
	res INVISIBLE_F, [hl]
	pop bc
	pop hl
	ld a, e
	cpl
	ld b, a
	ld a, [wFlightHide]
	and b
	ld [wFlightHide], a
	ld a, d
	cpl
	ld b, a
	ld a, [wFlightHide + 1]
	and b
	ld [wFlightHide + 1], a
	jmp UpdateSprites
.next
	push bc
	ld bc, OBJECT_LENGTH
	add hl, bc
	pop bc
	sla e
	rl d
	dec c
	jr nz, .loop
	ret

FlightSetUp:
	call FlightFindPals
	call FlightPalsIn
	; the sprite tiles, in VRAM bank 1's sprite half; the rainbow's two BG tiles in bank 1's free tile slots
	ld a, 1
	ldh [rVBK], a
	ld hl, vTiles0
	ld de, FlightObjTiles
	ld b, BANK(FlightObjTiles)
	ld c, 55
	call Get2bpp
	ld hl, vTiles1 + (RAINBOW_TILE_FIRST - $80) * TILE_SIZE
	ld de, RainbowTileGFX
	ld b, BANK(RainbowTileGFX)
	ld c, RAINBOW_TILE_COUNT
	call Get2bpp
	xor a
	ldh [rVBK], a
	; the arch's palettes (BG palettes 3, 4 and 6, which Route 29's tiles do not use)
	farcall RainbowSetPalettes
	ret

FlightFindPals:
; wFlightPals = the four highest sprite palette slots no visible sprite uses
	ld hl, wFlightPals
	ld a, 7
	ld [hli], a
	ld a, 6
	ld [hli], a
	ld a, 5
	ld [hli], a
	ld a, 4
	ld [hl], a
	xor a
	ld [wFlightTmp], a ; the slots in use
	ld hl, wShadowOAMSprite00
	ld c, OAM_COUNT
.scan
	ld a, [hl]
	and a
	jr z, .skip
	cp OAM_YCOORD_HIDDEN
	jr z, .skip
	push hl
	inc hl
	inc hl
	inc hl
	ld a, [hl]
	and %111
	ld e, a
	ld d, 0
	ld hl, FlightBits
	add hl, de
	ld a, [hl]
	ld hl, wFlightTmp
	or [hl]
	ld [hl], a
	pop hl
.skip
	inc hl
	inc hl
	inc hl
	inc hl
	dec c
	jr nz, .scan
	ld hl, wFlightPals
	ld c, 7
	ld b, 4
.pick
	ld e, c
	ld d, 0
	push hl
	ld hl, FlightBits
	add hl, de
	ld a, [hl]
	pop hl
	ld d, a
	ld a, [wFlightTmp]
	and d
	jr nz, .next_slot
	ld a, c
	ld [hli], a
	dec b
	ret z
.next_slot
	ld a, c
	and a
	ret z
	dec c
	jr .pick

FlightBits:
	db %00000001, %00000010, %00000100, %00001000, %00010000, %00100000, %01000000, %10000000

FlightSlotHL:
; hl = the target palette (wOBPals1) of borrowed slot [wFlightTmp2]
	ld a, [wFlightTmp2]
	ld e, a
	ld d, 0
	ld hl, wFlightPals
	add hl, de
	ld a, [hl]
	ld l, a
	ld h, 0
	add hl, hl
	add hl, hl
	add hl, hl
	ld de, wOBPals1
	add hl, de
	ret

FlightSaveDE:
; de = the save area of borrowed slot [wFlightTmp2]: target, then displayed palette
	ld a, [wFlightTmp2]
	swap a
	ld e, a
	ld d, 0
	ld hl, wFlightSavedPals
	add hl, de
	ld d, h
	ld e, l
	ret

FlightOurHL:
; hl = our palette for borrowed slot [wFlightTmp2]
	ld a, [wFlightTmp2]
	add a
	add a
	add a
	ld e, a
	ld d, 0
	ld hl, wFlybyPals
	add hl, de
	ret

FlightCopy8:
; 8 bytes from hl to de (both advance)
	ld bc, 8
	jmp CopyBytes

FlightDisplayed:
; hl += the distance from a target palette to the displayed one
	ld bc, wOBPals2 - wOBPals1
	add hl, bc
	ret

FlightPalsIn:
; save the four borrowed slots (target, then displayed) and write ours into both
	ldh a, [rWBK]
	push af
	ld a, BANK(wOBPals1)
	ldh [rWBK], a
	xor a
	ld [wFlightTmp2], a
.loop
	call FlightSlotHL
	push hl
	call FlightSaveDE
	pop hl
	call FlightCopy8
	call FlightSlotHL
	call FlightDisplayed
	push hl
	call FlightSaveDE
	ld a, e
	add 8
	ld e, a
	jr nc, .no_carry
	inc d
.no_carry
	pop hl
	call FlightCopy8
	call FlightOurHL
	push hl
	call FlightSlotHL
	ld d, h
	ld e, l
	pop hl
	call FlightCopy8
	call FlightOurHL
	push hl
	call FlightSlotHL
	call FlightDisplayed
	ld d, h
	ld e, l
	pop hl
	call FlightCopy8
	ld a, [wFlightTmp2]
	inc a
	ld [wFlightTmp2], a
	cp 4
	jr nz, .loop
	pop af
	ldh [rWBK], a
	ld a, 1
	ldh [hCGBPalUpdate], a
	ret

FlightPalsBack:
	ldh a, [rWBK]
	push af
	ld a, BANK(wOBPals1)
	ldh [rWBK], a
	xor a
	ld [wFlightTmp2], a
.loop
	call FlightSaveDE
	ld h, d
	ld l, e
	push hl
	call FlightSlotHL
	ld d, h
	ld e, l
	pop hl
	call FlightCopy8 ; the target back (hl = the save area's second half now)
	push hl
	call FlightSlotHL
	call FlightDisplayed
	ld d, h
	ld e, l
	pop hl
	call FlightCopy8 ; the displayed palette back
	ld a, [wFlightTmp2]
	inc a
	ld [wFlightTmp2], a
	cp 4
	jr nz, .loop
	pop af
	ldh [rWBK], a
	ld a, 1
	ldh [hCGBPalUpdate], a
	ret

FlightDrawFrame:
; hl = the frame's record: copied, then the 27 sprites drawn from OAM slot 0: feather (4), sparkles (3), Ho-Oh (16), shadow (4)
	ld de, wFlightCur
	ld bc, FLIGHT_RECORD
	call CopyBytes
	ld hl, wShadowOAMSprite00
	; the feather
	ld a, [wFlightCur + 4]
	ld [wFlightX], a
	ld a, [wFlightCur + 5]
	ld [wFlightY], a
	ld a, FLIGHT_FIRST_TILE_FEATHER
	ld [wFlightTile], a
	ld a, 2
	ld [wFlightCols], a
	ld [wFlightRows], a
	ld a, [wFlightPals + 3]
	or OAM_BANK1
	ld [wFlightAttr], a
	call FlightPlace
	; the sparkles
	ld de, wFlightCur + 8
	ld c, 3
.sparkle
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
	jr nz, .sparkle_on
	ld [wFlightX], a ; (no tile: hidden)
.sparkle_on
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
	jr nz, .sparkle
	; Ho-Oh
	ld a, [wFlightCur]
	ld [wFlightX], a
	ld a, [wFlightCur + 1]
	ld [wFlightY], a
	ld a, [wFlightCur + 2]
	and 1
	swap a ; (the wing pose: 0 or 16 tiles on)
	ld [wFlightTile], a
	ld a, 4
	ld [wFlightCols], a
	ld [wFlightRows], a
	ld a, [wFlightPals]
	or OAM_BANK1
	ld [wFlightAttr], a
	call FlightPlace
	; its shadow, on the ground across the player and Lyra
	ld a, [wFlightCur + 3]
	ld [wFlightX], a
	ld a, 76 + 16
	ld [wFlightY], a
	ld a, [wFlightCur + 2]
	add a
	add a
	add 32
	ld [wFlightTile], a
	ld a, 4
	ld [wFlightCols], a
	ld a, 1
	ld [wFlightRows], a
	ld a, [wFlightPals + 1]
	or OAM_BANK1
	ld [wFlightAttr], a
	jmp FlightPlace

FlightPlace:
; hl = the next OAM slot. A [wFlightCols] x [wFlightRows] block of 8x8 sprites at (wFlightX - 64 + 8, wFlightY) with tiles in reading order from
; wFlightTile, attributes wFlightAttr; hidden (y = 160) where off the screen or when wFlightX is 0
	ld a, [wFlightRows]
	ld b, a
	ld a, [wFlightY]
	ld [wFlightTmp], a
.row
	ld a, [wFlightCols]
	ld c, a
	ld d, 0 ; the column
.col
	; the sprite's x: wFlightX + 8 * d - 56
	ld a, d
	add a
	add a
	add a
	ld e, a
	ld a, [wFlightX]
	and a
	jr z, .hidden
	add e
	ld e, a
	ld a, 0
	adc 0
	ld [wFlightTmp2], a
	ld a, e
	sub 56
	ld e, a
	ld a, [wFlightTmp2]
	sbc 0
	jr nz, .hidden ; (negative: left of the screen)
	ld a, e
	and a
	jr z, .hidden
	cp 168
	jr nc, .hidden
	ld a, [wFlightTmp]
	ld [hli], a
	ld a, e
	ld [hli], a
	jr .tile
.hidden
	ld a, OAM_YCOORD_HIDDEN
	ld [hli], a
	xor a
	ld [hli], a
.tile
	ld a, [wFlightTile]
	ld [hli], a
	inc a
	ld [wFlightTile], a
	ld a, [wFlightAttr]
	ld [hli], a
	inc d
	dec c
	jr nz, .col
	ld a, [wFlightTmp]
	add 8
	ld [wFlightTmp], a
	dec b
	jr nz, .row
	ret

FlightClearOAM:
	ld hl, wShadowOAMSprite00 + 4 * 4 ; (not the feather's four)
	ld c, FLIGHT_OAM_SLOTS - 4
.loop
	ld a, OAM_YCOORD_HIDDEN
	ld [hli], a
	xor a
	ld [hli], a
	ld [hli], a
	ld [hli], a
	dec c
	jr nz, .loop
	ret

FlightAfterFrame:
; the rainbow's new columns and the frame's sounds (wFlightCur)
	ld a, [wFlightCur + 6]
	call FlightRainbowTo
.no_columns
	ld a, [wFlightCur + 7]
	and a
	ret z
	ld b, a
	bit 0, b
	jr z, .no_cry
	push bc
	ld hl, FlightCryData
	ld a, [hli]
	ld c, a
	ld a, [hl]
	ld b, a
	call PlayMonCry2
	pop bc
.no_cry
	bit 1, b
	jr z, .no_music
	push bc
	ld e, MUSIC_NONE
	call PlayMusic
	xor a
	ld [wMusicFade], a
	call MaxVolume
	ld e, MUSIC_TIN_TOWER
	ld d, 0
	call PlayMusic
	pop bc
.no_music
	bit 2, b
	jr z, .no_release
	push bc
	ld de, SFX_SHINE
	call PlaySFX
	pop bc
.no_release
	bit 3, b
	ret z
	ld de, SFX_HEAL_BELL
	jmp PlaySFX

FlightCryData:
	dp HO_OH, PLAIN_FORM

FlightRainbowTo:
; a = the leftmost screen column the arch has reached (20 = none yet): every cell of the arch (RainbowCells, rightmost first) at or right of it that is not
; yet on the BG map is written, from the pointer on. Few cells a frame, so they all land inside the VBlank that has just begun.
	ldh [hMathBuffer], a
	xor a
	ldh [hMathBuffer + 1], a ; (not yet waited for VBlank)
	ld a, 6
	ldh [hMathBuffer + 2], a ; (cells this frame at most: they must all land inside one VBlank)
	ld hl, wFlightCellPtr
	ld a, [hli]
	ld h, [hl]
	ld l, a
.loop
	ld a, [wFlightCellsLeft]
	and a
	ret z
	ldh a, [hMathBuffer + 2]
	and a
	jr z, .done
	ldh a, [hMathBuffer]
	ld b, a
	ld a, [hl] ; the cell's column
	cp b
	jr c, .done ; (further left than the arch has got)
	ld c, a
	ldh a, [hMathBuffer + 1]
	and a
	jr nz, .waited
	; DelayFrame returns at the top of the frame, where VRAM is not writable: wait for the next VBlank, then write (a few cells, well inside it)
	inc a
	ldh [hMathBuffer + 1], a
.wait
	ldh a, [rLY]
	cp LY_VBLANK
	jr c, .wait
.waited
	ld a, [wFlightCellsLeft]
	dec a
	ld [wFlightCellsLeft], a
	ldh a, [hMathBuffer + 2]
	dec a
	ldh [hMathBuffer + 2], a
	inc hl
	ld a, [hli]
	sub RAINBOW_CANVAS_ROW0
	jr c, .skip ; (above the screen)
	ld b, a
	ld a, [hli]
	ld d, a ; tile
	ld e, [hl] ; attributes
	inc hl
	push hl
	push de
	call FlightBGAddress
	pop de
	ld [hl], d
	ld a, 1
	ldh [rVBK], a
	ld [hl], e
	xor a
	ldh [rVBK], a
	pop hl
	jr .loop
.skip
	inc hl
	inc hl
	jr .loop
.done
	ld a, l
	ld [wFlightCellPtr], a
	ld a, h
	ld [wFlightCellPtr + 1], a
	ret

FlightBGAddress:
; hl = the BG map address of the visible tile at row b, column c (b and c are kept)
	push bc
	ld a, [wBGMapAnchor]
	and %11111
	add c
	and %11111
	ld c, a ; (the absolute column)
	ld a, [wBGMapAnchor]
	swap a
	rrca
	and %111
	ld e, a
	ld a, [wBGMapAnchor + 1]
	and %11
	rlca
	rlca
	rlca
	or e
	add b
	and %11111 ; (the absolute row)
	ld e, a
	swap a
	rlca ; (row & 7) << 5 sits in the high bits
	and %11100000
	add c
	ld l, a
	ld a, e
	srl a
	srl a
	srl a
	add HIGH(vBGMap0)
	ld h, a
	pop bc
	ret

FlightObjPals:
	; Ho-Oh: the follower's own colors (its walking sprite's tan and red, outlined in black)
	RGB 0, 0, 0
	RGB 31, 19, 10
	RGB 31, 7, 1
	RGB 0, 0, 0
	; the shadow: a dark core and a lighter dithered edge, greens that sit on the grass
	RGB 0, 0, 0
	RGB 2, 5, 3
	RGB 8, 14, 5
	RGB 2, 5, 3
	; the sparkles
	RGB 0, 0, 0
	RGB 31, 31, 31
	RGB 31, 28, 10
	RGB 31, 14, 20
	; the feather
	RGB 0, 0, 0
	RGB 28, 28, 31
	RGB 14, 16, 28
	RGB 6, 4, 14
