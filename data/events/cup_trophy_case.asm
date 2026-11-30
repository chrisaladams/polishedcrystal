MACRO check_cup_trophy
	if \1 == CUP_WHIRL
		checkevent EVENT_WON_WHIRL_CUP
	else
		setval \1
		callasm CupHasWin
	endc
ENDM

DEF CUP_WINNER_ORDER_PRICE EQU 4000
DEF CUP_WINNER_BRACE_PRICE EQU 3000

MACRO cup_trophy_order
; Purchase one copy at the existing item price after earning its trophy.
	advflagcheck \1
	iftrue_jumpopenedtext CupOrderFilledText
	getitemname \2, STRING_BUFFER_3
	writethistext
		text "Your winner order"
		line "is @"
		text_ram wStringBuffer3
		text "."
		para "Buy it for ¥{d:\3}?"
		done
	yesorno
	iffalse_endtext
	checkmoney YOUR_MONEY, \3
	ifequal HAVE_LESS, CupOrderCantPay
	verbosegiveitem \2, iffalse_endtext
	takemoney YOUR_MONEY, \3
	advflagset \1
	endtext
ENDM

CupEmptyTrophy:
	jumpthisopenedtext

	text "An empty stand."
	para "Win the tournament"
	line "to fill this spot."
	done

CupOrderFilledText:
	text "Your winner order"
	line "has been filled."
	done

CupOrderCantPay:
	jumpthisopenedtext

	text "You need a little"
	line "more money."
	done

CupTrophyCaseFar:
	opentext
	loadmenu .Menu
	verticalmenu
	closewindow
	ifequalfwd 1, .Rising
	ifequalfwd 2, .Kimono
	ifequal 3, .Rental
	ifequal 4, .Dragon
	ifequal 5, .Whirl
	ifequal 6, .World
	ifequal 7, .Orange
	endtext

.Menu:
	db MENU_BACKUP_TILES
	menu_coords 0, 0, 17, 14
	dw .Choices
	db 1
.Choices:
	db STATICMENU_CURSOR
	db 7
	db "Rising Star@"
	db "Kimono Cup@"
	db "Rental Cup@"
	db "Dragon Masters@"
	db "Whirl Cup@"
	db "World Finals@"
	db "Orange League@"

.Rising:
	check_cup_trophy CUP_RISING_STAR
	iffalse CupEmptyTrophy
	writethistext
		text "Rising Star Trophy"
		para "Three partners."
		line "One new champion."
		done
	promptbutton
	cup_trophy_order ADVF_CUP_ZOOM_LENS_BOUGHT, ZOOM_LENS, CUP_WINNER_ORDER_PRICE
.Kimono:
	check_cup_trophy CUP_KIMONO
	iffalse CupEmptyTrophy
	writethistext
		text "Kimono Cup Fan"
		para "A team in step,"
		line "under one banner."
		done
	promptbutton
	cup_trophy_order ADVF_CUP_WHITE_HERB_BOUGHT, WHITE_HERB, CUP_WINNER_ORDER_PRICE
.Rental:
	check_cup_trophy CUP_RENTAL
	iffalse CupEmptyTrophy
	writethistext
		text "Rental Cup Medal"
		para "A winning team"
		line "met on the day."
		done
	promptbutton
	cup_trophy_order ADVF_CUP_MACHO_BRACE_BOUGHT, MACHO_BRACE, CUP_WINNER_BRACE_PRICE
.Dragon:
	check_cup_trophy CUP_DRAGON
	iffalse CupEmptyTrophy
	writethistext
		text "Dragon Cup Crest"
		para "Awarded by the"
		line "Dragon Masters."
		done
	promptbutton
	cup_trophy_order ADVF_CUP_POWER_HERB_BOUGHT, POWER_HERB, CUP_WINNER_ORDER_PRICE
.Whirl:
	check_cup_trophy CUP_WHIRL
	iffalse CupEmptyTrophy
	writethistext
		text "Whirl Cup Shell"
		para "The tide carried"
		line "your team to gold."
		done
	promptbutton
	cup_trophy_order ADVF_CUP_EJECT_BUTTON_BOUGHT, EJECT_BUTTON, CUP_WINNER_ORDER_PRICE
.World:
	check_cup_trophy CUP_WORLD
	iffalse CupEmptyTrophy
	advflagcheck ADVF_WORLD_SOLO_WIN
	iftruefwd .Solo
	advflagcheck ADVF_WORLD_LINK_WIN
	iftruefwd .Link
	readmem wWorldLinkReceipt
	ifequalfwd WORLD_LINK_RECEIPT_MARK, .Link
	writethistext
		text "World Cup Trophy"
		para "Your old record"
		line "lists a victory."
		cont "Format unrecorded."
		done
	promptbutton
	sjumpfwd .WorldStock
.Solo:
	writethistext
		text "World Cup Trophy"
		para "Solo Champion"
		done
	promptbutton
	advflagcheck ADVF_WORLD_LINK_WIN
	iftruefwd .Link
	readmem wWorldLinkReceipt
	ifnotequal WORLD_LINK_RECEIPT_MARK, .WorldStock
.Link:
	writethistext
		text "World Cup Trophy"
		para "Linked Champion"
		done
	promptbutton
.WorldStock:
	cup_trophy_order ADVF_CUP_CLOAK_BOUGHT, COVERT_CLOAK, CUP_WINNER_ORDER_PRICE
.Orange:
	checkevent EVENT_BEAT_DRAKE
	iffalse CupEmptyTrophy
	writethistext
		text "Orange League"
		line "Winner's Trophy"
		para "The islands still"
		line "tell of your win."
		done
	promptbutton
	checkevent EVENT_WON_PALLET_INVITATIONAL
	iffalse_endtext
	jumpthisopenedtext

	text "Pallet"
	line "Invitational"
	cont "Champion"
	done
