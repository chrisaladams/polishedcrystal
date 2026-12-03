; Native-size ("large") overworld Pokemon (Link Edition).
;
; A large actor keeps its own proportions instead of the 16x16 follower frame.
; It takes a span of k adjacent object structs (k = 1-4, from its record in
; LargeSpeciesTable), so its tile pool is resident in the span's VRAM: standing
; tiles in the span's 12k standing tiles, walking tiles in its 12k walking tiles.
; Every direction and pose is resident at once, so a turn never rewrites VRAM.
; The pool is deduplicated under mirroring by utils/followers/anima/make_large.py,
; and the right-facing frames are the left ones mirrored at draw time.
;
; Spans never include struct 12 (SPRITE_BIG_GYARADOS, SPRITE_ALOLAN_EXEGGUTOR and
; SPRITE_SAILBOAT keep that struct's tiles) and never straddle the VRAM banks
; (structs 1-7 are bank 0, 8-12 bank 1). The head struct (lowest of the span) has
; LARGE_ACTOR in OBJECT_FLAGS2 and wLargeRec[head] says which record it plays;
; both are checked against the live struct, so a deleted actor frees its span.
;
; A large lead Pokemon's span is held back from everything else until its follower
; exists, so a wild one can never push the follower to its 16x16 sprite.

DEF LARGE_REC_SIZE EQU 8
rsreset
DEF LARGE_REC_SPECIES  rb 1
DEF LARGE_REC_FORMMAX  rb 1 ; highest form that has this art
DEF LARGE_REC_K        rb 1 ; object structs in the span
DEF LARGE_REC_MAXENTS  rb 1 ; OAM entries of its widest facing
DEF LARGE_REC_POOL     rb 1 ; tiles in the pool
DEF LARGE_REC_BANK     rb 1
DEF LARGE_REC_DATA     rw 1 ; dw gfx, then the six facing blocks (down, up, left; two frames each)

LargeRecordPtr:
; a = record index -> hl. Clobbers de.
	ld l, a
	ld h, 0
	add hl, hl
	add hl, hl
	add hl, hl
	ld de, LargeSpeciesTable
	add hl, de
	ret

FindLargeRecord::
; Species a, form e. Carry if it has native-size art: a = record index, hl = record.
; Clobbers bc, d.
	ld d, a
	ld hl, LargeSpeciesTable
	ld b, 0
.loop
	ld a, [hli]
	and a
	jr z, .none
	cp d
	jr nz, .next
	ld a, [hl] ; formmax
	cp e
	jr c, .next ; the form is above it
	dec hl
	ld a, b
	scf
	ret

.next
	ld a, LARGE_REC_SIZE - 1
	add l
	ld l, a
	adc h
	sub l
	ld h, a
	inc b
	jr .loop

.none
	and a
	ret

WildStructIsLarge::
; hl = an object struct. Carry if it is a large actor already, or a wild Pokemon whose species and form
; have a LargeSpeciesTable record (the same test AllocateObjectStruct makes). Clobbers everything.
	ld b, h
	ld c, l
	ld hl, OBJECT_FLAGS2
	add hl, bc
	bit LARGE_ACTOR_F, [hl]
	jr nz, .yes
	ld hl, OBJECT_MAP_OBJECT_INDEX
	add hl, bc
	ld a, [hl]
	sub FIRST_WILD_OBJECT
	cp NUM_WILD_MONS
	jr nc, .no
	ldh a, [hIsMapObject]
	push af
	xor a ; a live object, not a map object
	ldh [hIsMapObject], a
	farcall GetWildMonSpriteSpecies ; a = species, d = shininess, e = form
	call FindLargeRecord
	sbc a ; (carry kept in a)
	ld b, a
	pop af
	ldh [hIsMapObject], a
	ld a, b
	add a
	ret
.yes
	scf
	ret
.no
	and a
	ret

LeadIsLarge::
; Carry if the lead has native-size art and a follower should exist: a = record
; index. Clobbers bc, de, hl.
	ld a, [wFollowerPersonality + 1]
	and SPECIESFORM_MASK
	ld e, a
	ld a, [wFollowerSpecies]
	call FindLargeRecord
	ret nc
	push af
	farcall CanHaveFollower ; carry if there should be none now
	jr c, .no
	pop af
	scf
	ret

.no
	pop af
	and a
	ret

BuildLargeFree:
; wLargeFreeMask bit n = object struct n (1-12) can take an object: it is unassociated
; and no live large actor's span covers it. wLargeFollowerOut = the follower exists.
	push bc
	xor a
	ld [wLargeFollowerOut], a
	ld hl, wObjectStructs + OBJECT_LENGTH + OBJECT_MAP_OBJECT_INDEX
	ld bc, 0
	ld d, NUM_OBJECT_STRUCTS - 1
.free
	ld a, [hl]
	cp FOLLOWER_OBJECT
	jr nz, .not_follower
	ld a, TRUE
	ld [wLargeFollowerOut], a
	ld a, FOLLOWER_OBJECT
.not_follower
	inc a
	cp 1 ; carry: it was unassociated ($ff)
	rr b
	rr c
	ld a, OBJECT_LENGTH
	add l
	ld l, a
	jr nc, .same_page
	inc h
.same_page
	dec d
	jr nz, .free
rept 3
	srl b
	rr c
endr
	ld a, c
	ld [wLargeFreeMask], a
	ld a, b
	ld [wLargeFreeMask + 1], a
	; spans of live large actors
	ld hl, wObject1Struct + OBJECT_FLAGS2
	ld b, 1
.claim
	bit LARGE_ACTOR_F, [hl]
	jr z, .next
	push hl
	push bc
	ld a, b
	call HeadRecordPtr
	ld de, LARGE_REC_K
	add hl, de
	ld c, [hl]
	ld a, b
	call ClearSpanBits
	pop bc
	pop hl
.next
	ld de, OBJECT_LENGTH
	add hl, de
	inc b
	ld a, b
	cp LARGE_LAST_STRUCT + 1
	jr c, .claim
	pop bc ; (the caller's)
	ret

SpanBits:
; c = k -> a = the low k bits set. Clobbers d.
	ld d, c
	ld a, 1
.shift
	add a
	dec d
	jr nz, .shift
	dec a
	ret

ClearSpanBits:
; a = head, c = k: structs a to a + k - 1 can no longer take an object. Clobbers all.
	ld b, a
	call SpanBits
	ld e, a
	ld d, 0
.move
	sla e
	rl d
	dec b
	jr nz, .move
	ld hl, wLargeFreeMask
	ld a, e
	cpl
	and [hl]
	ld [hli], a
	ld a, d
	cpl
	and [hl]
	ld [hl], a
	ret

FindSpan:
; a = k. Carry if k adjacent structs are free, within one VRAM bank and not struct
; 12: a = the head, c = k. Searches from the top so ordinary objects keep the low
; structs. Uses wLargeFreeMask.
	ld c, a
	call SpanBits
	ld e, a
	ld a, LARGE_LAST_STRUCT + 1
	sub c
	ld b, a
.try
	ld a, b
	cp FIRST_VRAM1_OBJECT_STRUCT
	jr nc, .bank_ok
	add c
	cp FIRST_VRAM1_OBJECT_STRUCT + 1
	jr nc, .next ; would cross into bank 1
.bank_ok
	ld a, [wLargeFreeMask]
	ld l, a
	ld a, [wLargeFreeMask + 1]
	ld h, a
	ld d, b
.shift
	srl h
	rr l
	dec d
	jr nz, .shift
	ld a, l
	and e
	cp e
	jr nz, .next
	ld a, b
	scf
	ret

.next
	dec b
	jr nz, .try
	and a
	ret

ReserveLeadSpan:
; Hold back the span a large lead's follower will take, from everything but it.
	ld a, [wLargeFollowerOut]
	and a
	ret nz
	call LeadIsLarge
	ret nc
	call LargeRecordPtr
	ld de, LARGE_REC_K
	add hl, de
	ld a, [hl]
	call FindSpan
	ret nc
	jr ClearSpanBits

FirstFreeStruct:
; Carry if none, else a = the first struct (1-12) the mask allows.
	ld a, [wLargeFreeMask]
	ld l, a
	ld a, [wLargeFreeMask + 1]
	ld h, a
	srl h
	rr l
	ld b, 1
.loop
	bit 0, l
	jr nz, .got
	srl h
	rr l
	inc b
	ld a, b
	cp NUM_OBJECT_STRUCTS
	jr c, .loop
	scf
	ret

.got
	ld a, b
	and a
	ret

LargeOrdinaryRoom::
; Carry if an ordinary object could get a struct now.
	call BuildLargeFree
	call ReserveLeadSpan
	call FirstFreeStruct
	ccf
	ret

AllocateObjectStruct::
; Called by CopyObjectStruct with bc = the map object about to get a struct.
; Carry if there is none to give (a large Pokemon waits), else a = the struct.
; wLargePlan = LARGE_PLAN_LARGE when it is the head of a span for wLargeRecPending.
	xor a
	ld [wLargePlan], a
	ld [wLargeCacheKey], a ; a struct may now hold something else
	call BuildLargeFree
	ld hl, MAPOBJECT_SPRITE
	add hl, bc
	ld a, [hl]
	cp SPRITE_FOLLOWER_MON
	jr z, .follower
	cp SPRITE_WILD_MON
	jr z, .wild
.ordinary
	call ReserveLeadSpan
	jr FirstFreeStruct

.follower
	ld a, [wFollowerPersonality + 1]
	and SPECIESFORM_MASK
	ld e, a
	ld a, [wFollowerSpecies]
	call FindLargeRecord
	jr nc, .ordinary_plain
	ld [wLargeRecPending], a
	ld de, LARGE_REC_K
	add hl, de
	ld a, [hl]
	call FindSpan
	jr c, .claimed
.ordinary_plain
	; no span left: the follower uses its 16x16 sprite
	jr FirstFreeStruct

.wild
	ld a, TRUE
	ldh [hIsMapObject], a
	push bc
	farcall GetWildMonSpriteSpecies ; a = species, d = shininess, e = form
	pop bc
	call FindLargeRecord
	jr nc, .ordinary
	ld [wLargeRecPending], a
	call .WildSpan
	jr nc, .refuse
.claimed
	ld c, a
	ld a, LARGE_PLAN_LARGE
	ld [wLargePlan], a
	ld a, [wLargeRecPending]
	ld hl, wLargeRec
	ld e, c
	ld d, 0
	add hl, de
	ld [hl], a
	ld a, c
	and a ; (no carry)
	ret

.refuse
	scf
	ret

.WildSpan:
; Record wLargeRecPending (hl = record on entry from .wild only through the index).
; Carry if a span is free after the lead's, and the last frame left room for its body;
; a = the head.
	ld a, [wLargeRecPending]
	call LargeRecordPtr
	push hl
	call ReserveLeadSpan
	pop hl
	ld de, LARGE_REC_K
	add hl, de
	ld a, [hl]
	call FindSpan
	ret nc
	push af
	ld a, [wLargeRecPending]
	call LargeRecordPtr
	ld de, LARGE_REC_MAXENTS
	add hl, de
	ld a, [hl]
	add a
	add a
	ld d, a
	farcall LargeWildOAMRoom
	jr nc, .no_room
	pop af
	scf
	ret

.no_room
	pop af
	and a
	ret

LargeWildMayActivate::
; Species a (form e) of a dormant wild record: carry if it may come out now.
	call FindLargeRecord
	jr c, .large
	scf
	ret

.large
	ld [wLargeRecPending], a
	call BuildLargeFree
	call AllocateObjectStruct.WildSpan
	ret c
	and a
	ret

StructPtr:
; a = object struct index -> hl. Clobbers de.
	ld hl, wObjectStructs
	ld de, OBJECT_LENGTH
	and a
.loop
	ret z
	add hl, de
	dec a
	jr .loop

HeadRecordPtr:
; a = a large actor's head struct -> hl = its record. Clobbers de.
	ld hl, wLargeRec
	ld e, a
	ld d, 0
	add hl, de
	ld a, [hl]
	jp LargeRecordPtr

HeadEntries:
; b = a large actor's head struct. a = OAM entries of the facing it shows now, 0 when
; that is not a walking facing. Preserves bc.
	push bc
	ld a, b
	call StructPtr
	ld de, OBJECT_FACING
	add hl, de
	ld a, [hl]
	cp 16
	jr nc, .none
	push af
	ld a, b
	call HeadRecordPtr
	pop af
	call LargeFacingBlock
	call GetFarByte
	pop bc
	ret

.none
	xor a
	pop bc
	ret

IF DEF(OBJ16)
LargeEntries8x8::
; bc = a large actor's head object struct. a = the OAM entries its current facing needs with 8x8 OBJs (the facing
; InitSprites is about to draw), 16 when that is not known. Preserves bc, de (the caller's priority-table index is d)
; and clobbers hl.
	push bc
	push de
	ld h, b
	ld l, c
	ld a, l
	sub LOW(wObjectStructs)
	ld l, a
	ld a, h
	sbc HIGH(wObjectStructs)
	ld h, a
	ld b, 0
	ld de, OBJECT_LENGTH
.index
	ld a, h
	or l
	jr z, .got
	ld a, l
	sub e
	ld l, a
	ld a, h
	sbc d
	ld h, a
	inc b
	jr .index
.got
	ldh a, [hOBJ16Work]
	push af
	and $fe ; (the 8x8 set of blocks, whichever way the frame ends up)
	ldh [hOBJ16Work], a
	call HeadEntries
	ld c, a
	pop af
	ldh [hOBJ16Work], a
	ld a, c
	and a
	jr nz, .done
	ld a, 16
.done
	pop de
	pop bc
	ret

ENDC
LargeReserveBytes::
; a = OAM bytes to keep for what the large actors out now (and a large lead that is due)
; may still draw beyond their current facing; saturates at 255. wLargeMaxSum = what they
; may draw in all. Cheap when nothing large is out and the lead is not large.
	xor a
	ld [wLargeTmp], a
	ld [wLargeMaxSum], a
	ld hl, wObject1Struct + OBJECT_FLAGS2
	ld b, 1
.loop
	bit LARGE_ACTOR_F, [hl]
	jr z, .next
	push hl
	push bc
	call HeadEntries
	ld c, a
	ld a, b
	call HeadRecordPtr
	ld de, LARGE_REC_MAXENTS
	add hl, de
	ld a, [hl]
	push af
	add a
	add a
	ld hl, wLargeMaxSum
	call LargeAddTo
	pop af
	sub c
	jr nc, .positive
	xor a
.positive
	add a
	add a
	ld hl, wLargeTmp
	call LargeAddTo
	pop bc
	pop hl
.next
	ld de, OBJECT_LENGTH
	add hl, de
	inc b
	ld a, b
	cp LARGE_LAST_STRUCT + 1
	jr c, .loop
	call LeadIsLarge
	jr nc, .done
	call FollowerOut
	jr c, .done
	call LargeRecordPtr
	ld de, LARGE_REC_MAXENTS
	add hl, de
	ld a, [hl]
	add a
	add a
	push af
	ld hl, wLargeMaxSum
	call LargeAddTo
	pop af
	ld hl, wLargeTmp
	call LargeAddTo
.done
	ld a, [wLargeTmp]
	ret

FollowerOut:
; Carry if the follower has an object struct.
	ld hl, wObjectStructs + OBJECT_LENGTH + OBJECT_MAP_OBJECT_INDEX
	ld de, OBJECT_LENGTH
	ld b, NUM_OBJECT_STRUCTS - 1
.loop
	ld a, [hl]
	cp FOLLOWER_OBJECT
	jr z, .yes
	add hl, de
	dec b
	jr nz, .loop
	and a
	ret

.yes
	scf
	ret

LargeAddTo:
; hl = a byte, a = amount to add to it, saturating at 255
	add [hl]
	jr nc, .ok
	ld a, $ff
.ok
	ld [hl], a
	ret

LargeFacingBlock:
; hl = record, a = facing (0-15). Out: a = bank, hl = the facing's entry block,
; d = 1 when the frame is drawn mirrored (right). Clobbers bc, e.
	ld e, a
	srl a
	srl a
	ld d, 0
	cp 3
	jr nz, .dir_ok
	inc d
	ld a, 2 ; right is left, mirrored
.dir_ok
	add a
	ld c, a
	ld a, e
	and 1
	add c
	add a
	add 2 ; past the gfx pointer
IF DEF(OBJ16)
	ld c, a
	ldh a, [hOBJ16Work]
	rra
	ld a, c
	jr nc, .block8
	add 2 * 6 ; this frame is drawn with 8x16 OBJs: the species' second set of six blocks
.block8
ENDC
	ld c, a
	ld b, 0
	ld a, LARGE_REC_BANK
	add l
	ld l, a
	adc h
	sub l
	ld h, a
	ld e, [hl]
	inc hl
	ld a, [hli]
	ld h, [hl]
	ld l, a
	add hl, bc
	ld a, e
	push de
	call GetFarWord ; hl = the facing's block
	pop de
	ld a, e
	ret

LargeLoadFacing::
; In: bc = a large actor's object struct, a = its facing (0-15). Copies the facing's
; OAM entries into wLargeFacingBuf (count, then y/x/attr/tile; right is the left ones
; mirrored). Out: a = the entry count, hl = the first entry. The buffer is in WRAM
; bank BANK(wLargeFacingBuf), which InitSprite maps while it writes the OAM.
	push af
	ld a, c
	sub LOW(wObjectStructs)
	ld l, a
	ld a, b
	sbc HIGH(wObjectStructs)
	ld h, a
	ld d, 0
.div
	ld a, l
	sub OBJECT_LENGTH
	ld l, a
	ld a, h
	sbc 0
	ld h, a
	jr c, .index
	inc d
	jr .div
.index
	pop af
	ld e, a
	ld a, d
	swap a
	or e ; the head and facing the buffer would hold
	ld hl, wLargeCacheKey
	cp [hl]
	jr z, .cached
	ld [hl], a
	push de
	ld a, d
	call HeadRecordPtr
	pop de
	ld a, e
	call LargeFacingBlock ; a = bank, hl = block, d = mirror
	push de
	ld e, a
	push hl
	call GetFarByte ; a = entries
	ld [wLargeTmp], a
	add a
	add a
	inc a
	ld c, a
	ld b, 0
	pop hl
	ld a, e
	ld de, wLargeFacingBuf
	call .FarCopy
	pop de
	ld a, d
	and a
	call nz, .Mirror
	ld a, [wLargeTmp]
	ld [wLargeCacheCount], a
	ld hl, wLargeFacingBuf + 1
	ret

.cached
	ld a, [wLargeCacheCount]
	ld hl, wLargeFacingBuf + 1
	ret

.FarCopy:
; Copy bc bytes from a:hl to de, with the facing buffer's WRAM bank mapped. (FarCopyBytes
; is in ROM0, so it can switch the ROM bank under this code.)
	push af
	ld a, BANK(wLargeFacingBuf)
	ldh [rWBK], a
	pop af
	call FarCopyBytes
	ld a, 1
	ldh [rWBK], a
	ret

.Mirror:
	ld a, [wLargeTmp]
	and a
	ret z
	ld b, a
	ld a, BANK(wLargeFacingBuf)
	call StackCallInWRAMBankA
	ld hl, wLargeFacingBuf + 1
.mirror
	inc hl ; y
	ld a, 8
	sub [hl]
	ld [hli], a
	ld a, [hl]
	xor OAM_XFLIP
	ld [hli], a
	inc hl ; tile
	dec b
	jr nz, .mirror
	ret

LargeLoadWanted::
; Carry if the sprite GetUsedSprite is loading is the head of a large actor;
; wLargeLoadRec = its record.
	ldh a, [hObjectStructIndexBuffer]
	ld c, a
	ld a, [wLargePlan]
	cp LARGE_PLAN_LARGE
	ld a, [wLargeRecPending]
	jr z, .yes
	ld a, c
	cp 1
	jr c, .no
	cp LARGE_LAST_STRUCT + 1
	jr nc, .no
	call StructPtr
	ld de, OBJECT_FLAGS2
	add hl, de
	bit LARGE_ACTOR_F, [hl]
	jr z, .no
	ld hl, wLargeRec
	ld e, c
	ld d, 0
	add hl, de
	ld a, [hl]
.yes
	ld [wLargeLoadRec], a
	scf
	ret

.no
	and a
	ret

LoadLargeActorGFX::
; Put the pool (standing tiles first, the rest in the walking tiles) in VRAM where the
; head struct's span keeps them. Request2bpp finishes before it returns, so the
; object is drawn with all of its tiles. Returns carry.
	ld a, [wLargeLoadRec]
	call LargeRecordPtr
	push hl
	ld de, LARGE_REC_BANK
	add hl, de
	ld a, [hli]
	ld c, a
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ld a, c
	call GetFarWord ; hl = the compressed pool
	ld b, c
	call .Build
	pop hl
	ld de, LARGE_REC_K
	add hl, de
	ld a, [hli]
	ld c, a ; k
	inc hl
	ld b, [hl] ; pool
	ld a, c
	add a
	add c
	add a
	add a ; 12 k standing tiles
	cp b
	jr c, .split
	ld a, b
.split
	ld [wLargeStandN], a
	ld c, a
	ld a, b
	sub c
	ld [wLargeWalkN], a
	ldh a, [hObjectStructIndexBuffer]
	ld b, 0 ; VRAM bank
	ld c, 128 ; walking tiles start
	cp FIRST_VRAM1_OBJECT_STRUCT
	jr c, .bank0
	sub FIRST_VRAM1_OBJECT_STRUCT
	inc b
	ld c, 64
.bank0
	add a
	add a ; 4 x
	ld d, a
	add a ; 8 x
	add d ; 12 x: the first tile of the head struct
	ld [wLargeStandTile], a
	ld a, b
	ld [wLargeVBK], a
	ld a, c
	ld [wLargeWalkOfs], a
	; standing part
	ld a, [wLargeStandTile]
	call .Times16
	ld de, vTiles0
	add hl, de
	ld de, wDecompressScratch
	ld a, [wLargeStandN]
	ld c, a
	call .ToVram
	; walking part
	ld a, [wLargeWalkN]
	and a
	jr z, .done
	ld c, a
	ld a, [wLargeStandTile]
	ld hl, wLargeWalkOfs
	add [hl]
	call .Times16
	ld de, vTiles0
	add hl, de
	push hl
	ld a, [wLargeStandN]
	call .Times16
	ld de, wDecompressScratch
	add hl, de
	ld d, h
	ld e, l
	pop hl
	call .ToVram
.done
	scf
	ret

.Build:
; hl = the compressed pool in bank b. (What follows runs in the scratch's WRAM bank.)
	call RunFunctionInWRA6
	ld a, b
	ld de, wDecompressScratch
	jmp FarDecompressToDE

.Times16:
	swap a
	ld l, a
	and $f
	ld h, a
	xor l
	ld l, a
	ret

.ToVram:
	ldh a, [rVBK]
	push af
	ld a, [wLargeVBK]
	ldh [rVBK], a
	call Request2bppInWRA6
	pop af
	ldh [rVBK], a
	ret

IF DEF(LARGE_FOLLOWERS)
	INCLUDE "data/sprites/large_private.asm"
ELSE
LargeSpeciesTable::
	db 0 ; no native-size art in this build
ENDC
