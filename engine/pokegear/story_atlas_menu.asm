ClearStoryAtlasSelection:
	xor a
	ld [wStoryAtlasPin], a
	ld [wStoryAtlasPin + 1], a
	ld [wStoryAtlasPinCount], a
	ret

LoadStoryAtlasPin:
	ld a, [wStoryAtlasPin]
	ld l, a
	ld a, [wStoryAtlasPin + 1]
	ld h, a
	and a
	ret

IsStoryAtlasPin:
; The atlas alone uses VRAM bank 1 for map cells.
	push hl
	push de
	ld de, wAttrmap - wTilemap
	add hl, de
	bit 3, [hl]
	pop de
	pop hl
	ret

RestoreStoryAtlasPin:
	call LoadStoryAtlasPin
	jr z, .first
	call IsStoryAtlasPin
	jr nz, SelectStoryAtlasPin
.first
	call ClearStoryAtlasSelection
	ld b, 1
	; fallthrough

MoveStoryAtlasPin:
; B = +1 or -1. Visit each visible pixel location in screen reading order.
	ld d, b
	call LoadStoryAtlasPin
	jr nz, .old_pin
	hlcoord SCREEN_WIDTH - 1, 16
	bit 7, d
	jr z, .search
	hlcoord 0, 2
	jr .search
.old_pin
	res 7, [hl]
.search
	ld bc, SCREEN_WIDTH * 15
.step
	bit 7, d
	jr nz, .up
	inc hl
	ld a, l
	cp LOW(wTilemap + SCREEN_WIDTH * 17)
	jr nz, .check
	ld a, h
	cp HIGH(wTilemap + SCREEN_WIDTH * 17)
	jr nz, .check
	hlcoord 0, 2
	jr .check
.up
	dec hl
	ld a, l
	cp LOW(wTilemap + SCREEN_WIDTH * 2 - 1)
	jr nz, .check
	ld a, h
	cp HIGH(wTilemap + SCREEN_WIDTH * 2 - 1)
	jr nz, .check
	hlcoord SCREEN_WIDTH - 1, 16
.check
	call IsStoryAtlasPin
	jr nz, SelectStoryAtlasPin
	dec bc
	ld a, b
	or c
	jr nz, .step
	jr ClearStoryAtlasSelection

SelectStoryAtlasPin:
	set 7, [hl]
	ld a, l
	ld [wStoryAtlasPin], a
	ld a, h
	ld [wStoryAtlasPin + 1], a
	xor a
	ld [wStoryAtlasPinCount], a
	inc a
	ld [wStoryAtlasCollecting], a
	jp VisitStoryAtlasPins

CollectStoryAtlasPin:
; B = state, C = story, E = landmark. Merge duplicates of the same story.
	push de
	call StoryAtlasMarkerCoords
	pop de
	ret c
	ld a, [wStoryAtlasPin]
	cp l
	ret nz
	ld a, [wStoryAtlasPin + 1]
	cp h
	ret nz
	ld a, [wStoryAtlasPinCount]
	and a
	jr nz, .encode
	ld a, e
	ld [wStoryAtlasPinLandmark], a
.encode
	ld a, b
	dec a
	rrca
	rrca
	or c
	ld e, a
	ld a, [wStoryAtlasPinCount]
	ld b, a
	ld hl, wStoryAtlasPinStories
	and a
	jr z, .append
.scan
	ld a, [hl]
	xor e
	and $3f
	jr z, .duplicate
	inc hl
	dec b
	jr nz, .scan
.append
	ld [hl], e
	ld hl, wStoryAtlasPinCount
	inc [hl]
	ret
.duplicate
	ld a, e
	cp [hl]
	ret c
	ld [hl], a
	ret

BrowseStoryAtlasFilters:
	ld a, [wStoryAtlasFilter]
	ld [wStoryAtlasMenuCursor], a
.draw
	call DrawStoryAtlasFilters
.input
	call DelayFrame
	call GetJoypad
	ldh a, [hJoyPressed]
	bit B_PAD_START, a
	jr nz, ExitStoryAtlasFromMenu
	bit B_PAD_A, a
	jr nz, .select
	and PAD_B | PAD_SELECT | PAD_UP | PAD_DOWN
	jr z, .input
	bit B_PAD_B, a
	jr nz, ReturnToStoryAtlas
	bit B_PAD_SELECT, a
	jr nz, ReturnToStoryAtlas
	ld b, ATLAS_FILTER_COUNT
	call MoveStoryAtlasMenuCursor
	jr .draw
.select
	ld a, [wStoryAtlasMenuCursor]
	cp ATLAS_FILTER_KEY
	jr z, .key
	ld hl, wStoryAtlasFilter
	cp [hl]
	jr z, .set
	push af
	call ClearStoryAtlasSelection
	pop af
.set
	ld [hl], a
	ld a, ATLAS_NO_FOCUS
	ld [wStoryAtlasFocus], a
	jr ReturnToStoryAtlas
.key
	call DrawStoryAtlasKey
.key_input
	call DelayFrame
	call GetJoypad
	ldh a, [hJoyPressed]
	bit B_PAD_START, a
	jr nz, ExitStoryAtlasFromMenu
	and PAD_B | PAD_SELECT
	jr z, .key_input
	jr .draw

ReturnToStoryAtlas:
	and a
	ret

ExitStoryAtlasFromMenu:
	scf
	ret

DrawStoryAtlasFilters:
	call ClearStoryAtlasPage
	hlcoord 0, 0
	ld de, .Title
	rst PlaceString
	hlcoord 0, 3
	ld c, 0
.row
	push hl
	push bc
	ld a, [wStoryAtlasFilter]
	cp c
	jr nz, .cursor
	inc hl
	ld [hl], '★'
	dec hl
.cursor
	call DrawStoryAtlasMenuCursor
	inc hl
	inc hl
	inc hl
	ld a, c
	push hl
	call StoryAtlasFilterName
	pop hl
	rst PlaceString
	pop bc
	pop hl
	ld de, SCREEN_WIDTH
	add hl, de
	inc c
	ld a, c
	cp ATLAS_FILTER_COUNT
	jr c, .row
	hlcoord 0, 15
	ld de, .Active
	rst PlaceString
	hlcoord 0, 17
	ld de, .Controls
	rst PlaceString
	jp UpdateStoryAtlas
	atlas_caption .Title, "Story Atlas Menu"
	atlas_caption .Active, "★ Current filter", SCREEN_WIDTH - 4
	atlas_caption .Controls, "▲▼ Pick A:OK B:Map"

StoryAtlasFilterName:
	ld e, a
	ld d, 0
	ld hl, .Names
	add hl, de
	add hl, de
	ld a, [hli]
	ld d, [hl]
	ld e, a
	ret
.Names:
	dw .All, .Main, .Legends, .Echoes, .Ruins, .Rocket
	dw .Local, .Movies, .Cups, .Key
	assert @ - .Names == 2 * ATLAS_FILTER_COUNT
	atlas_caption .All, "All stories", SCREEN_WIDTH - 3
	atlas_caption .Main, "Main story", SCREEN_WIDTH - 3
	atlas_caption .Legends, "Legendary tales", SCREEN_WIDTH - 3
	atlas_caption .Echoes, "Celebi echoes", SCREEN_WIDTH - 3
	atlas_caption .Ruins, "Ruins & Dragon", SCREEN_WIDTH - 3
	atlas_caption .Rocket, "Team Rocket", SCREEN_WIDTH - 3
	atlas_caption .Local, "Local adventures", SCREEN_WIDTH - 3
	atlas_caption .Movies, "Movie campaigns", SCREEN_WIDTH - 3
	atlas_caption .Cups, "Cups & leagues", SCREEN_WIDTH - 3
	atlas_caption .Key, "Icon & state key", SCREEN_WIDTH - 3

BrowseStoryAtlasPin:
	xor a
	ld [wStoryAtlasMenuCursor], a
	ld [wStoryAtlasMenuTop], a
.draw
	call DrawStoryAtlasPinList
.input
	call DelayFrame
	call GetJoypad
	ldh a, [hJoyPressed]
	bit B_PAD_START, a
	jp nz, ExitStoryAtlasFromMenu
	bit B_PAD_B, a
	jp nz, ReturnToStoryAtlas
	bit B_PAD_SELECT, a
	jr nz, .read
	bit B_PAD_A, a
	jr nz, .focus
	and PAD_UP | PAD_DOWN
	jr z, .input
	ld hl, wStoryAtlasPinCount
	ld b, [hl]
	call MoveStoryAtlasMenuCursor
	ld hl, wStoryAtlasMenuTop
	ld a, [wStoryAtlasMenuCursor]
	cp [hl]
	jr c, .scroll_up
	sub [hl]
	cp ATLAS_STORY_ROWS
	jr c, .draw
	ld a, [wStoryAtlasMenuCursor]
	sub ATLAS_STORY_ROWS - 1
.scroll_up
	ld [hl], a
	jr .draw
.focus
	ld a, [wStoryAtlasMenuCursor]
	call StoryAtlasPinListEntry
	and $3f
	ld [wStoryAtlasFocus], a
	jp ReturnToStoryAtlas
.read
	ld a, [wStoryAtlasMenuCursor]
	call StoryAtlasPinListEntry
	and $3f
	call BrowseStoryAtlasJournal
	ret c
	and a
	jp nz, ReturnToStoryAtlas
	jr .draw

MoveStoryAtlasMenuCursor:
; A = pressed direction and B = number of entries.
	ld hl, wStoryAtlasMenuCursor
MoveStoryAtlasListCursor:
	bit B_PAD_UP, a
	jr nz, .up
	inc [hl]
	ld a, [hl]
	cp b
	ret c
	ld [hl], 0
	ret
.up
	ld a, [hl]
	and a
	jr z, .wrap
	dec [hl]
	ret
.wrap
	dec b
	ld [hl], b
	ret

DrawStoryAtlasMenuCursor:
; HL points to the row, C = item index.
	ld a, [wStoryAtlasMenuCursor]
	cp c
	ret nz
	ld [hl], '▶'
	ret

StoryAtlasPinListEntry:
	ld e, a
	ld d, 0
	ld hl, wStoryAtlasPinStories
	add hl, de
	ld a, [hl]
	ret

DrawStoryAtlasPinList:
	call ClearStoryAtlasPage
	hlcoord 0, 0
	ld de, .Title
	rst PlaceString
	call DrawStoryAtlasPinName
	ld a, [wStoryAtlasMenuTop]
	ld c, a
	ld b, ATLAS_STORY_ROWS
	hlcoord 0, 4
.row
	ld a, [wStoryAtlasPinCount]
	cp c
	jr z, .footer
	push bc
	push hl
	ld a, c
	call StoryAtlasPinListEntry
	pop hl
	push hl
	call DrawStoryAtlasStoryRow
	pop hl
	pop bc
	ld de, 2 * SCREEN_WIDTH
	add hl, de
	inc c
	dec b
	jr nz, .row
.footer
	hlcoord 0, 16
	ld de, .Choose
	rst PlaceString
	hlcoord 0, 17
	ld de, .Controls
	rst PlaceString
	jp UpdateStoryAtlas
	atlas_caption .Title, "Stories at this pin"
	atlas_caption .Choose, "▲▼ Choose a story"
	atlas_caption .Controls, "A:Focus SEL:Read"

DrawStoryAtlasPinName:
	ld a, [wStoryAtlasPinLandmark]
	hlcoord 0, 1
PlaceStoryAtlasLandmarkName:
; A = landmark, HL = beginning of a screen row.
	ld e, a
	farcall GetLandmarkName
	ld de, wStringBuffer1
	ld b, SCREEN_WIDTH
.char
	ld a, [de]
	cp '@'
	ret z
	cp '¯'
	jr nz, .write
	ld a, ' '
.write
	ld [hli], a
	inc de
	dec b
	jr nz, .char
	ret

DrawStoryAtlasStoryRow:
; A is the packed state and identity, C = item index, HL = row.
	push af
	call DrawStoryAtlasMenuCursor
	pop af
	push hl
	ld c, a
	and $3f
	call StoryAtlasStoryInfo
	ld b, a
	ld a, c
	rlca
	rlca
	and 3
	inc a
	pop hl
	push hl
	push de
	push af
	push hl
	ld c, b
	call StoryAtlasMarkerTile
	pop hl
	inc hl
	inc hl
	ld [hl], c
	push hl
	ld de, wAttrmap - wTilemap
	add hl, de
	ld [hl], b
	pop hl
	inc hl
	inc hl
	pop af
	push hl
	call StoryAtlasStateName
	pop hl
	rst PlaceString
	pop de
	pop hl
	ld bc, SCREEN_WIDTH
	add hl, bc
	rst PlaceString
	ret

StoryAtlasStateName:
	dec a
	ld e, a
	ld d, 0
	ld hl, .Names
	add hl, de
	add hl, de
	ld a, [hli]
	ld d, [hl]
	ld e, a
	ret
.Names: dw .Done, .Available, .Active, .Reward
	atlas_caption .Done, "Completed", SCREEN_WIDTH - 4
	atlas_caption .Available, "Available", SCREEN_WIDTH - 4
	atlas_caption .Active, "In progress", SCREEN_WIDTH - 4
	atlas_caption .Reward, "Reward waiting", SCREEN_WIDTH - 4

ClearStoryAtlasPage:
	hlcoord 0, 0
	ld bc, SCREEN_AREA
	jp ClearStoryAtlasRows
