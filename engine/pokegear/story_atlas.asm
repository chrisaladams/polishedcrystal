; The overlay borrows the Quest Map's region byte while its modal screen is
; open. Tiles are in the map's bank 1 tile space; no OAM slots are used.
	const_def 1
	const ATLAS_DONE
	const ATLAS_AVAILABLE
	const ATLAS_ACTIVE
	const ATLAS_REWARD

	const_def
	const ATLAS_FLAG
	const ATLAS_FEATHER
	const ATLAS_STAR
	const ATLAS_LEAF
	const ATLAS_RUNE
	const ATLAS_ROCKET
	const ATLAS_DRAGON
	const ATLAS_ALERT
	const ATLAS_UNOWN
	const ATLAS_VOICE
	const ATLAS_PSYCHIC
	const ATLAS_BEACON
	const ATLAS_CROWN
	const ATLAS_TROPHY
	const ATLAS_FINALS
DEF ATLAS_NUM_ICONS EQU const_value
DEF ATLAS_BANK1 EQU $08
DEF ATLAS_ICON_STRIDE EQU ATLAS_NUM_ICONS * 2
DEF ATLAS_KEY_STACK EQU $80

LoadStoryAtlasGFX:
; Called by Pokegear_LoadGFX with LCD off.
	ld a, 1
	ldh [rVBK], a
	ld hl, StoryAtlasGFX
	ld de, vTiles5
	ld bc, StoryAtlasGFXEnd - StoryAtlasGFX
	rst CopyBytes
	xor a
	ldh [rVBK], a
	ret

BrowseStoryAtlas:
	call ClearSprites
	ld a, [wPokegearMapPlayerIconLandmark]
	ld e, a
	call QuestMapGetRegion
	ld [wQuestMapRegion], a
	ld hl, StoryAtlasPalettes
	ld de, wBGPals1
	ld bc, 8 palettes
	call FarCopyColorWRAM
	farcall ApplyPals
	ld a, 1
	ldh [hCGBPalUpdate], a
.redraw
	call DrawStoryAtlas
.input
	call DelayFrame
	call GetJoypad
	ldh a, [hJoyPressed]
	and PAD_B | PAD_START
	jr nz, .done
	ldh a, [hJoyPressed]
	bit B_PAD_SELECT, a
	jr nz, .key
	ld b, 1
	bit B_PAD_RIGHT, a
	jr nz, .change
	dec b
	dec b
	bit B_PAD_LEFT, a
	jr z, .input
.change
	call ChangeStoryAtlasRegion
	jr .redraw

.key
	call DrawStoryAtlasKey
.key_input
	call DelayFrame
	call GetJoypad
	ldh a, [hJoyPressed]
	bit B_PAD_START, a
	jr nz, .done
	and PAD_SELECT | PAD_B
	jr z, .key_input
	jr .redraw
.done
	ld a, CGB_POKEGEAR_PALS
	jmp GetCGBLayout

ChangeStoryAtlasRegion:
; B = +1 or -1. Johto is always known, so a cycle always terminates.
	ld a, [wQuestMapRegion]
.next
	add b
	cp $ff
	jr nz, .check_end
	ld a, ORANGE_REGION
.check_end
	cp ORANGE_REGION + 1
	jr c, .candidate
	xor a ; JOHTO_REGION
.candidate
	and a
	jr z, .select
	ld c, a
	ld a, [wPokegearMapPlayerIconLandmark]
	ld e, a
	push bc
	call QuestMapGetRegion
	pop bc
	cp c
	jr z, .known
	ld a, c
	cp KANTO_REGION
	jr z, .kanto
	eventflagcheck EVENT_GOT_ORANGE_TICKET
	jr .learned
.kanto
	eventflagcheck EVENT_FAST_SHIP_FIRST_TIME
.learned
	ld a, c
	jr z, .next
	jr .select
.known
	ld a, c
.select
	ld [wQuestMapRegion], a
	ret

DrawStoryAtlas:
	ld a, [wQuestMapRegion]
	cp KANTO_REGION
	jr z, .kanto
	cp ORANGE_REGION
	jr z, .orange
	farcall FillJohtoMap
	farcall TownMapPals
	farcall TownMapJohtoFlips
	ld de, .Johto
	jr .terrain
.kanto
	farcall FillKantoMap
	farcall TownMapPals
	farcall TownMapKantoFlips
	ld de, .Kanto
	jr .terrain
.orange
	farcall FillOrangeMap
	farcall TownMapPals
	farcall TownMapOrangeFlips
	ld de, .Orange
.terrain
	push de
	hlcoord 0, 0, wAttrmap
	ld bc, SCREEN_AREA
.pal_loop
	ld a, [hl]
	and %111
	ld e, a
	ld d, 0
	push hl
	ld hl, .TerrainPals
	add hl, de
	ld a, [hl]
	pop hl
	ld d, a
	ld a, [hl]
	and %11111000
	or d
	ld [hli], a
	dec bc
	ld a, b
	or c
	jr nz, .pal_loop
	hlcoord 0, 0
	ld bc, SCREEN_WIDTH * 2
	call ClearStoryAtlasRows
	hlcoord 0, 17
	ld bc, SCREEN_WIDTH
	call ClearStoryAtlasRows
	pop de
	hlcoord 0, 0
	rst PlaceString
	hlcoord 0, 1
	ld de, .Controls
	rst PlaceString
	hlcoord 0, 17
	ld de, .Exit
	rst PlaceString

	call StoryAtlasMainLandmark
	jr nc, .stories
	ld c, ATLAS_FLAG
	eventflagcheck EVENT_GOT_A_POKEMON_FROM_ELM
	ld a, ATLAS_AVAILABLE
	jr z, .main
	ld a, ATLAS_ACTIVE
.main
	call DrawStoryAtlasMarker
.stories
	ld hl, StoryAtlasSites
.site
	ld a, [hli]
	cp -1
	jp z, UpdateStoryAtlas
	ld c, a
	ld a, [hli]
	ld e, a
	ld a, [hli]
	ld b, [hl]
	inc hl
	push af
	call QuestMapGetRegion
	ld d, a
	ld a, [wQuestMapRegion]
	cp d
	jr nz, .other_region
	pop af
	push hl
	push de
	push bc
	ld l, a
	ld h, b
	call ResolveStoryAtlasState
	pop bc
	pop de
	and a
	jr z, .next_site
	push af
	ld hl, StoryAtlasStoryIcons
	ld b, 0
	add hl, bc
	ld c, [hl]
	pop af
	call DrawStoryAtlasLocalMarker
.next_site
	pop hl
	jr .site
.other_region
	pop af
	jr .site

.TerrainPals: db 0, 0, 1, 2, 1, 2, 2, 2
.Johto: db "Story Atlas / Johto@"
.Kanto: db "Story Atlas / Kanto@"
.Orange: db "Story Atlas / Orange@"
.Controls: db "◀▶ Region  SEL:Key@"
.Exit: db "B:Back@"

ClearStoryAtlasRows:
	push hl
	push bc
	ld a, ' '
	rst ByteFill
	pop bc
	pop hl
	ld de, wAttrmap - wTilemap
	add hl, de
	xor a
	rst ByteFill
	ret

UpdateStoryAtlas:
	jmp ApplyAttrAndTilemapInVBlank

DrawStoryAtlasMarker:
; A is the state, C the icon, E the landmark.
	push af
	call QuestMapGetRegion
	ld hl, wQuestMapRegion
	cp [hl]
	jr nz, .wrong_region
	pop af
DrawStoryAtlasLocalMarker:
	push de
	call StoryAtlasMarkerTile
	pop de
	farcall GetLandmarkCoords
	ld a, d
	sub 16
	ret c
	srl a
	srl a
	srl a
	cp 2
	ret c
	cp 17
	ret nc
	push bc
	hlcoord 0, 0
	ld bc, SCREEN_WIDTH
	rst AddNTimes
	ld a, e
	sub 8
	srl a
	srl a
	srl a
	cp SCREEN_WIDTH
	pop bc
	ret nc
	ld e, a
	ld d, 0
	add hl, de
	push hl
	ld de, wAttrmap - wTilemap
	add hl, de
	pop de
	bit 3, [hl]
	jr z, .write
; Tile IDs sort by priority: reward, active, available, complete.
; A higher ID within the same state breaks ties consistently.
	ld a, [de]
	and %11111110
	cp c
	jr c, .replace
	or 1
	ld [de], a
	ret
.replace
	inc c
.write
	ld [hl], b
	ld a, c
	ld [de], a
	ret
DrawStoryAtlasMarker.wrong_region:
	pop af
	ret

StoryAtlasMarkerTile:
; A = state, C = icon. Return B = attr and C = tile.
	cp ATLAS_DONE
	jr nz, .colored
	ld b, ATLAS_BANK1
	ld c, 0
	ret
.colored
	ld hl, .IconPals
	ld d, 0
	ld e, c
	add hl, de
	ld b, [hl]
	sub ATLAS_AVAILABLE
	ld d, a
	ld a, c
	add a
	add 2
	ld c, a
	ld a, d
	and a
	ret z
	ld a, c
	add ATLAS_ICON_STRIDE
	dec d
	jr z, .tile
	add ATLAS_ICON_STRIDE
.tile
	ld c, a
	ret
.IconPals:
	db ATLAS_BANK1 | 3, ATLAS_BANK1 | 3, ATLAS_BANK1 | 3
	db ATLAS_BANK1 | 4, ATLAS_BANK1 | 4
	db ATLAS_BANK1 | 5, ATLAS_BANK1 | 5
	db ATLAS_BANK1 | 6, ATLAS_BANK1 | 6, ATLAS_BANK1 | 6, ATLAS_BANK1 | 6, ATLAS_BANK1 | 6
	db ATLAS_BANK1 | 7, ATLAS_BANK1 | 7, ATLAS_BANK1 | 7
	assert @ - .IconPals == ATLAS_NUM_ICONS

DrawStoryAtlasKey:
	hlcoord 0, 0
	ld bc, SCREEN_AREA
	call ClearStoryAtlasRows
	hlcoord 3, 0
	ld de, .Title
	rst PlaceString
	hlcoord 0, 17
	ld de, .Back
	rst PlaceString
	ld hl, .KeyEntries
.entry
	ld a, [hli]
	cp -1
	jp z, UpdateStoryAtlas
	ld c, [hl]
	inc hl
	push af
	and $7f
	push hl
	call StoryAtlasMarkerTile
	pop hl
	pop af
	bit 7, a
	jr z, .unstacked
	inc c
.unstacked
	ld e, [hl]
	inc hl
	ld d, [hl]
	inc hl
	push hl ; caption
	ld h, d
	ld l, e
	ld [hl], c
	push hl ; icon position
	ld de, wAttrmap - wTilemap
	add hl, de
	ld [hl], b
	pop hl
	inc hl
	pop de
	push de
	rst PlaceString
	pop hl
.caption_end
	ld a, [hli]
	cp '@'
	jr nz, .caption_end
	jr .entry

.Title: db "Story Atlas Key@"
.Back: db "B:Map    START:Back@"

MACRO atlas_key
	db \1, \2
	dw wTilemap + \3 + SCREEN_WIDTH * \4
	db \5, "@"
ENDM

.KeyEntries:
	; Capped at eight visible pixels per map marker and nine text tiles per key.
	atlas_key ATLAS_AVAILABLE, ATLAS_FLAG,     0,  2, " Main"
	atlas_key ATLAS_AVAILABLE, ATLAS_FEATHER,  0,  3, " Awakening"
	atlas_key ATLAS_AVAILABLE, ATLAS_STAR,     0,  4, " Beasts"
	atlas_key ATLAS_AVAILABLE, ATLAS_LEAF,     0,  5, " Echoes"
	atlas_key ATLAS_AVAILABLE, ATLAS_RUNE,     0,  6, " Alph"
	atlas_key ATLAS_AVAILABLE, ATLAS_ROCKET,   0,  7, " Rocket"
	atlas_key ATLAS_AVAILABLE, ATLAS_DRAGON,   0,  8, " Dragon"
	atlas_key ATLAS_AVAILABLE, ATLAS_ALERT,    0,  9, " Local"
	atlas_key ATLAS_AVAILABLE, ATLAS_UNOWN,   11,  2, " Unown"
	atlas_key ATLAS_AVAILABLE, ATLAS_VOICE,   11,  3, " Forest"
	atlas_key ATLAS_AVAILABLE, ATLAS_PSYCHIC, 11,  4, " Psychic"
	atlas_key ATLAS_AVAILABLE, ATLAS_BEACON,  11,  5, " Beacons"
	atlas_key ATLAS_AVAILABLE, ATLAS_CROWN,   11,  6, " Orange"
	atlas_key ATLAS_AVAILABLE, ATLAS_TROPHY,  11,  7, " Cups"
	atlas_key ATLAS_AVAILABLE, ATLAS_FINALS,  11,  8, " Finals"
	atlas_key ATLAS_AVAILABLE, ATLAS_FLAG,     0, 11, " Available"
	atlas_key ATLAS_ACTIVE,    ATLAS_FLAG,     0, 12, " In progress"
	atlas_key ATLAS_DONE,      ATLAS_FLAG,     0, 13, " Completed"
	atlas_key ATLAS_REWARD,    ATLAS_FLAG,     0, 14, " Reward waiting"
	atlas_key ATLAS_AVAILABLE | ATLAS_KEY_STACK, ATLAS_FLAG, 0, 15, " More stories"
	db -1
PURGE atlas_key

; A site uses the state of its first matching row. A zero terminator hides it.
ResolveStoryAtlasState:
.state
	ld a, [hli]
	and a
	ret z
	push af
	ld b, [hl]
	inc hl
.condition
	ld a, b
	and a
	jr z, .matched
	ld e, [hl]
	inc hl
	ld d, [hl]
	inc hl
	push bc
	push hl
	call CheckStoryAtlasCondition
	pop hl
	pop bc
	dec b
	jr nz, .failed_or_next
	jr nc, .matched
	jr .reject
.failed_or_next
	jr nc, .condition
.skip
	inc hl
	inc hl
	dec b
	jr nz, .skip
.reject
	pop af
	jr .state
.matched
	pop af
	ret

CheckStoryAtlasCondition:
; Return carry if the condition fails. Bit 15 negates the check.
	push de
	ld a, d
	and $70
	res 7, d
	cp $10
	jr z, .adventure
	cp $20
	jr z, .visit
	cp $30
	jr z, .counter
	cp $40
	jr z, .cup
	ld b, CHECK_FLAG
	call EventFlagAction
	jr .negate
.adventure
	res 4, d
	ld b, CHECK_FLAG
	farcall AdventureFlagAction
	jr .negate
.visit
	res 5, d
	ld b, CHECK_FLAG
	ld hl, wVisitedSpawns
	call FlagAction
	jr .negate
.counter
	ld a, d
	and $f
	push af
	ld c, e
	farcall GetAdventureCounter
	ld c, a
	pop af
	cp c
	jr c, .true
	jr z, .true
	xor a
	jr .negate
.true
	or 1
	jr .negate
.cup
	ldh a, [hScriptVar]
	push af
	ld a, e
	ldh [hScriptVar], a
	farcall CupHasWin
	ldh a, [hScriptVar]
	ld c, a
	pop af
	ldh [hScriptVar], a
	ld a, c
	and a
.negate
	ld a, 0
	jr z, .result
	inc a
.result
	pop bc
	bit 7, b
	jr z, .truth
	xor 1
.truth
	cp 1
	ret

StoryAtlasPalettes:
	; Paper, water, and land, then two category inks on each of five palettes.
	RGB 31, 30, 26
	RGB 21, 19, 16
	RGB 14, 15, 15
	RGB 05, 08, 09
	RGB 29, 31, 30
	RGB 19, 25, 18
	RGB 11, 20, 24
	RGB 20, 27, 29
	RGB 27, 28, 21
	RGB 21, 26, 16
	RGB 12, 18, 13
	RGB 08, 13, 12
	RGB 31, 30, 24
	RGB 07, 08, 08
	RGB 23, 05, 07
	RGB 17, 12, 00
	RGB 31, 30, 24
	RGB 07, 08, 08
	RGB 01, 15, 06
	RGB 17, 08, 02
	RGB 31, 30, 24
	RGB 07, 08, 08
	RGB 14, 04, 17
	RGB 09, 08, 22
	RGB 31, 30, 24
	RGB 07, 08, 08
	RGB 01, 11, 22
	RGB 16, 06, 23
	RGB 31, 30, 24
	RGB 07, 08, 08
	RGB 21, 08, 00
	RGB 19, 10, 03
	assert @ - StoryAtlasPalettes == 8 palettes

StoryAtlasGFX:
	INCBIN "gfx/town_map/story_atlas.2bpp"
StoryAtlasGFXEnd:
	assert StoryAtlasGFXEnd - StoryAtlasGFX == (2 + 3 * ATLAS_ICON_STRIDE) tiles
	assert StoryAtlasGFXEnd - StoryAtlasGFX <= vBGMap2 - vTiles5

INCLUDE "data/events/story_atlas.asm"
