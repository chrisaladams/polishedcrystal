; Append identities here to retain their ordinals. Each identity may have
; more than one site; the first matching rule at each site determines its pin.
	const_def
MACRO atlas_story
	const ATLAS_ID_\1
	DEF ATLAS_CHAPTERS_\1 = 0
	if ATLAS_ID_\1 <= 1 ; an additional Field Book lead for Johto or Kanto
		REDEF ATLAS_CHAPTERS_\1 = 1
	endc
	db \2
	dw .\1
ENDM
StoryAtlasStories:
	atlas_story JOHTO, ATLAS_FLAG
	atlas_story KANTO, ATLAS_FLAG
	atlas_story AWAKENING, ATLAS_FEATHER
	atlas_story VIGIL, ATLAS_FEATHER
	atlas_story ENTEI, ATLAS_STAR
	atlas_story RAIKOU, ATLAS_STAR
	atlas_story SUICUNE, ATLAS_STAR
	atlas_story CHARCOAL_SEASONS, ATLAS_LEAF
	atlas_story FIRE_NIGHT, ATLAS_LEAF
	atlas_story WELL_BEFORE_WELL, ATLAS_LEAF
	atlas_story FIRST_SCALE, ATLAS_LEAF
	atlas_story ALPH, ATLAS_RUNE
	atlas_story STATION, ATLAS_ROCKET
	atlas_story OUTLET, ATLAS_ROCKET
	atlas_story DRAGON_LEGACY, ATLAS_DRAGON
	atlas_story BELLS, ATLAS_ALERT
	atlas_story KURT, ATLAS_ALERT
	atlas_story LOST_AND_FOUND, ATLAS_ALERT
	atlas_story THEATRE, ATLAS_ALERT
	atlas_story BOTTLES, ATLAS_ALERT
	atlas_story PARK, ATLAS_ALERT
	atlas_story WRECK, ATLAS_ALERT
	atlas_story MORTAR, ATLAS_ALERT
	atlas_story TIDE_RUN, ATLAS_STAR
	atlas_story SPELL_OF_THE_UNOWN, ATLAS_UNOWN
	atlas_story VOICE_OF_THE_FOREST, ATLAS_VOICE
	atlas_story MEWTWO_STRIKES_BACK, ATLAS_PSYCHIC
	atlas_story POWER_OF_ONE, ATLAS_BEACON
	atlas_story ORANGE_LEAGUE, ATLAS_CROWN
	atlas_story RISING_STAR, ATLAS_TROPHY
	atlas_story RENTAL, ATLAS_TROPHY
	atlas_story KIMONO, ATLAS_TROPHY
	atlas_story DRAGON_CUP, ATLAS_TROPHY
	atlas_story WHIRL_CUP, ATLAS_TROPHY
	atlas_story WORLD, ATLAS_TROPHY
	atlas_story PALLET_INVITATIONAL, ATLAS_FINALS
	atlas_story RADIO_TOWER, ATLAS_ROCKET
DEF ATLAS_NUM_STORIES EQU const_value
	assert @ - StoryAtlasStories == 3 * ATLAS_NUM_STORIES
PURGE atlas_story

	atlas_caption .JOHTO, "Johto League"
	atlas_caption .KANTO, "Kanto & Mt.Silver"
	atlas_caption .AWAKENING, "Awakening of Johto"
	atlas_caption .VIGIL, "Bell Tower Vigil"
	atlas_caption .ENTEI, "Entei"
	atlas_caption .RAIKOU, "Raikou"
	atlas_caption .SUICUNE, "Suicune"
	atlas_caption .CHARCOAL_SEASONS, "Charcoal Seasons"
	atlas_caption .FIRE_NIGHT, "Fire Night"
	atlas_caption .WELL_BEFORE_WELL, "Well Before the Well"
	atlas_caption .FIRST_SCALE, "First Scale"
	atlas_caption .ALPH, "Secrets of Alph"
	atlas_caption .STATION, "Rocket Research Lab"
	atlas_caption .OUTLET, "Lake of Rage Rescue"
	atlas_caption .DRAGON_LEGACY, "Dragon Legacy"
	atlas_caption .BELLS, "Sprout Tower Bells"
	atlas_caption .KURT, "Kurt's Kiln"
	atlas_caption .LOST_AND_FOUND, "Lost and Found"
	atlas_caption .THEATRE, "Dance Theatre"
	atlas_caption .BOTTLES, "Cherrygrove Bottles"
	atlas_caption .PARK, "Park Cartographer"
	atlas_caption .WRECK, "Olivine Wreck"
	atlas_caption .MORTAR, "Mt.Mortar Training"
	atlas_caption .TIDE_RUN, "Whirl Tide Run"
	atlas_caption .SPELL_OF_THE_UNOWN, "Spell of the Unown"
	atlas_caption .VOICE_OF_THE_FOREST, "Voice of the Forest"
	atlas_caption .MEWTWO_STRIKES_BACK, "Mewtwo Strikes Back"
	atlas_caption .POWER_OF_ONE, "The Power of One"
	atlas_caption .ORANGE_LEAGUE, "Orange League"
	atlas_caption .RISING_STAR, "Rising Star Cup"
	atlas_caption .RENTAL, "Rental Cup"
	atlas_caption .KIMONO, "Kimono Cup"
	atlas_caption .DRAGON_CUP, "Dragon Masters Cup"
	atlas_caption .WHIRL_CUP, "Whirl Cup"
	atlas_caption .WORLD, "World Championship"
	atlas_caption .PALLET_INVITATIONAL, "Pallet Invitational"
	atlas_caption .RADIO_TOWER, "Radio Tower"

MACRO atlas_site
	assert \2 > SPECIAL_MAP && \2 < NUM_LANDMARKS
	db ATLAS_ID_\1, \2
	dw \3, \3Title
	REDEF ATLAS_CHAPTERS_\1 = ATLAS_CHAPTERS_\1 + 1
	assert ATLAS_CHAPTERS_\1 <= ATLAS_CHAPTER_ROWS
ENDM

StoryAtlasSites:
	atlas_site JOHTO, INDIGO_PLATEAU, .Johto
	atlas_site KANTO, SILVER_CAVE, .Kanto
	atlas_site AWAKENING, NEW_BARK_TOWN, .Elm
	atlas_site VIGIL, TIN_TOWER, .Vigil
	atlas_site ENTEI, BURNED_TOWER, .Entei
	atlas_site RAIKOU, BURNED_TOWER, .Raikou
	atlas_site SUICUNE, LAKE_OF_RAGE, .Suicune
	atlas_site CHARCOAL_SEASONS, ILEX_FOREST, .Charcoal
	atlas_site FIRE_NIGHT, BURNED_TOWER, .Fire
	atlas_site WELL_BEFORE_WELL, SLOWPOKE_WELL, .Well
	atlas_site FIRST_SCALE, DRAGONS_DEN, .Scale
	atlas_site ALPH, RUINS_OF_ALPH, .Alph
	atlas_site STATION, LAKE_OF_RAGE, .Station
	atlas_site OUTLET, LAKE_OF_RAGE, .Outlet
	atlas_site DRAGON_LEGACY, DRAGONS_DEN, .Legacy
	atlas_site BELLS, SPROUT_TOWER, .Bells
	atlas_site KURT, AZALEA_TOWN, .Kurt
	atlas_site LOST_AND_FOUND, GOLDENROD_CITY, .Lost
	atlas_site THEATRE, ECRUTEAK_CITY, .Theatre
	atlas_site BOTTLES, CHERRYGROVE_CITY, .Bottles
	atlas_site PARK, NATIONAL_PARK, .Park
	atlas_site WRECK, OLIVINE_CITY, .Wreck
	atlas_site MORTAR, MT_MORTAR, .Mortar
	atlas_site TIDE_RUN, WHIRL_ISLANDS, .Tide
	atlas_site SPELL_OF_THE_UNOWN, RUINS_OF_ALPH, .Unown
	atlas_site VOICE_OF_THE_FOREST, ILEX_FOREST, .Marauder
	atlas_site VOICE_OF_THE_FOREST, PALLET_TOWN, .Sammy
	atlas_site MEWTWO_STRIKES_BACK, CINNABAR_ISLAND, .Mansion
	atlas_site MEWTWO_STRIKES_BACK, CERULEAN_CAVE, .Echo
	atlas_site POWER_OF_ONE, SHAMOUTI_ISLAND, .Keeper
	atlas_site POWER_OF_ONE, FIRE_ISLAND, .FireBeacon
	atlas_site POWER_OF_ONE, ICE_ISLAND, .IceBeacon
	atlas_site POWER_OF_ONE, LIGHTNING_ISLAND, .LightningBeacon
	atlas_site POWER_OF_ONE, SHRINE_RUINS, .Shrine
	atlas_site ORANGE_LEAGUE, SHAMOUTI_ISLAND, .Orange
	atlas_site ORANGE_LEAGUE, WARM_BEACH, .Cissy
	atlas_site ORANGE_LEAGUE, ROCKY_BEACH, .Danny
	atlas_site ORANGE_LEAGUE, BEAUTIFUL_BEACH, .Rudy
	atlas_site ORANGE_LEAGUE, VALENCIA_ISLAND, .Luana
	atlas_site RISING_STAR, NATIONAL_PARK, .Rising
	atlas_site RENTAL, GOLDENROD_CITY, .Rental
	atlas_site KIMONO, ECRUTEAK_CITY, .Kimono
	atlas_site DRAGON_CUP, BLACKTHORN_CITY, .DragonCup
	atlas_site WHIRL_CUP, OLIVINE_CITY, .WhirlCup
	atlas_site WORLD, INDIGO_PLATEAU, .World
	atlas_site PALLET_INVITATIONAL, PALLET_TOWN, .Pallet
	atlas_site RADIO_TOWER, GOLDENROD_CITY, .RadioTower
	db -1
PURGE atlas_site

; Conditions are event bits by default. Explicit prefixes select another
; existing source. A leading ATLAS_NOT negates any condition.
DEF ATLAS_ADV EQUS "$1000 +"
DEF ATLAS_VISIT EQUS "$2000 +"
DEF ATLAS_COUNT EQUS "$3000 +"
DEF ATLAS_CUP EQUS "$4000 +"
DEF ATLAS_NOT EQUS "$8000 +"
	assert NUM_EVENTS <= $1000
	assert NUM_ADV_FLAGS <= $1000

MACRO atlas_when
; State, next-step text pointer (or zero), then the gate conditions.
	db \1, _NARG - 2
	dw \2
	shift
	shift
	rept _NARG
		dw \1
		shift
	endr
ENDM

MACRO atlas_hint
\1:
	assert _NARG >= 2 && _NARG <= 4
	assert STRLEN(\2) <= SCREEN_WIDTH
	db \2
	shift
	shift
	rept _NARG
		assert STRLEN(\1) <= SCREEN_WIDTH
		db "<LNBRK>", \1
		shift
	endr
	db "@"
ENDM

.Johto:
	atlas_when ATLAS_DONE, 0, EVENT_BEAT_ELITE_FOUR
	db 0

.Kanto:
	atlas_when ATLAS_DONE, 0, EVENT_GOT_MYSTICTICKET_FROM_RED
	db 0

.Elm:
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_NOTE_AWAKENING
	atlas_when ATLAS_ACTIVE, .ElmActiveHint, ATLAS_ADV ADVF_VIGIL_DONE
	atlas_when ATLAS_ACTIVE, .ElmResearchHint, ATLAS_ADV ADVF_NOTE_JOURNAL
	atlas_when ATLAS_AVAILABLE, .ElmAvailableHint, ATLAS_ADV ADVF_NOTE_FIRST_LIGHT
	db 0

.Vigil:
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_VIGIL_DONE
	atlas_when ATLAS_AVAILABLE, .VigilAvailableHint, ATLAS_ADV ADVF_FEATHER_RAIN
	db 0

.Entei:
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_EMBER_DONE
	atlas_when ATLAS_ACTIVE, .EnteiActiveHint, ATLAS_ADV ADVF_EMBER_H1
	atlas_when ATLAS_AVAILABLE, .EnteiAvailableHint, ATLAS_ADV ADVF_EMBER_SEEN
	db 0

.Raikou:
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_STORM_DONE
	atlas_when ATLAS_ACTIVE, .RaikouActiveHint, ATLAS_ADV ADVF_STORM_1
	atlas_when ATLAS_AVAILABLE, .RaikouAvailableHint, ATLAS_ADV ADVF_STORM_SEEN
	db 0

.Suicune:
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_COVE_DONE
	atlas_when ATLAS_ACTIVE, .SuicuneActiveHint, ATLAS_ADV ADVF_EUSINE_ASKED
	atlas_when ATLAS_AVAILABLE, .SuicuneActiveHint, ATLAS_ADV ADVF_COVE_SEEN
	db 0

.Charcoal:
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_ECHO1_PRESENT
	atlas_when ATLAS_ACTIVE, .CharcoalActiveHint, ATLAS_ADV ADVF_ECHO1_KEEPER
	atlas_when ATLAS_AVAILABLE, .CharcoalAvailableHint, ATLAS_ADV ADVF_ECHO1_ENTERED
	db 0

.Fire:
	atlas_when ATLAS_REWARD, .FireRewardHint, ATLAS_ADV ADVF_ECHO2_PRESENT, ATLAS_NOT ATLAS_ADV ADVF_FIRE_KEEPSAKE_CLAIMED
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_ECHO2_PRESENT
	atlas_when ATLAS_ACTIVE, .FireActiveHint, ATLAS_ADV ADVF_ECHO2_SAGE
	atlas_when ATLAS_AVAILABLE, .FireAvailableHint, ATLAS_ADV ADVF_ECHO2_ENTERED
	db 0

.Well:
	atlas_when ATLAS_REWARD, .WellRewardHint, ATLAS_ADV ADVF_ECHO3_PRESENT, ATLAS_NOT ATLAS_ADV ADVF_WELL_SLOWPOKE_CLAIMED
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_ECHO3_PRESENT
	atlas_when ATLAS_ACTIVE, .WellActiveHint, ATLAS_ADV ADVF_ECHO3_KEEPER
	atlas_when ATLAS_AVAILABLE, .WellAvailableHint, ATLAS_ADV ADVF_ECHO3_ENTERED
	db 0

.Scale:
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_ECHO4_PRESENT
	atlas_when ATLAS_ACTIVE, .ScaleActiveHint, ATLAS_ADV ADVF_ECHO4_ELDER
	atlas_when ATLAS_AVAILABLE, .ScaleAvailableHint, ATLAS_ADV ADVF_ECHO4_ENTERED
	db 0

.Alph:
	atlas_when ATLAS_REWARD, .AlphRewardHint, ATLAS_ADV ADVF_ARCHIVE_DONE, ATLAS_NOT ATLAS_ADV ADVF_ARCHIVE_FOSSIL_CLAIMED
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_ARCHIVE_DONE
	atlas_when ATLAS_ACTIVE, .AlphQuestionsHint, ATLAS_ADV ADVF_GLYPH_SEEN, ATLAS_ADV ADVF_TABLE_SOLVED
	atlas_when ATLAS_ACTIVE, .AlphAnnexHint, ATLAS_ADV ADVF_GLYPH_SEEN, ATLAS_ADV ADVF_ALPH_INTERP
	atlas_when ATLAS_ACTIVE, .AlphGlyphHint, ATLAS_ADV ADVF_GLYPH_SEEN
	atlas_when ATLAS_AVAILABLE, .AlphAvailableHint, ATLAS_ADV ADVF_HALE_MET
	db 0

.Station:
	atlas_when ATLAS_REWARD, .StationRewardHint, ATLAS_ADV ADVF_SIGNAL_OFF, ATLAS_ADV ADVF_LANCE_STATION, ATLAS_NOT ATLAS_ADV ADVF_STATION_GRIMER_CLAIMED
	atlas_when ATLAS_DONE, .StationDoneHint, ATLAS_ADV ADVF_SIGNAL_OFF, ATLAS_NOT ATLAS_ADV ADVF_LANCE_STATION
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_SIGNAL_OFF
	atlas_when ATLAS_ACTIVE, .StationActiveHint, ATLAS_ADV ADVF_STATION_POWER
	atlas_when ATLAS_AVAILABLE, .StationAvailableHint, ATLAS_ADV ADVF_STATION_FOUND
	db 0

.Outlet:
	atlas_when ATLAS_DONE, .OutletDoneHint, ATLAS_ADV ADVF_OUTLET_SEEN
	atlas_when ATLAS_ACTIVE, .OutletGratingHint, ATLAS_ADV ADVF_TANK_1, ATLAS_ADV ADVF_TANK_2, ATLAS_ADV ADVF_TANK_3
	atlas_when ATLAS_ACTIVE, .OutletActiveHint, ATLAS_ADV ADVF_TANK_1
	atlas_when ATLAS_AVAILABLE, .OutletAvailableHint, ATLAS_ADV ADVF_NOTE_RESCUE
	db 0

.Legacy:
	atlas_when ATLAS_REWARD, .LegacyRewardHint, ATLAS_ADV ADVF_LEGACY_DONE, ATLAS_ADV ADVF_BREATH_DONE, ATLAS_ADV ADVF_ECHO4_PRESENT, ATLAS_NOT ATLAS_ADV ADVF_DRAGON_LESSON_CLAIMED
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_LEGACY_DONE
	atlas_when ATLAS_ACTIVE, .LegacyActiveHint, ATLAS_ADV ADVF_LEGACY_TALKED
	atlas_when ATLAS_AVAILABLE, .LegacyAvailableHint, ATLAS_ADV ADVF_BREATH_DONE
	db 0

.Bells:
	atlas_when ATLAS_REWARD, .BellsRewardHint, ATLAS_COUNT $300 + ADVC_SPROUT_BELLS, ATLAS_NOT ATLAS_ADV ADVF_SPROUT_LESSON_CLAIMED
	atlas_when ATLAS_DONE, 0, ATLAS_COUNT $300 + ADVC_SPROUT_BELLS
	atlas_when ATLAS_ACTIVE, .BellsActiveHint, ATLAS_ADV ADVF_BELL_1_HEARD
	atlas_when ATLAS_AVAILABLE, .BellsAvailableHint, ATLAS_ADV ADVF_NOTE_BELLS_SILENT
	db 0

.Kurt:
	atlas_when ATLAS_REWARD, .KurtRewardHint, ATLAS_ADV ADVF_KURT_FIXED, ATLAS_NOT ATLAS_ADV ADVF_KURT_PAID
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_KURT_FIXED
	atlas_when ATLAS_ACTIVE, .KurtActiveHint, ATLAS_ADV ADVF_KURT_PIT
	atlas_when ATLAS_AVAILABLE, .KurtAvailableHint, ATLAS_ADV ADVF_KURT_OVEN
	db 0

.Lost:
	atlas_when ATLAS_REWARD, .LostRewardHint, ATLAS_ADV ADVF_LOST_SOLVED, ATLAS_NOT ATLAS_ADV ADVF_LOST_PAID
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_LOST_SOLVED
	atlas_when ATLAS_ACTIVE, .LostAvailableHint, ATLAS_ADV ADVF_LOST_STORE, ATLAS_ADV ADVF_NOTE_LOST_CLUES
	atlas_when ATLAS_ACTIVE, .LostActiveHint, ATLAS_ADV ADVF_LOST_STORE
	atlas_when ATLAS_AVAILABLE, .LostAvailableHint, ATLAS_ADV ADVF_NOTE_LOST_CLUES
	db 0

.Theatre:
	atlas_when ATLAS_REWARD, .TheatreRewardHint, ATLAS_ADV ADVF_THEATRE_DONE, ATLAS_NOT ATLAS_ADV ADVF_THEATRE_LESSON_CLAIMED
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_THEATRE_DONE
	atlas_when ATLAS_ACTIVE, .TheatreActiveHint, ATLAS_ADV ADVF_NOTE_THEATRE
	atlas_when ATLAS_AVAILABLE, .TheatreAvailableHint, ATLAS_ADV ADVF_THEATRE_ASKED
	db 0

.Bottles:
	atlas_when ATLAS_REWARD, .BottlesRewardHint, ATLAS_ADV ADVF_BOTTLES_DONE, ATLAS_NOT ATLAS_ADV ADVF_COVE_HORSEA_CLAIMED
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_BOTTLES_DONE
	atlas_when ATLAS_ACTIVE, .BottlesActiveHint, ATLAS_ADV ADVF_BOTTLE_LYRA
	atlas_when ATLAS_AVAILABLE, .BottlesAvailableHint, ATLAS_ADV ADVF_NOTE_BOTTLES
	db 0

.Park:
	atlas_when ATLAS_REWARD, .ParkRewardHint, ATLAS_ADV ADVF_PARK_DONE, ATLAS_NOT ATLAS_ADV ADVF_PARK_HERACROSS_CAUGHT
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_PARK_DONE
	atlas_when ATLAS_ACTIVE, .ParkActiveHint, ATLAS_ADV ADVF_PARK_1
	atlas_when ATLAS_AVAILABLE, .ParkAvailableHint, ATLAS_ADV ADVF_NOTE_PARK
	db 0

.Wreck:
	atlas_when ATLAS_REWARD, .WreckRewardHint, ATLAS_ADV ADVF_WRECK_DONE, ATLAS_NOT ATLAS_ADV ADVF_WRECK_EGG_CLAIMED
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_WRECK_DONE
	atlas_when ATLAS_ACTIVE, .WreckActiveHint, ATLAS_ADV ADVF_WRECK_P1, ATLAS_ADV ADVF_WRECK_P2
	atlas_when ATLAS_ACTIVE, .WreckSecondPlateHint, ATLAS_ADV ADVF_WRECK_P1
	atlas_when ATLAS_AVAILABLE, .WreckAvailableHint, ATLAS_ADV ADVF_WRECK_ASKED
	db 0

.Mortar:
	atlas_when ATLAS_REWARD, .MortarRewardHint, ATLAS_ADV ADVF_MORTAR_DONE, EVENT_GOT_TYROGUE_FROM_KIYO, ATLAS_NOT ATLAS_ADV ADVF_MORTAR_LESSON_CLAIMED
	atlas_when ATLAS_REWARD, .MortarGiftHint, ATLAS_ADV ADVF_MORTAR_DONE, ATLAS_NOT ATLAS_ADV ADVF_MORTAR_LESSON_CLAIMED
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_MORTAR_DONE
	atlas_when ATLAS_ACTIVE, .MortarActiveHint, ATLAS_ADV ADVF_MORTAR_S1
	atlas_when ATLAS_AVAILABLE, .MortarAvailableHint, ATLAS_ADV ADVF_MORTAR_ASKED
	db 0

.Tide:
	atlas_when ATLAS_REWARD, .TideRewardHint, ATLAS_ADV ADVF_RUN_DONE, ATLAS_NOT ATLAS_ADV ADVF_TIDE_CACHE_CLAIMED
	atlas_when ATLAS_DONE, 0, ATLAS_ADV ADVF_RUN_DONE
	atlas_when ATLAS_ACTIVE, .TideActiveHint, ATLAS_ADV ADVF_RUN_S1
	atlas_when ATLAS_AVAILABLE, .TideAvailableHint, ATLAS_ADV ADVF_NOTE_TIDE_RUN
	db 0

.Unown:
	atlas_when ATLAS_REWARD, .UnownRewardHint, EVENT_RESCUED_PROF_HALE, EVENT_MOLLY_PATCH_PENDING
	atlas_when ATLAS_DONE, 0, EVENT_RESCUED_PROF_HALE
	atlas_when ATLAS_ACTIVE, .UnownActiveHint, EVENT_BEAT_MOLLY
	atlas_when ATLAS_AVAILABLE, .UnownAvailableHint, EVENT_GOT_MYSTICTICKET_FROM_RED, ATLAS_ADV ADVF_HALE_MET
	db 0

.Marauder:
	atlas_when ATLAS_REWARD, .MarauderRewardHint, EVENT_OAK_WAS_SAMMY, EVENT_MARAUDER_REWARD_PENDING
	atlas_when ATLAS_ACTIVE, .MarauderActiveHint, EVENT_MARAUDER_REWARD_PENDING
	atlas_when ATLAS_HISTORY, 0, EVENT_BEAT_IRON_MASK_MARAUDER
	atlas_when ATLAS_AVAILABLE, .MarauderAvailableHint, EVENT_GOT_MYSTICTICKET_FROM_RED, EVENT_TIME_TRAVEL_FINISHED, ATLAS_NOT EVENT_BEAT_IRON_MASK_MARAUDER
	db 0

.Sammy:
	atlas_when ATLAS_REWARD, .SammyRewardHint, EVENT_OAK_WAS_SAMMY, ATLAS_ADV ADVF_SAMMY_PRIZE_PENDING
	atlas_when ATLAS_DONE, 0, EVENT_OAK_WAS_SAMMY
	atlas_when ATLAS_ACTIVE, .SammyActiveHint, EVENT_BEAT_IRON_MASK_MARAUDER
	db 0

.Mansion:
	atlas_when ATLAS_HISTORY, 0, EVENT_READ_CINNABAR_CLONE_REPORT
	atlas_when ATLAS_AVAILABLE, .MansionAvailableHint, EVENT_RESCUED_PROF_HALE, EVENT_BEAT_IRON_MASK_MARAUDER, ATLAS_VISIT SPAWN_CINNABAR, ATLAS_NOT EVENT_READ_CINNABAR_CLONE_REPORT, ATLAS_NOT EVENT_BEAT_MEWTWO_CLONES
	db 0

.Echo:
	atlas_when ATLAS_DONE, 0, EVENT_BEAT_MEWTWO_CLONES
	atlas_when ATLAS_ACTIVE, .EchoActiveHint, EVENT_READ_CINNABAR_CLONE_REPORT
	db 0

.Keeper:
	atlas_when ATLAS_HISTORY, 0, EVENT_HEARD_SHAMOUTI_BEACONS
	atlas_when ATLAS_AVAILABLE, .KeeperAvailableHint, EVENT_GOT_ORANGE_TICKET, ATLAS_VISIT SPAWN_SHAMOUTI, ATLAS_NOT EVENT_HEARD_SHAMOUTI_BEACONS
	db 0

.FireBeacon:
	atlas_when ATLAS_HISTORY, 0, EVENT_HEARD_SHAMOUTI_BEACONS, EVENT_TUNED_FIRE_BEACON
	atlas_when ATLAS_ACTIVE, .FireBeaconActiveHint, EVENT_HEARD_SHAMOUTI_BEACONS, ATLAS_NOT EVENT_TUNED_FIRE_BEACON
	db 0

.IceBeacon:
	atlas_when ATLAS_HISTORY, 0, EVENT_HEARD_SHAMOUTI_BEACONS, EVENT_TUNED_ICE_BEACON
	atlas_when ATLAS_ACTIVE, .FireBeaconActiveHint, EVENT_HEARD_SHAMOUTI_BEACONS, ATLAS_NOT EVENT_TUNED_ICE_BEACON
	db 0

.LightningBeacon:
	atlas_when ATLAS_HISTORY, 0, EVENT_HEARD_SHAMOUTI_BEACONS, EVENT_TUNED_LIGHTNING_BEACON
	atlas_when ATLAS_ACTIVE, .FireBeaconActiveHint, EVENT_HEARD_SHAMOUTI_BEACONS, ATLAS_NOT EVENT_TUNED_LIGHTNING_BEACON
	db 0

.Shrine:
	atlas_when ATLAS_DONE, 0, EVENT_RESTORED_SHAMOUTI_BEACONS
	atlas_when ATLAS_ACTIVE, .ShrineActiveHint, EVENT_HEARD_SHAMOUTI_BEACONS, EVENT_TUNED_FIRE_BEACON, EVENT_TUNED_ICE_BEACON, EVENT_TUNED_LIGHTNING_BEACON
	db 0

.Orange:
	atlas_when ATLAS_REWARD, .OrangeRewardHint, EVENT_BEAT_DRAKE, ATLAS_NOT EVENT_GOT_ORANGE_LEAGUE_PRIZE
	atlas_when ATLAS_DONE, 0, EVENT_BEAT_DRAKE
	atlas_when ATLAS_ACTIVE, .OrangeActiveHint, EVENT_BEAT_ORANGE_CREW_CISSY, EVENT_BEAT_ORANGE_CREW_DANNY, EVENT_BEAT_ORANGE_CREW_RUDY, EVENT_BEAT_ORANGE_CREW_LUANA
	atlas_when ATLAS_AVAILABLE, .OrangeAvailableHint, EVENT_GOT_ORANGE_TICKET, ATLAS_VISIT SPAWN_SHAMOUTI
	db 0

.Cissy:
	atlas_when ATLAS_HISTORY, 0, EVENT_BEAT_ORANGE_CREW_CISSY
	atlas_when ATLAS_AVAILABLE, .CissyAvailableHint, EVENT_GOT_ORANGE_TICKET, ATLAS_VISIT SPAWN_SHAMOUTI, ATLAS_NOT EVENT_BEAT_ORANGE_CREW_CISSY
	db 0

.Danny:
	atlas_when ATLAS_HISTORY, 0, EVENT_BEAT_ORANGE_CREW_DANNY
	atlas_when ATLAS_AVAILABLE, .DannyAvailableHint, EVENT_GOT_ORANGE_TICKET, ATLAS_VISIT SPAWN_SHAMOUTI, ATLAS_NOT EVENT_BEAT_ORANGE_CREW_DANNY
	db 0

.Rudy:
	atlas_when ATLAS_HISTORY, 0, EVENT_BEAT_ORANGE_CREW_RUDY
	atlas_when ATLAS_AVAILABLE, .RudyAvailableHint, EVENT_GOT_ORANGE_TICKET, ATLAS_VISIT SPAWN_SHAMOUTI, ATLAS_NOT EVENT_BEAT_ORANGE_CREW_RUDY
	db 0

.Luana:
	atlas_when ATLAS_HISTORY, 0, EVENT_BEAT_ORANGE_CREW_LUANA
	atlas_when ATLAS_AVAILABLE, .LuanaAvailableHint, EVENT_GOT_A_POKEMON_FROM_IVY, ATLAS_NOT EVENT_BEAT_ORANGE_CREW_LUANA
	db 0

.Rising:
	atlas_when ATLAS_REWARD, .RisingRewardHint, EVENT_RISING_STAR_PRIZE_PENDING
	atlas_when ATLAS_DONE, 0, ATLAS_CUP CUP_RISING_STAR
	atlas_when ATLAS_AVAILABLE, .RisingAvailableHint, ATLAS_VISIT SPAWN_GOLDENROD
	db 0

.Rental:
	atlas_when ATLAS_REWARD, .RentalRewardHint, EVENT_RENTAL_CUP_PRIZE_PENDING
	atlas_when ATLAS_DONE, 0, ATLAS_CUP CUP_RENTAL
	atlas_when ATLAS_AVAILABLE, .RentalAvailableHint, ATLAS_VISIT SPAWN_GOLDENROD
	db 0

.Kimono:
	atlas_when ATLAS_DONE, 0, ATLAS_CUP CUP_KIMONO
	atlas_when ATLAS_AVAILABLE, .KimonoAvailableHint, ATLAS_VISIT SPAWN_ECRUTEAK
	db 0

.DragonCup:
	atlas_when ATLAS_REWARD, .RisingRewardHint, EVENT_DRAGON_MASTERS_PRIZE_PENDING
	atlas_when ATLAS_DONE, 0, ATLAS_CUP CUP_DRAGON
	atlas_when ATLAS_AVAILABLE, .DragonCupAvailableHint, EVENT_GOT_TM59_DRAGON_PULSE
	db 0

.WhirlCup:
	atlas_when ATLAS_REWARD, .WhirlCupRewardHint, EVENT_WHIRL_CUP_PRIZE_PENDING
	atlas_when ATLAS_DONE, 0, EVENT_WON_WHIRL_CUP
	atlas_when ATLAS_AVAILABLE, .WhirlCupAvailableHint, EVENT_GOT_MYSTICTICKET_FROM_RED, ATLAS_VISIT SPAWN_OLIVINE
	db 0

.World:
	atlas_when ATLAS_REWARD, .WorldRewardHint, EVENT_WORLD_CUP_PRIZE_PENDING
	atlas_when ATLAS_DONE, 0, ATLAS_CUP CUP_WORLD
	atlas_when ATLAS_AVAILABLE, .WorldAvailableHint, EVENT_GOT_MYSTICTICKET_FROM_RED
	db 0

.Pallet:
	atlas_when ATLAS_DONE, 0, EVENT_WON_PALLET_INVITATIONAL
	atlas_when ATLAS_AVAILABLE, .PalletAvailableHint, EVENT_GOT_MYSTICTICKET_FROM_RED, EVENT_BEAT_DRAKE, EVENT_RESCUED_PROF_HALE, EVENT_BEAT_IRON_MASK_MARAUDER, EVENT_BEAT_MEWTWO_CLONES, EVENT_WON_WHIRL_CUP
	db 0

.RadioTower:
	atlas_when ATLAS_DONE, 0, EVENT_CLEARED_RADIO_TOWER
	atlas_when ATLAS_ACTIVE, .RadioTowerActiveHint, EVENT_USED_THE_CARD_KEY_IN_THE_RADIO_TOWER
	db 0

; Chapter captions and hints share the rule table’s bank.
	atlas_caption .JohtoTitle, "League record", SCREEN_WIDTH - 3
	atlas_caption .KantoTitle, "Mt. Silver record", SCREEN_WIDTH - 3
	atlas_caption .ElmTitle, "Elm's research", SCREEN_WIDTH - 3
	atlas_caption .VigilTitle, "Bell Tower vigil", SCREEN_WIDTH - 3
	atlas_caption .EnteiTitle, "Three hearths", SCREEN_WIDTH - 3
	atlas_caption .RaikouTitle, "Lightning marks", SCREEN_WIDTH - 3
	atlas_caption .SuicuneTitle, "Still water", SCREEN_WIDTH - 3
	atlas_caption .CharcoalTitle, "Charcoal Seasons", SCREEN_WIDTH - 3
	atlas_caption .FireTitle, "Fire Night", SCREEN_WIDTH - 3
	atlas_caption .WellTitle, "The old well", SCREEN_WIDTH - 3
	atlas_caption .ScaleTitle, "First Scale", SCREEN_WIDTH - 3
	atlas_caption .AlphTitle, "Hale's Archive", SCREEN_WIDTH - 3
	atlas_caption .StationTitle, "The Rocket signal", SCREEN_WIDTH - 3
	atlas_caption .OutletTitle, "Clear the outlet", SCREEN_WIDTH - 3
	atlas_caption .LegacyTitle, "Clan festival", SCREEN_WIDTH - 3
	atlas_caption .BellsTitle, "Ring three bells", SCREEN_WIDTH - 3
	atlas_caption .KurtTitle, "Restore the kiln", SCREEN_WIDTH - 3
	atlas_caption .LostTitle, "Goldenrod clues", SCREEN_WIDTH - 3
	atlas_caption .TheatreTitle, "Take the stage", SCREEN_WIDTH - 3
	atlas_caption .BottlesTitle, "Shore bottles", SCREEN_WIDTH - 3
	atlas_caption .ParkTitle, "A corrected map", SCREEN_WIDTH - 3
	atlas_caption .WreckTitle, "Shipwreck rescue", SCREEN_WIDTH - 3
	atlas_caption .MortarTitle, "Kiyo's training", SCREEN_WIDTH - 3
	atlas_caption .TideTitle, "The tide run", SCREEN_WIDTH - 3
	atlas_caption .UnownTitle, "Molly and Hale", SCREEN_WIDTH - 3
	atlas_caption .MarauderTitle, "Forest encounter", SCREEN_WIDTH - 3
	atlas_caption .SammyTitle, "The Pallet lead", SCREEN_WIDTH - 3
	atlas_caption .MansionTitle, "The flight log", SCREEN_WIDTH - 3
	atlas_caption .EchoTitle, "The cave echo", SCREEN_WIDTH - 3
	atlas_caption .KeeperTitle, "Meet the keeper", SCREEN_WIDTH - 3
	atlas_caption .FireBeaconTitle, "Fire beacon", SCREEN_WIDTH - 3
	atlas_caption .IceBeaconTitle, "Ice beacon", SCREEN_WIDTH - 3
	atlas_caption .LightningBeaconTitle, "Lightning beacon", SCREEN_WIDTH - 3
	atlas_caption .ShrineTitle, "Return to keeper", SCREEN_WIDTH - 3
	atlas_caption .OrangeTitle, "Shamouti League", SCREEN_WIDTH - 3
	atlas_caption .CissyTitle, "Cissy's challenge", SCREEN_WIDTH - 3
	atlas_caption .DannyTitle, "Danny's challenge", SCREEN_WIDTH - 3
	atlas_caption .RudyTitle, "Rudy's challenge", SCREEN_WIDTH - 3
	atlas_caption .LuanaTitle, "Luana's challenge", SCREEN_WIDTH - 3
	atlas_caption .RisingTitle, "Rising Star Cup", SCREEN_WIDTH - 3
	atlas_caption .RentalTitle, "Rental Cup", SCREEN_WIDTH - 3
	atlas_caption .KimonoTitle, "Kimono Cup", SCREEN_WIDTH - 3
	atlas_caption .DragonCupTitle, "Dragon Masters", SCREEN_WIDTH - 3
	atlas_caption .WhirlCupTitle, "The Whirl Cup", SCREEN_WIDTH - 3
	atlas_caption .WorldTitle, "World Cup desk", SCREEN_WIDTH - 3
	atlas_caption .PalletTitle, "Pallet finale", SCREEN_WIDTH - 3
	atlas_caption .RadioTowerTitle, "The Card Key", SCREEN_WIDTH - 3

	atlas_hint .ElmActiveHint, "Report to Prof.Elm", "in New Bark Town."
	atlas_hint .ElmResearchHint, "Read the research", "wall at Elm's Lab."
	atlas_hint .ElmAvailableHint, "Tell Prof.Elm about", "the dawn sighting."
	atlas_hint .VigilAvailableHint, "Bring the feather to", "the Bell Tower roof", "at dawn."
	atlas_hint .EnteiActiveHint, "Check all three", "hearths in the", "hollow."
	atlas_hint .EnteiAvailableHint, "Look for the hearths", "in Ember Hollow."
	atlas_hint .RaikouActiveHint, "Follow the marks", "through the hollow."
	atlas_hint .RaikouAvailableHint, "Read the storm marks", "in Storm Hollow."
	atlas_hint .SuicuneActiveHint, "Return at dawn with", "Fresh Water."
	atlas_hint .CharcoalActiveHint, "Help with the wood,", "then revisit Ilex."
	atlas_hint .CharcoalAvailableHint, "Find the charcoal", "keeper in old Ilex."
	atlas_hint .FireRewardHint, "Check the scorched", "beam in the cellar."
	atlas_hint .FireActiveHint, "Finish the rescue,", "then revisit the", "present-day tower."
	atlas_hint .FireAvailableHint, "Help the people in", "the burning tower."
	atlas_hint .WellRewardHint, "Inspect the smooth", "lip of the well on", "the lower level."
	atlas_hint .WellActiveHint, "Finish helping at", "the old well, then", "check the present."
	atlas_hint .WellAvailableHint, "Find the well keeper", "in the past."
	atlas_hint .ScaleActiveHint, "Follow the trial,", "then revisit the den", "in the present."
	atlas_hint .ScaleAvailableHint, "Speak to the Elder", "in the old den."
	atlas_hint .AlphRewardHint, "Open the drawer in", "Hale's Research", "Center exhibit."
	atlas_hint .AlphQuestionsHint, "Go down from the", "annex and follow the", "Archive questions."
	atlas_hint .AlphAnnexHint, "Revisit Prof.Hale", "to enter the annex."
	atlas_hint .AlphGlyphHint, "Show Prof.Hale what", "you found at Alph."
	atlas_hint .AlphAvailableHint, "Talk to Prof.Hale", "at the Research", "Center."
	atlas_hint .StationRewardHint, "Talk to Lance on 2F", "with a free spot", "in your party."
	atlas_hint .StationDoneHint, "Talk to Lance on 2F", "about the tanks."
	atlas_hint .StationActiveHint, "Follow the signal", "through the station."
	atlas_hint .StationAvailableHint, "Look for the power", "controls inside."
	atlas_hint .OutletDoneHint, "Bring a rod to the", "restored outlet."
	atlas_hint .OutletGratingHint, "The tanks are empty.", "Check the grating", "to reach the outlet."
	atlas_hint .OutletActiveHint, "Open the remaining", "rescue tanks."
	atlas_hint .OutletAvailableHint, "Find the rescue", "tanks by the lake."
	atlas_hint .LegacyRewardHint, "Ask the Elder for", "your training", "lesson."
	atlas_hint .LegacyActiveHint, "Follow the Elder's", "festival", "instructions."
	atlas_hint .LegacyAvailableHint, "Speak to the Elder", "in the hall."
	atlas_hint .BellsRewardHint, "Return to Sage Ume", "for a lesson."
	atlas_hint .BellsActiveHint, "Follow the sages'", "clues for the other", "two bells."
	atlas_hint .BellsAvailableHint, "Ask the Sprout Tower", "sages about the", "silent bells."
	atlas_hint .KurtRewardHint, "Check the restored", "oven in Kurt's", "house."
	atlas_hint .KurtActiveHint, "Check Kurt's oven", "again in Azalea."
	atlas_hint .KurtAvailableHint, "Inspect the charcoal", "pit in Ilex Forest."
	atlas_hint .LostRewardHint, "Return to the", "station trolley for", "the gift."
	atlas_hint .LostActiveHint, "Search the store,", "underpass and", "station for clues."
	atlas_hint .LostAvailableHint, "Check the trolley", "at the station."
	atlas_hint .TheatreRewardHint, "Ask a Kimono Girl", "about a lesson."
	atlas_hint .TheatreActiveHint, "Follow the sisters'", "seating clues."
	atlas_hint .TheatreAvailableHint, "Ask a Kimono Girl", "about the show."
	atlas_hint .BottlesRewardHint, "Speak to Lyra in", "the hidden cove."
	atlas_hint .BottlesActiveHint, "Follow Lyra's clue", "along the shore."
	atlas_hint .BottlesAvailableHint, "Ask Lyra about the", "bottles."
	atlas_hint .ParkRewardHint, "Check the roots next", "to the Pidgey in the", "north meadow."
	atlas_hint .ParkActiveHint, "Visit the landmarks", "on his sketch, then", "report back."
	atlas_hint .ParkAvailableHint, "Speak to the park", "cartographer."
	atlas_hint .WreckRewardHint, "Return to Jasmine in", "the cabin with room", "for an Egg."
	atlas_hint .WreckActiveHint, "Release the trapped", "#mon below deck."
	atlas_hint .WreckSecondPlateHint, "Check the second", "door plate with", "Jasmine."
	atlas_hint .WreckAvailableHint, "Meet Jasmine at the", "wreck and check the", "first door plate."
	atlas_hint .MortarRewardHint, "Ask Kiyo for a free", "training lesson."
	atlas_hint .MortarGiftHint, "Claim Tyrogue, then", "ask Kiyo for a", "training lesson."
	atlas_hint .MortarActiveHint, "Practice at each", "stone, then spar", "with Kiyo."
	atlas_hint .MortarAvailableHint, "Meet Kiyo at the", "training falls."
	atlas_hint .TideRewardHint, "Inspect the tide", "gauge by the north", "pool."
	atlas_hint .TideActiveHint, "Follow the tide and", "find Chuck's missing", "students."
	atlas_hint .TideAvailableHint, "Check the tide gauge", "and speak to Chuck."
	atlas_hint .UnownRewardHint, "Speak to Molly at", "the Research Center."
	atlas_hint .UnownActiveHint, "Follow the knocking", "inside the inner", "chamber."
	atlas_hint .UnownAvailableHint, "Meet Molly at the", "Research Center."
	atlas_hint .MarauderRewardHint, "Return to Ilex", "Forest to collect", "the gift."
	atlas_hint .MarauderActiveHint, "Return to Ilex for", "the pending gift."
	atlas_hint .MarauderAvailableHint, "Revisit Ilex Forest", "after your journey", "through time."
	atlas_hint .SammyRewardHint, "Return to Prof.Oak", "with space in the", "Ball Pocket."
	atlas_hint .SammyActiveHint, "Ask Prof.Oak at his", "lab about Sammy."
	atlas_hint .MansionAvailableHint, "Read the clone", "report in the", "Mansion's basement."
	atlas_hint .EchoActiveHint, "Follow the report", "to the echo in", "Cerulean Cave."
	atlas_hint .KeeperAvailableHint, "Speak to the keeper", "above Shamouti."
	atlas_hint .FireBeaconActiveHint, "Climb to the roof", "and tune the beacon."
	atlas_hint .ShrineActiveHint, "All three lights are", "lit. Return to the", "shrine keeper."
	atlas_hint .OrangeRewardHint, "Return to the League", "for the title prize."
	atlas_hint .OrangeActiveHint, "The Crew is beaten.", "Challenge Drake in", "the Shamouti house."
	atlas_hint .OrangeAvailableHint, "Take on the Orange", "Crew. Ask Prof.Ivy", "about island travel."
	atlas_hint .CissyAvailableHint, "Challenge Cissy at", "Warm Beach."
	atlas_hint .DannyAvailableHint, "Challenge Danny at", "Rocky Beach."
	atlas_hint .RudyAvailableHint, "Challenge Rudy at", "Beautiful Beach."
	atlas_hint .LuanaAvailableHint, "Challenge Luana at", "Valencia Island."
	atlas_hint .RisingRewardHint, "Return to the desk", "to claim the prize."
	atlas_hint .RisingAvailableHint, "Ask at the National", "Park tournament", "desk."
	atlas_hint .RentalRewardHint, "Return to the Rental", "Cup desk for the", "prize."
	atlas_hint .RentalAvailableHint, "Sign up at the", "Goldenrod Rental", "Cup desk."
	atlas_hint .KimonoAvailableHint, "Ask the Dance", "Theatre about", "today's Cup."
	atlas_hint .DragonCupAvailableHint, "Ask about entry at", "the Blackthorn desk."
	atlas_hint .WhirlCupRewardHint, "Ask for your prize", "at Olivine Port."
	atlas_hint .WhirlCupAvailableHint, "Enter the Whirl Cup", "at Olivine Port."
	atlas_hint .WorldRewardHint, "Claim the prize at", "Indigo Plateau."
	atlas_hint .WorldAvailableHint, "Register at the", "Indigo Plateau desk."
	atlas_hint .PalletAvailableHint, "Meet Ash at the lab", "in Pallet Town."
	atlas_hint .RadioTowerActiveHint, "Head past the", "shutter and up the", "tower."

PURGE atlas_hint, atlas_when
