DEF ATLAS_CHAPTER_ROWS EQU 6

BrowseStoryAtlasJournal:
; A = story ID. Carry exits the Atlas, otherwise A is nonzero to show the map.
	ld [wStoryAtlasJournalStory], a
	ld a, -1
	ld [wStoryAtlasJournalCursor], a
.draw
	call DrawStoryAtlasJournal
.input
	call DelayFrame
	call GetJoypad
	ldh a, [hJoyPressed]
	bit B_PAD_START, a
	jp nz, ExitStoryAtlasFromMenu
	bit B_PAD_B, a
	jr nz, .back
	bit B_PAD_A, a
	jr nz, .map
	and PAD_UP | PAD_DOWN
	jr z, .input
	ld hl, wStoryAtlasJournalCount
	ld b, [hl]
	ld a, b
	and a
	jr z, .input
	ldh a, [hJoyPressed]
	ld hl, wStoryAtlasJournalCursor
	call MoveStoryAtlasListCursor
	jr .draw
.map
	ld a, [wStoryAtlasJournalState]
	and a
	jr z, .input
	cp ATLAS_HISTORY
	jr z, .input
	ld a, [wStoryAtlasJournalLandmark]
	ld e, a
	call StoryAtlasMarkerCoords
	jr c, .input
	push hl
	ld a, [wStoryAtlasJournalLandmark]
	ld e, a
	call QuestMapGetRegion
	ld [wQuestMapRegion], a
	ld a, [wStoryAtlasJournalStory]
	ld [wStoryAtlasFocus], a
	call ClearStoryAtlasSelection
	pop hl
	ld a, l
	ld [wStoryAtlasPin], a
	ld a, h
	ld [wStoryAtlasPin + 1], a
	ld a, 1
	and a
	ret
.back
	xor a
	ret

DrawStoryAtlasJournal:
	call ClearStoryAtlasPage
	ld a, [wStoryAtlasJournalStory]
	call StoryAtlasStoryInfo
	hlcoord 0, 0
	rst PlaceString
	hlcoord 0, 1
	ld de, .Heading
	rst PlaceString
	xor a
	ld [wStoryAtlasJournalCount], a
	ld [wStoryAtlasJournalState], a
	call VisitStoryAtlasChapters
	ld a, [wStoryAtlasJournalCursor]
	cp -1
	jr nz, .details
	xor a
	ld [wStoryAtlasJournalCursor], a
	jr DrawStoryAtlasJournal
.details
	ld a, [wStoryAtlasJournalState]
	and a
	jr z, .history_footer
	cp ATLAS_HISTORY
	jr nz, .state_label
	ld a, ATLAS_DONE
.state_label
	call StoryAtlasStateName
	hlcoord 0, 10
	rst PlaceString
	ld a, [wStoryAtlasJournalLandmark]
	hlcoord 0, 11
	call PlaceStoryAtlasLandmarkName
	ld hl, wStoryAtlasJournalHint
	ld a, [hli]
	ld e, a
	ld d, [hl]
	or d
	jr nz, .hint
	ld de, .Recorded
.hint
	ld hl, wTextboxFlags
	ld a, [hl]
	push af
	res USE_BG_MAP_WIDTH_F, [hl]
	hlcoord 0, 13
	rst PlaceString
	pop af
	ld [wTextboxFlags], a
	ld a, [wStoryAtlasJournalState]
	cp ATLAS_HISTORY
	jr z, .history_footer
	ld de, .Controls
	jr .footer
.history_footer
	ld de, .HistoryControls
.footer
	hlcoord 0, 17
	rst PlaceString
	jp UpdateStoryAtlas
	atlas_caption .Heading, "Story log"
	atlas_caption .Recorded, "Chapter recorded."
	atlas_caption .Controls, "▲▼ A:Map B:Back"
	atlas_caption .HistoryControls, "▲▼ Chapter B:Back"

VisitStoryAtlasChapters:
	call StoryAtlasMainPin
	jr nc, .sites
	ld b, a
	ld a, [wStoryAtlasJournalStory]
	cp c
	jr nz, .sites
	push hl
	call QuestMapGetRegion
	call IsStoryAtlasKnownRegion
	pop hl
	jr nc, .sites
	ld a, b
	ld c, e
	ld d, h
	ld e, l
	ld hl, .MainTitle
	call DrawStoryAtlasChapterRow
.sites
	ld hl, StoryAtlasSites
.site
	ld a, [hli]
	cp -1
	ret z
	ld c, a
	ld a, [wStoryAtlasJournalStory]
	cp c
	jr nz, .skip
	ld e, [hl]
	inc hl
	push hl
	call QuestMapGetRegion
	call IsStoryAtlasKnownRegion
	pop hl
	jr nc, .skip_landmark
	ld a, [hli]
	ld b, [hl]
	inc hl
	ld c, [hl]
	inc hl
	ld d, [hl]
	inc hl
	push hl
	push de
	push bc
	ld l, a
	ld h, b
	call ResolveStoryAtlasState
	pop bc
	pop hl
	ld b, l
	ld l, c
	ld c, b
	and a
	call nz, DrawStoryAtlasChapterRow
	pop hl
	jr .site
.skip
	inc hl
.skip_landmark
	inc hl
	inc hl
	inc hl
	inc hl
	jr .site
	atlas_caption .MainTitle, "Current lead", SCREEN_WIDTH - 3

DrawStoryAtlasChapterRow:
; A = state, C = landmark, DE = hint (or zero), HL = chapter title.
	push hl
	push af
	ld hl, wStoryAtlasJournalCount
	ld b, [hl]
	inc [hl]
	ld a, [wStoryAtlasJournalCursor]
	cp -1
	jr nz, .compare
	ld a, [wStoryAtlasPinLandmark]
	cp c
	jr nz, .unselected
	ld a, b
	ld [wStoryAtlasJournalCursor], a
.compare
	cp b
	jr nz, .unselected
	ld a, c
	ld [wStoryAtlasJournalLandmark], a
	ld a, e
	ld [wStoryAtlasJournalHint], a
	ld a, d
	ld [wStoryAtlasJournalHint + 1], a
	pop af
	push af
	ld [wStoryAtlasJournalState], a
.unselected
	ld a, b
	hlcoord 0, 3
	ld bc, SCREEN_WIDTH
	rst AddNTimes
	ld a, [wStoryAtlasJournalCount]
	dec a
	ld b, a
	ld a, [wStoryAtlasJournalCursor]
	cp b
	jr nz, .icon
	ld [hl], '▶'
.icon
	inc hl
	pop af
	pop de
	push de
	push hl
	cp ATLAS_HISTORY
	jr nz, .badge
	ld a, ATLAS_DONE
.badge
	push af
	ld a, [wStoryAtlasJournalStory]
	call StoryAtlasStoryInfo
	ld c, a
	pop af
	call StoryAtlasMarkerTile
	pop hl
	ld [hl], c
	push hl
	ld de, wAttrmap - wTilemap
	add hl, de
	ld [hl], b
	pop hl
	inc hl
	inc hl
	pop de
	rst PlaceString
	ret
