; Link Edition: the persistent rainbow over Route 29 (docs/cinematic-phase2-ho-oh.md, utils/cinematic/make_rainbow_arch.py).
; While ENGINE_RAINBOW_DAY is set, on Route 29 only: variant metatiles (the base metatile with arch tiles on it, same collision) replace unused ids in the
; decompressed metatile tables, the map's blocks that the arch crosses are switched to them, the arch's tiles are loaded into free VRAM bank 1 BG tile
; slots and BG palettes 3, 4 and 6 (unused on Route 29) carry its colors. Nothing is changed in ROM tilesets, maps or collision. A marker in the table's
; last (unused) metatile makes the next map setup decompress the tileset afresh when the player has left, so no other map ever sees a variant.

INCLUDE "data/events/rainbow_arch.asm"

DEF RAINBOW_MARKER EQU $a5

RainbowActive::
; carry set if Route 29 is the current map, the rainbow's day flag is set and it is not night (by night the arch's tiles are out of the map altogether)
	ld a, [wTimeOfDay]
	cp NITE
	jr z, .no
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
	inc hl ; (the original block, for RainbowTimeOfDayChanged)
	push hl
	ld hl, wOverworldMapBlocks
	add hl, de
	ld [hl], a
	pop hl
	dec c
	jr nz, .loop
	ret

RainbowTimeOfDayChanged::
; after the time-of-day palettes changed (engine/tilesets/timeofday_pals.asm): when night falls on Route 29 with the rainbow up, the original blocks go back and
; the screen is redrawn from them, so the arch's tiles leave the map completely and no trace of them stays
	ld a, [wTimeOfDay]
	cp NITE
	ret nz
	ld a, [wDailyFlags4]
	bit DAILYFLAGS4_RAINBOW_DAY_F, a
	ret z
	ld a, [wMapGroup]
	cp GROUP_ROUTE_29
	ret nz
	ld a, [wMapNumber]
	cp MAP_ROUTE_29
	ret nz
	ld hl, RainbowBlocks
	ld c, RAINBOW_BLOCK_COUNT
.loop
	ld a, [hli]
	ld e, a
	ld a, [hli]
	ld d, a
	inc hl ; (the variant)
	ld a, [hli] ; the original block
	push hl
	ld hl, wOverworldMapBlocks
	add hl, de
	ld [hl], a
	pop hl
	dec c
	jr nz, .loop
	xor a
	assert NO_BG_MAP_TRANSFER == 0
	ldh [hBGMapMode], a
	call LoadMapPart
	farjp ReloadMapPart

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
; BG palettes 3, 4 and 6: the land's own two colors (the grass's, palette 2's, in 3 and 4; the road's, palette 0's, in 6) and two of the arch's three pastel hues
; (rose and yellow in 3, yellow and periwinkle in 4; the road's 6 has one land color and all three hues); the arch's tiles keep the land's pixels and replace only its light ones, so the land shows through; wBGPals1 and wBGPals2. The hues are blended toward that flat color by the time of day, so the dithered arch
; (a see-through veil by its pixels) also thins with the light: morning slightly, noon not at all, dusk by half, and at night it is gone, not glowing.
	ld a, [wTimeOfDay] ; (before the WRAM bank changes)
	ld hl, .Levels
	ld e, a
	ld d, 0
	add hl, de
	ld a, [hl]
	ldh [hMathBuffer + 3], a
	ldh a, [rWBK]
	push af
	ld a, BANK(wBGPals1)
	ldh [rWBK], a
	ld hl, wBGPals1 palette 2
	call .FlatColors
	ld hl, RainbowPalColors
	ld de, wBGPals1 palette 3
	call .Palette
	ld hl, RainbowPalColors + 2
	ld de, wBGPals1 palette 4
	call .Palette
	ld hl, RainbowPalColors
	ld de, wBGPals2 palette 3
	call .Palette
	ld hl, RainbowPalColors + 2
	ld de, wBGPals2 palette 4
	call .Palette
	ld hl, wBGPals1 palette 0
	call .FlatColors
	; the road's palette carries one land color and all three hues (the blend target is then that color itself)
	ldh a, [hMathBuffer]
	ldh [hMathBuffer + 2], a
	ldh a, [hMathBuffer + 1]
	ldh [hMathBuffer + 4], a
	ld hl, RainbowPalColors
	ld de, wBGPals1 palette 6
	call .Road
	ld hl, RainbowPalColors
	ld de, wBGPals2 palette 6
	call .Road
	pop af
	ldh [rWBK], a
	ld a, 1
	ldh [hCGBPalUpdate], a
	ret

.Levels ; by wTimeOfDay (MORN, DAY, NITE, EVE): how far the hues are blended into the land: 0 none, 1 a quarter, 2 half, 3 wholly (invisible)
	db 1, 0, 3, 2

.FlatColors
; the land's light and dark colors (a palette's colors 0 and 1)
	ld a, [hli]
	ldh [hMathBuffer], a
	ld a, [hli]
	ldh [hMathBuffer + 1], a
	ld a, [hli]
	ldh [hMathBuffer + 2], a
	ld a, [hl]
	ldh [hMathBuffer + 4], a
	ret

.Road
; hl = the hues, de = the palette: the land's color, then three hues
	ldh a, [hMathBuffer]
	ld [de], a
	inc de
	ldh a, [hMathBuffer + 1]
	ld [de], a
	inc de
	call .Blend
	call .Blend
	jr .Blend

.Palette
; hl = the first of two hues, de = the palette: the land's two colors, then the two hues
	push hl
	ldh a, [hMathBuffer]
	ld [de], a
	inc de
	ldh a, [hMathBuffer + 1]
	ld [de], a
	inc de
	ldh a, [hMathBuffer + 2]
	ld [de], a
	inc de
	ldh a, [hMathBuffer + 4]
	ld [de], a
	inc de
	pop hl
	call .Blend
	; fallthrough
.Blend
	ld a, [hli]
	ld c, a
	ld a, [hli]
	ld b, a ; bc = the hue
	ldh a, [hMathBuffer + 3]
	and a
	jr z, .store
	cp 3
	jr z, .land
	push hl
	push de
	push bc
	call .Target ; de = the land's color (the mean of its light and dark)
	pop hl ; the hue again (.Target used bc)
	push hl
	call .Mix ; hl = (hue + land) / 2
	ldh a, [hMathBuffer + 3]
	cp 2
	jr z, .mixed
	ld d, h
	ld e, l
	pop hl ; the hue
	push hl
	call .Mix ; hl = (hue + that) / 2: three quarters hue
.mixed
	ld b, h
	ld c, l
	pop hl ; (the saved hue, not needed)
	pop de
	pop hl
	jr .store
.land
	push de ; (the destination)
	call .Target
	ld b, d
	ld c, e
	pop de
.store
	ld a, c
	ld [de], a
	inc de
	ld a, b
	ld [de], a
	inc de
	ret

.Target
; de = the mean of the land's light and dark colors (the arch's hues fade into it)
	ldh a, [hMathBuffer]
	ld l, a
	ldh a, [hMathBuffer + 1]
	ld h, a
	ldh a, [hMathBuffer + 2]
	ld e, a
	ldh a, [hMathBuffer + 4]
	ld d, a
	call .Mix
	ld d, h
	ld e, l
	ret

.Mix
; hl = (hl + de) / 2, per 5-bit channel
	ld a, h
	and d
	and $04
	ld b, a
	ld a, l
	and e
	and $21
	ld c, a ; bc = both colors' shared low bits
	ld a, h
	and $7b
	ld h, a
	ld a, l
	and $de
	ld l, a
	srl h
	rr l
	ld a, d
	and $7b
	ld d, a
	ld a, e
	and $de
	ld e, a
	srl d
	rr e
	add hl, de
	add hl, bc
	ret

; rose, lime, periwinkle (pastel)
RainbowPalColors:
	RGB 31, 10, 8
	RGB 31, 27, 3
	RGB 7, 14, 31
