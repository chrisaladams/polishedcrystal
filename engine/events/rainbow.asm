; Link Edition: the persistent rainbow over Route 29 (docs/cinematic-phase2-ho-oh.md, utils/cinematic/make_rainbow_arch.py).
; While ENGINE_RAINBOW_DAY is set, on Route 29 only: variant metatiles (the base metatile with arch tiles on it, same collision) replace unused ids in the
; decompressed metatile tables, the map's blocks that the arch crosses are switched to them, the arch's tiles are loaded into free VRAM bank 1 BG tile
; slots and BG palettes 3, 4 and 6 (unused on Route 29) carry its colors. Nothing is changed in ROM tilesets, maps or collision. A marker in the table's
; last (unused) metatile makes the next map setup decompress the tileset afresh when the player has left, so no other map ever sees a variant.

INCLUDE "data/events/rainbow_arch.asm"

DEF RAINBOW_MARKER EQU $a5

RainbowActive::
; carry set if Route 29 is the current map and the rainbow's day flag is set
	ld a, [wDailyFlags4]
	bit DAILYFLAGS4_RAINBOW_DAY_F, a
	jr z, .no
	ld a, [wMapGroup]
	cp GROUP_ROUTE_29
	jr nz, .no
	ld a, [wMapNumber]
	cp MAP_ROUTE_29
	jr nz, .no
	scf
	ret
.no
	and a
	ret

ApplyRainbowBlocks::
; the map callback (MAPCALLBACK_TILES): the arch's blocks become their variants
	call RainbowActive
	ret nc
	ld hl, RainbowBlocks
	ld c, RAINBOW_BLOCK_COUNT
.loop
	ld a, [hli]
	ld e, a
	ld a, [hli]
	ld d, a
	ld a, [hli]
	push hl
	ld hl, wOverworldMapBlocks
	add hl, de
	ld [hl], a
	pop hl
	dec c
	jr nz, .loop
	ret

RainbowCommit::
; the dawn scene, with the flag just set and the map on screen: the world's data takes the arch (its blocks, the metatile table, the tile graphics) so that
; what the flight drew stays and the map scrolls on with it
	call RainbowActive
	ret nc
	call ApplyRainbowBlocks
	call ApplyRainbowMetatiles
	jmp LoadRainbowGFX

RainbowMaintainMetatiles::
; the tileset is unchanged: carry if it must be decompressed again (the tables hold variants and this is not Route 29 with the rainbow)
	call RainbowActive
	jr nc, .inactive
	call ApplyRainbowMetatiles
	and a
	ret
.inactive
	ldh a, [rWBK]
	push af
	ld a, BANK(wDecompressedMetatiles)
	ldh [rWBK], a
	ld a, [wDecompressedMetatiles + 255 * 16]
	cp RAINBOW_MARKER
	jr z, .dirty
	pop af
	ldh [rWBK], a
	and a
	ret
.dirty
	pop af
	ldh [rWBK], a
	scf
	ret

RainbowAfterDecompress::
; the tables were just decompressed: no variants in them, no marker; then put the variants in if the rainbow is up
	ldh a, [rWBK]
	push af
	ld a, BANK(wDecompressedMetatiles)
	ldh [rWBK], a
	xor a
	ld [wDecompressedMetatiles + 255 * 16], a
	pop af
	ldh [rWBK], a
	call RainbowActive
	ret nc
	; fallthrough
ApplyRainbowMetatiles::
	ldh a, [rWBK]
	push af
	ld hl, RainbowMetatiles
	ld a, RAINBOW_META_COUNT
	ldh [hMathBuffer + 1], a
.loop
	ld a, [hli]
	ldh [hMathBuffer], a
	ld a, BANK(wDecompressedMetatiles)
	ldh [rWBK], a
	call .Dest16
	ld bc, 16
	call CopyBytes
	ld a, BANK(wDecompressedAttributes)
	ldh [rWBK], a
	call .Dest16
	ld bc, 16
	call CopyBytes
	ld a, BANK(wDecompressedCollisions)
	ldh [rWBK], a
	call .Dest4
	ld bc, 4
	call CopyBytes
	ldh a, [hMathBuffer + 1]
	dec a
	ldh [hMathBuffer + 1], a
	jr nz, .loop
	ld a, BANK(wDecompressedMetatiles)
	ldh [rWBK], a
	ld a, RAINBOW_MARKER
	ld [wDecompressedMetatiles + 255 * 16], a
	pop af
	ldh [rWBK], a
	ret

.Dest16
; de = the table address of metatile [hMathBuffer], 16 bytes each
	ldh a, [hMathBuffer]
	swap a
	ld e, a
	and $0f
	add HIGH(wDecompressedMetatiles)
	ld d, a
	ld a, e
	and $f0
	ld e, a
	ret

.Dest4
	ldh a, [hMathBuffer]
	rlca
	rlca
	and 3
	add HIGH(wDecompressedCollisions)
	ld d, a
	ldh a, [hMathBuffer]
	add a
	add a
	ld e, a
	ret

LoadRainbowGFX::
; after the tileset's graphics: the arch's tiles into BG tile slots RAINBOW_TILE_FIRST.. of VRAM bank 1
	call RainbowActive
	ret nc
	ldh a, [rVBK]
	push af
	ld a, 1
	ldh [rVBK], a
	ld hl, vTiles1 + (RAINBOW_TILE_FIRST - $80) * TILE_SIZE
	ld de, RainbowTileGFX
	ld b, BANK(RainbowTileGFX)
	ld c, RAINBOW_TILE_COUNT
	call Get2bpp
	pop af
	ldh [rVBK], a
	ret

RainbowSetPalettes::
; BG palettes 3, 4 and 6 get the spectrum, each with the terrain's own base color (palette 2's color 0) behind it; wBGPals1 and wBGPals2
	ld a, [wTimeOfDay] ; (before the WRAM bank changes)
	ldh [hMathBuffer + 3], a
	ldh a, [rWBK]
	push af
	ld a, BANK(wBGPals1)
	ldh [rWBK], a
	ld hl, wBGPals1 palette 2
	ld a, [hli]
	ldh [hMathBuffer], a
	ld a, [hl]
	ldh [hMathBuffer + 1], a
	ld hl, RainbowPalColors
	ld de, wBGPals1 palette 3
	call .Palette
	ld de, wBGPals1 palette 4
	call .Palette
	ld de, wBGPals1 palette 6
	call .Palette
	ld hl, RainbowPalColors
	ld de, wBGPals2 palette 3
	call .Palette
	ld de, wBGPals2 palette 4
	call .Palette
	ld de, wBGPals2 palette 6
	call .Palette
	pop af
	ldh [rWBK], a
	ld a, 1
	ldh [hCGBPalUpdate], a
	ret

.Palette
	ldh a, [hMathBuffer]
	ld [de], a
	inc de
	ldh a, [hMathBuffer + 1]
	ld [de], a
	inc de
	ld c, 6
.copy
	ld a, [hli]
	ld [de], a
	inc de
	dec c
	jr nz, .copy
	; at night the arch is dimmed to half brightness (each channel halved), the terrain color behind it left as it is
	ldh a, [hMathBuffer + 3]
	cp NITE
	ret nz
	ld a, e
	sub 6
	ld e, a
	ld a, d
	sbc 0
	ld d, a
	ld c, 3
.dim
	ld a, [de]
	ld b, a ; low byte
	inc de
	ld a, [de]
	srl a
	ldh [hMathBuffer + 2], a
	ld a, b
	rra
	and $ef
	dec de
	ld [de], a
	inc de
	ldh a, [hMathBuffer + 2]
	and $3d
	ld [de], a
	inc de
	dec c
	jr nz, .dim
	ret

; red, orange, yellow | yellow, green, blue | green, blue, violet
RainbowPalColors:
	RGB 31, 6, 4
	RGB 31, 17, 2
	RGB 31, 29, 5
	RGB 31, 29, 5
	RGB 8, 26, 10
	RGB 5, 15, 31
	RGB 8, 26, 10
	RGB 5, 15, 31
	RGB 19, 7, 28
