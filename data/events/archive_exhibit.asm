AlphArchiveExhibitFar:
	opentext
	writethistext
		text "Hale's Archive"
		line "exhibit is open."
		done
.Choose:
	loadmenu .Menu
	verticalmenu
	closewindow
	ifequalfwd 1, .Reading
	ifequalfwd 2, .Guide
	ifequalfwd 3, .Drawer
	endtext

.Reading:
	by_reading_showtext .MessageText, .PlaceText, .MemoryText
	opentext
	sjump .Choose
.Guide:
	writetext .GuideText
	promptbutton
	checkevent EVENT_WALL_OPENED_IN_KABUTO_CHAMBER
	iffalsefwd .HoOh
	writetext .KabutoText
	promptbutton
.HoOh:
	checkevent EVENT_WALL_OPENED_IN_HO_OH_CHAMBER
	iffalsefwd .Omanyte
	writetext .HoOhText
	promptbutton
.Omanyte:
	checkevent EVENT_WALL_OPENED_IN_OMANYTE_CHAMBER
	iffalsefwd .Aerodactyl
	writetext .OmanyteText
	promptbutton
.Aerodactyl:
	checkevent EVENT_WALL_OPENED_IN_AERODACTYL_CHAMBER
	iffalse .Choose
	writetext .AerodactylText
	promptbutton
	sjump .Choose
.Drawer:
	closetext
	reward_point REWARD_ARCHIVE
	end

.Menu:
	db MENU_BACKUP_TILES
	menu_coords 0, 0, 15, 10
	dw .Choices
	db 1
.Choices:
	db STATICMENU_CURSOR
	db 4
	db "Our reading@"
	db "Chamber guide@"
	db "Fossil drawer@"
	db "Leave@"

.MessageText:
	text "Your reading lives"
	line "on here: a message"
	cont "needs someone to"
	cont "carry it onward."
	done

.PlaceText:
	text "Your reading lives"
	line "on here: the road"
	cont "matters as much as"
	cont "the destination."
	done

.MemoryText:
	text "Your reading lives"
	line "on here: we keep"
	cont "a place alive by"
	cont "going back."
	done

.GuideText:
	text "The chamber walls"
	line "are worth a second"
	cont "look after each"
	cont "picture puzzle."
	para "Hale has marked"
	line "passages you've"
	cont "already opened."
	done

.KabutoText:
	text "Kabuto: revisit"
	line "the north ruins."
	done

.HoOhText:
	text "Ho-Oh: revisit"
	line "the middle ruins."
	done

.OmanyteText:
	text "Omanyte: revisit"
	line "the southwest end."
	done

.AerodactylText:
	text "Aerodactyl: try"
	line "the southeast end."
	done
