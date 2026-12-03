FadeToMenu::
	xor a
	assert NO_BG_MAP_TRANSFER == 0
	ldh [hBGMapMode], a
	call LoadStandardMenuHeader
	farcall FadeOutPalettes
	call ClearSprites
	; fallthrough
DisableSpriteUpdates::
	xor a
	ldh [hMapAnims], a
	ld [wSpriteUpdatesEnabled], a
	ld a, [wStateFlags]
	res SPRITE_UPDATES_DISABLED_F, a
	ld [wStateFlags], a
	ret

CloseSubmenu::
	farcall ClearSavedObjPals
	farcall DisableDynPalUpdates
	call ClearBGPalettes
	call ReloadTilesetAndPalettes
	call UpdateSprites
	call ExitMenu
	jr FinishExitMenu

ExitAllMenus::
	farcall ClearSavedObjPals
	farcall DisableDynPalUpdates
	call ClearBGPalettes
	call ExitMenu
	call ReloadTilesetAndPalettes
	call RestoreSprites
	call EnableSpriteUpdates
	call UpdateSprites
	call DisableSpriteUpdates
FinishExitMenu::
	ld a, CGB_MAPPALS
	call GetCGBLayout
	farcall LoadBlindingFlashPalette
	call ApplyAttrAndTilemapInVBlank
	farcall LoadWeatherPalNoApply
	farcall LoadWeatherGraphics
	farcall FadeInPalettes_EnableDynNoApply
	; fallthrough
EnableSpriteUpdates::
	ld a, TRUE
	ld [wSpriteUpdatesEnabled], a
	ldh [hMapAnims], a
	ld a, [wStateFlags]
	set SPRITE_UPDATES_DISABLED_F, a
	ld [wStateFlags], a
	ret

IF DEF(OBJ16)
OBJ16Recompose8::
; The overworld has just been drawn for 8x16 OBJs. Something is about to add 8x8 OAM entries (a sprite animation, a scene's
; own sprites), which cannot share a frame with 8x16 ones, so the map objects are drawn again now, as 8x8: _UpdateSprites sees
; the live animation or hOBJ16Force and commits 8x8. PushOAM is held back meanwhile (hOAMUpdate), so the old OAM is never
; shown with the new size or the new OAM with the old one. Preserves everything; does nothing when 8x16 is not showing.
	push af
	ldh a, [hOBJ16]
	and 2
	jr z, .done
	push bc
	push de
	push hl
	ldh a, [hOAMUpdate]
	push af
	ld a, 1
	ldh [hOAMUpdate], a
	farcall _UpdateSpritesNow ; (also while sprite updates are off: the objects' OAM is static then, and still 8x16)
	pop af
	ldh [hOAMUpdate], a
	pop hl
	pop de
	pop bc
.done
	pop af
	ret

OBJ16BeginDirect::
; Call before a scene draws 8x8 OAM entries of its own over the overworld; pair with OBJ16EndDirect.
	push af
	ldh a, [hOBJ16Force]
	inc a
	ldh [hOBJ16Force], a
	pop af
	jr OBJ16Recompose8

OBJ16EndDirect::
	push af
	ldh a, [hOBJ16Force]
	and a
	jr z, .done
	dec a
	ldh [hOBJ16Force], a
.done
	pop af
	ret
ENDC
