; Adventure state: the Link Edition's extension to the event flags (see
; docs/adventure-state.md). Event flags (constants/event_flags.asm) are full,
; so new story state lives in its own versioned record:
;
;   - counters: one byte per adventure, 0 to 255, meaning "how far along". A
;     story only moves forward, so `advraise` never lowers one.
;   - flags: independent one-off bits (discoveries, field notes, visited
;     places). 1,024 of them, in the same bit-array layout as event flags.
;
; Adding a counter or a flag never moves another and never changes the save
; version. Growing the record means a new ADV_STATE_VERSION and a migration.

DEF NUM_ADV_COUNTERS EQU 64
DEF NUM_ADV_FLAGS    EQU 1024
DEF ADV_FLAG_BYTES   EQU (NUM_ADV_FLAGS + 7) / 8 ; 128

; the saved record: marker, version, then the counters and the flag bytes
DEF ADV_STATE_MARKER  EQU $c3 ; nonzero: a record is present
DEF ADV_STATE_VERSION EQU 1
DEF ADV_PAYLOAD_LENGTH EQU NUM_ADV_COUNTERS + ADV_FLAG_BYTES ; 192
DEF ADV_RECORD_LENGTH  EQU 2 + ADV_PAYLOAD_LENGTH            ; 194

; Allocation plan. Counter ranges (not yet assigned names; the Awakening of
; Johto proposal lists the adventures):
;   0-15   Johto main adventures
;   16-31  Johto optional and local adventures
;   32-47  characters, research and relationships
;   48-61  living world and 2.1 systems (ecology, events)
;   62-63  reserved for self-tests (below)
; Flag ranges:
;   0-255    Johto story discoveries
;   256-511  Field Notes and Research Wall entries
;   512-767  local adventures, hidden places, recurring events
;   768-1021 living world and 2.1 systems
;   1022-1023 reserved for self-tests (below)

; Reserved for the automated tests; never used by content.
DEF ADVC_MIGRATION_TEST EQU 62 ; raised to 1 when a save made before the record existed has Falkner beaten
DEF ADVC_TEST           EQU 63
DEF ADVF_TEST_0         EQU 1022
DEF ADVF_TEST_1         EQU 1023


; ---- Named counters and flags (The Awakening of Johto; docs/johto-expansion-proposal.md)

; counters 0 to 15: Johto main adventures
DEF ADVC_FEATHER       EQU 0 ; the Rainbow Feather: 1 once found
DEF ADVC_ELM_RESEARCH  EQU 1 ; Elm's research questions asked so far (his phone calls)
; counters 16 to 31: Johto optional and local adventures
DEF ADVC_BEASTS        EQU 4 ; the Three Beasts: 1 once any beast has been seen (observation scenes, never battles)
DEF ADVC_DAWN          EQU 8 ; the Tin Tower dawn vigil: 1 once it has been held
DEF ADVC_ECHOES        EQU 3 ; Echoes of the Forest: 1 slipped to the charcoal days, 2 learned everything there, 3 saw the present's answer
DEF ADVC_ALPH          EQU 2 ; Secrets of Alph: 1 met Hale, 2 heard the hum, 3 read the first glyph
DEF ADVC_SPROUT_BELLS  EQU 16 ; Violet and Sprout Tower: the bells (see maps/SproutTower*.asm)
; counters 48 to 61: living-world and 2.1 systems
DEF ADVC_SIGHT_RAIKOU  EQU 48 ; the weekday (+1) a beast was last sighted on, to play a sighting once a day
DEF ADVC_SIGHT_ENTEI   EQU 49
DEF ADVC_SIGHT_SUICUNE EQU 50
DEF ADVC_ECHO_WELL     EQU 5 ; Echoes of the Forest 3, The Well Before the Well: 1 slipped, 2 learned everything, 3 saw the present's answer
DEF ADVC_ECHO_FIRE     EQU 6 ; Echoes of the Forest 2, The Fire Night: 1 slipped, 2 heard all three viewpoints, 3 saw the present's beam
DEF ADVC_ALPH_RECORDS  EQU 7 ; Secrets of Alph part 2: how many of the glyph records elsewhere in Johto have been read
DEF ADVC_GOLDENROD     EQU 18 ; Goldenrod, the lost and found: 1 a first clue, 3 all three clues, 4 solved
DEF ADVC_SEA           EQU 9 ; Beneath the Whirl Islands, part 1: 1 the beacon lit, 2 its answer seen, 3 the shadow seen from the lookout
DEF ADVC_RITE          EQU 10 ; The Dragon Legacy, the Rite of Scales: 1 the Trial of Breath passed
DEF ADVC_LEDGER_RAIKOU EQU 12 ; Raikou's ledger of strikes: how many different maps its tracks were read on in a thunderstorm (the chain, 4 opens the end)
DEF ADVC_TRAIL_ENTEI   EQU 13 ; Entei's trail: how many different maps its tracks were read on, one after another
DEF ADVC_STATION       EQU 14 ; The Rocket Research Station: 1 found (behind the Lake of Rage, in a storm), 2 power restored, 3 the records decided
DEF ADVC_QUIET         EQU 11 ; The Quiet Water (Suicune): 1 the water has cleared for the player
DEF ADVC_KURT          EQU 17 ; Azalea, Kurt's season: 1 saw the oven fail, 2 learned what a kiln needs, 3 the oven burns
DEF ADVC_LEGACY        EQU 19 ; The Dragon Legacy, the Elders' Hall: 1 entered, 2 the torches answered, 3 the duel fought, 4 the festival (done)
DEF ADVC_ECHO_SCALE    EQU 15 ; Echoes of the Forest 4, The First Scale: 1 slipped to the Dragon Clan's first rite, 2 helped the young master answer the water, 3 saw the present's answer

DEF ADVC_CELEBI_SHRINE EQU 20 ; GS Ball encounter recovery, independent of the forest stories
	const_def
	const CELEBI_SHRINE_UNTRIED
	const CELEBI_SHRINE_WAITING
	const CELEBI_SHRINE_READY

; flags 0 to 255: story discoveries
DEF ADVF_DAWN_SEEN        EQU 0 ; the dawn sighting on Route 29 has played
DEF ADVF_FEATHER_LIGHT    EQU 1 ; the feather has been held to the light
DEF ADVF_ELM_JOURNAL      EQU 2 ; Elm has asked for a field journal
DEF ADVF_BELL_1_HEARD     EQU 3 ; Sprout Tower: the first bell has been rung
DEF ADVF_BELL_2_HEARD     EQU 4
DEF ADVF_BELL_3_HEARD     EQU 5
DEF ADVF_BELLS_TOLD       EQU 6 ; the elder has told the bells' order
DEF ADVF_ROUTE30_ASKED    EQU 7 ; Elm's question about Route 30 is open (research)
DEF ADVF_ROUTE31_ASKED    EQU 8
DEF ADVF_ELM_Q1_TALKED    EQU 9  ; Elm has reacted to each answered research question
DEF ADVF_ELM_Q2_TALKED    EQU 10
DEF ADVF_ELM_Q3_TALKED    EQU 11
DEF ADVF_WALL_SHOWN       EQU 12 ; Elm's Research Wall is up
DEF ADVF_HALE_MET         EQU 13 ; Prof. Hale and Molly, met at the Ruins' Research Center
DEF ADVF_HUM_HEARD        EQU 14 ; the Ruins hum at night
DEF ADVF_GLYPH_SEEN       EQU 15 ; the first glyph in the entrance chamber
DEF ADVF_ECHO1_ENTERED    EQU 16 ; Echoes episode 1: The Charcoal Seasons
DEF ADVF_ECHO1_KEEPER     EQU 17 ; what each person said, and what each thing in the glade shows
DEF ADVF_ECHO1_CHILD      EQU 18
DEF ADVF_ECHO1_BURNER     EQU 19
DEF ADVF_ECHO1_BELL       EQU 20
DEF ADVF_ECHO1_KILN       EQU 21
DEF ADVF_ECHO1_ASH        EQU 22
DEF ADVF_ECHO1_PRESENT    EQU 23 ; the present's bell has been looked at
DEF ADVF_KURT_OVEN        EQU 24 ; Kurt's season: the oven's cold flame and shut flue seen
DEF ADVF_KURT_PIT         EQU 25 ; the charcoal pit in Ilex Forest seen, its door propped open
DEF ADVF_KURT_FIXED       EQU 26 ; the oven burns
DEF ADVF_WELL_ECHO        EQU 27 ; the Slowpoke Well's late echo heard
DEF ADVF_KURT_PAID        EQU 28 ; Kurt's thanks (the Charcoal) have been taken
DEF ADVF_SAW_RAIKOU       EQU 29 ; the first sighting of each beast
DEF ADVF_SAW_ENTEI        EQU 30
DEF ADVF_SAW_SUICUNE      EQU 31
DEF ADVF_ECHO3_ENTERED    EQU 32 ; Echoes episode 3: The Well Before the Well
DEF ADVF_ECHO3_KEEPER     EQU 33
DEF ADVF_ECHO3_DIGGER     EQU 34
DEF ADVF_ECHO3_CHILD      EQU 35
DEF ADVF_ECHO3_SHAFT      EQU 36 ; the pebble dropped down the shaft
DEF ADVF_ECHO3_PRESENT    EQU 37 ; the present's worn stone lip looked at
DEF ADVF_ECHO2_ENTERED    EQU 38 ; Echoes episode 2: The Fire Night
DEF ADVF_ECHO2_SAGE       EQU 39 ; the three viewpoints
DEF ADVF_ECHO2_BOY        EQU 40
DEF ADVF_ECHO2_TRAINER    EQU 41
DEF ADVF_ECHO2_PRESENT    EQU 42 ; the present's scorched beam looked at
DEF ADVF_REC_SPROUT       EQU 43 ; glyph records (contiguous: CountGlyphRecords counts them)
DEF ADVF_REC_BURNED       EQU 44
DEF ADVF_REC_WELL         EQU 45
DEF ADVF_REC_UNION        EQU 46
DEF ADVF_REC_ILEX         EQU 47
DEF NUM_GLYPH_RECORDS     EQU 5
DEF ADVF_ALPH_INTERP      EQU 48 ; Hale and the player compared the records
DEF ADVF_INTERP_MESSAGE   EQU 49 ; the player's reading of them (one of three)
DEF ADVF_INTERP_PLACE     EQU 50
DEF ADVF_INTERP_MEMORY    EQU 51
DEF ADVF_FEATHER_RAIN     EQU 52 ; the feather has been held up in the rain
DEF ADVF_VIGIL_DONE       EQU 53 ; the Tin Tower dawn vigil has been held
DEF ADVF_LOST_STORE       EQU 54 ; Goldenrod's lost and found: the three clues (store, underground, station) and the finding
DEF ADVF_LOST_UNDER       EQU 55
DEF ADVF_LOST_STATION     EQU 56
DEF ADVF_LOST_SOLVED      EQU 57
DEF ADVF_LOST_PAID        EQU 58
DEF ADVF_BEACON_LIT       EQU 59 ; the three mirrors are aligned
DEF ADVF_BEACON_ANSWER    EQU 60 ; the answer from the Whirl Islands seen at night
DEF ADVF_SEA_SHADOW       EQU 61 ; the shadow that is not a ship
DEF ADVF_TIDE_NOTED       EQU 62 ; the tides observed from the lookout
DEF ADVF_REC_WHIRL        EQU 63 ; the sixth glyph record (the tide cave); CountGlyphRecords counts it after the contiguous five
DEF ADVF_HALL_OPENED      EQU 64 ; the sealed hall's door has been opened
DEF ADVF_HALL_DISTURBED   EQU 65 ; what the player did at the sealed hall (one of three, once)
DEF ADVF_HALL_LEFT        EQU 66
DEF ADVF_HALL_LISTENED    EQU 67
DEF ADVF_BREATH_DONE      EQU 68 ; the Trial of Breath (Dragon's Den lake) passed
DEF ADVF_EUSINE_PAGE      EQU 69 ; a page of Eusine's notebook reached the player (after a Suicune sighting)
DEF ADVF_QUIET_DONE       EQU 70 ; the water cleared for the player
DEF ADVF_TRACKS_RAIKOU    EQU 71 ; the player has read a beast's tracks (the Field Book's Tracks)
DEF ADVF_TRACKS_ENTEI     EQU 72
DEF ADVF_TRACKS_SUICUNE   EQU 73
DEF ADVF_ENTEI_END        EQU 74 ; where Entei runs to (Burned Tower, the warm ash), found
DEF ADVF_RAIKOU_END       EQU 75 ; where the storm line ends (Burned Tower's chamber, glass in the stone), found
DEF ADVF_STATION_FOUND    EQU 76 ; the hidden door behind the Lake of Rage opened in a storm
DEF ADVF_STATION_POWER    EQU 77 ; the Station's power rerouted in the right order
DEF ADVF_TANK_1           EQU 78 ; the three tanks opened (contiguous)
DEF ADVF_TANK_2           EQU 79
DEF ADVF_TANK_3           EQU 80
DEF ADVF_EXEC_ARCHER      EQU 81 ; the executives' traces read (contiguous)
DEF ADVF_EXEC_ARIANA      EQU 82
DEF ADVF_EXEC_PROTON      EQU 83
DEF ADVF_EXEC_PETREL      EQU 84
DEF ADVF_RECORDS_GIVEN    EQU 85 ; what the player did with the Station's records (one of three, once)
DEF ADVF_RECORDS_DELETED  EQU 86
DEF ADVF_RECORDS_LEFT     EQU 87
; Elm has reacted to a discovery in the player's journal (once each, in his lab; data/events/elm_research.asm)
DEF ADVF_ELM_R_BELLS      EQU 88
DEF ADVF_ELM_R_KURT       EQU 89
DEF ADVF_ELM_R_LOST       EQU 90
DEF ADVF_ELM_R_ALPH       EQU 91
DEF ADVF_ELM_R_QUIET      EQU 92
DEF ADVF_ELM_R_RECORDS    EQU 93
DEF ADVF_ELM_R_VIGIL      EQU 94
DEF ADVF_ELM_R_HALL       EQU 95
DEF ADVF_ELM_R_BREATH     EQU 96
; Elm has pointed the player at an adventure (once each; data/events/elm_research.asm)
DEF ADVF_ELM_L_ALPH       EQU 97
DEF ADVF_ELM_L_ECHOES     EQU 98
DEF ADVF_ELM_L_KURT       EQU 99
DEF ADVF_ELM_L_LOST       EQU 100
DEF ADVF_ELM_L_SEA        EQU 101
DEF ADVF_ELM_L_VIGIL      EQU 102
DEF ADVF_ELM_L_STATION    EQU 103
; Entei's Ember Hollow (data/events/ember_hollow.asm)
DEF ADVF_EMBER_SPARK      EQU 104 ; the player is carrying a spark from the fire by the steps
DEF ADVF_EMBER_H1         EQU 105 ; the three hearths lit (contiguous)
DEF ADVF_EMBER_H2         EQU 106
DEF ADVF_EMBER_H3         EQU 107
DEF ADVF_EMBER_DONE       EQU 108 ; Entei has come to the fire
DEF ADVF_EMBER_SEEN       EQU 109 ; the hollow has been seen from the steps
; Raikou's Storm Hollow (data/events/storm_hollow.asm)
DEF ADVF_STORM_1          EQU 110 ; the four bolts that have struck (contiguous)
DEF ADVF_STORM_2          EQU 111
DEF ADVF_STORM_3          EQU 112
DEF ADVF_STORM_4          EQU 113
DEF ADVF_STORM_DONE       EQU 114 ; Raikou has crossed the hill and the storm has been found
DEF ADVF_STORM_SEEN       EQU 115 ; the hollow has been seen from the way in
; Suicune's cove (data/events/suicune_cove.asm)
DEF ADVF_COVE_SEEN        EQU 116 ; the cove has been seen from the way in
DEF ADVF_COVE_DONE        EQU 117 ; Suicune has been given something clean to drink
; Echoes of the Forest 4, The First Scale (maps/DragonsDenPast.asm, data/events/echoes_scale.asm)
DEF ADVF_ECHO4_ENTERED    EQU 118
DEF ADVF_ECHO4_ELDER      EQU 119 ; the Elder has been listened to
DEF ADVF_ECHO4_DONE       EQU 120 ; the young master answered the water
DEF ADVF_ECHO4_PRESENT    EQU 121 ; the present's scale-stone has been seen
; Echoes 1 redesigned: a day in the charcoal burners' camp (maps/IlexClearingPast.asm, data/events/echoes_ilex.asm)
DEF ADVF_ECHO1_WOOD       EQU 122 ; the player is carrying wood to the kiln
DEF ADVF_ECHO1_CLOTH      EQU 123 ; the player is carrying cloth for the bell
; Eusine's morning at Suicune's cove (data/events/eusine_cove.asm)
DEF ADVF_EUSINE_ASKED     EQU 130 ; Eusine has heard about the cove and will wait there at dawn
DEF ADVF_EUSINE_COVE      EQU 131 ; Eusine has seen Suicune at the cove
; The Dragon Legacy, the Elders' Hall (maps/EldersHall.asm, data/events/legacy.asm)
DEF ADVF_LEGACY_TALKED    EQU 132 ; the Elder has asked the rite of the player
DEF ADVF_LEGACY_S1        EQU 133 ; the torches answered so far, in the rite's order (contiguous; cleared by a wrong torch)
DEF ADVF_LEGACY_S2        EQU 134
DEF ADVF_LEGACY_S3        EQU 135
DEF ADVF_LEGACY_PUZZLE    EQU 136 ; the three torches are lit
DEF ADVF_LEGACY_DUEL      EQU 137 ; the duel with Clair has been fought (won)
DEF ADVF_CLAIR_STAYED     EQU 138 ; Clair took the Elders' seat
DEF ADVF_CLAIR_WENT       EQU 139 ; Clair went on travelling
DEF ADVF_LEGACY_DONE      EQU 140 ; the festival has happened
DEF ADVF_SILVER_LEGACY    EQU 141 ; Silver has been spoken to at the festival
; Secrets of Alph part 3: the annex and the Archive (maps/RuinsOfAlphAnnex.asm, RuinsOfAlphArchive.asm, data/events/archive.asm)
DEF ADVF_TABLE_SOLVED     EQU 142 ; the six records have been laid in an order that reads (by the player's reading)
DEF ADVF_ARCHIVE_ROAD     EQU 143 ; the Archive's question of the place has been answered by walking to it
DEF ADVF_ARCHIVE_HUM      EQU 144 ; the question of the sound has been answered by waiting
DEF ADVF_ARCHIVE_CARRY    EQU 145 ; the player is carrying the Archive's sealed letter
DEF ADVF_ARCHIVE_LETTER   EQU 146 ; the letter has been delivered
DEF ADVF_ARCHIVE_DONE     EQU 147 ; the Archive has answered
; The Rocket Conspiracy, the signal tower (maps/RocketStationTower.asm, data/events/tower.asm)
DEF ADVF_TOWER_PETREL     EQU 148 ; the executives met in person, in the tower
DEF ADVF_TOWER_PROTON     EQU 149
DEF ADVF_TOWER_ARIANA     EQU 150
DEF ADVF_TOWER_ARCHER     EQU 151 ; Archer has been faced (his reaction depends on the records)
DEF ADVF_SIGNAL_OFF       EQU 152 ; the signal has been shut down
DEF ADVF_SILVER_STATION   EQU 153 ; Silver was at the tower (the records were left for him to find)
DEF ADVF_LANCE_STATION    EQU 154 ; Lance has looked at the tanks (and opened what was left)
; Beneath the Whirl Islands, the Tide Run (maps/WhirlIslandTideRun.asm, data/events/tide_run.asm)
DEF ADVF_RUN_INIT         EQU 155 ; the Run's tide has been set from the clock (once)
DEF ADVF_RUN_FLOOD        EQU 156 ; the Run's sluices run as a flood (clear: an ebb); the three wheels flip it
DEF ADVF_RUN_S1           EQU 157 ; Chuck's three students brought off their rocks
DEF ADVF_RUN_S2           EQU 158
DEF ADVF_RUN_S3           EQU 159
DEF ADVF_RUN_PARTED       EQU 160 ; the sea parted for Lugia's song (the currents are gone for good)
DEF ADVF_RUN_DONE         EQU 161 ; Lugia has risen beneath the player
; The Ecruteak dance theatre (maps/DanceStage.asm, data/events/theatre.asm)
DEF ADVF_THEATRE_ASKED    EQU 162 ; Morty has invited the player to the rehearsal
DEF ADVF_THEATRE_DONE     EQU 163 ; the five sisters have been put where each is happy: the first performance has been given
DEF ADVF_THEATRE_T_FIRE   EQU 164 ; figures already shown in a performance (so a new one is welcomed as new)
DEF ADVF_THEATRE_T_BEASTS EQU 165
DEF ADVF_THEATRE_T_HOOH   EQU 166
DEF ADVF_THEATRE_T_LUGIA  EQU 167
; Cherrygrove's messages in bottles (maps/CherrygroveCity.asm, maps/CherrygroveCove.asm, data/events/bottles.asm)
DEF ADVF_BOTTLE_1         EQU 168 ; the three bottles read (contiguous)
DEF ADVF_BOTTLE_2         EQU 169
DEF ADVF_BOTTLE_3         EQU 170
DEF ADVF_BOTTLE_LYRA      EQU 171 ; Lyra has read them with the player and run to the rock
DEF ADVF_COVE_OLD_SEEN    EQU 172 ; the old harbor's last dusk has been seen at the hidden cove
DEF ADVF_BOTTLES_DONE     EQU 173 ; the player has sent a bottle of their own
; The National Park cartographer (maps/NationalPark.asm, data/events/park.asm)
DEF ADVF_PARK_1           EQU 174 ; the three places on the cartographer's map that the player has checked (contiguous)
DEF ADVF_PARK_2           EQU 175
DEF ADVF_PARK_3           EQU 176
DEF ADVF_PARK_DONE        EQU 177 ; the map has been corrected
; Olivine's harbor wreck (maps/OlivineWreck.asm, data/events/wreck.asm)
DEF ADVF_WRECK_ASKED      EQU 178 ; Jasmine has asked the player to come down to the wreck
DEF ADVF_WRECK_P1         EQU 179 ; the first plate was powered: the door between the decks stands open
DEF ADVF_WRECK_P2         EQU 180 ; the second plate was powered: the cabin door stands open
DEF ADVF_WRECK_S1         EQU 181 ; the three stranded #mon freed (Staryu, Shellder, Lanturn)
DEF ADVF_WRECK_S2         EQU 182
DEF ADVF_WRECK_S3         EQU 183
DEF ADVF_WRECK_DONE       EQU 184 ; the wreck is empty and Jasmine has said her piece
; Mt. Mortar's waterfall training (maps/TrainingFalls.asm, data/events/mortar.asm)
DEF ADVF_MORTAR_ASKED     EQU 185 ; Kiyo has invited the player to the Training Falls
DEF ADVF_MORTAR_S1        EQU 186 ; the three stepping stones behind the falls have been raised (contiguous)
DEF ADVF_MORTAR_S2        EQU 187
DEF ADVF_MORTAR_S3        EQU 188
DEF ADVF_MORTAR_SPAR      EQU 189 ; the player has read Machop's three strikes
DEF ADVF_MORTAR_DONE      EQU 190 ; the training is complete (the bout fought, Tyrogue given as ever)
; The smugglers' route (maps/SmugglersRoute.asm, data/events/route.asm)
DEF ADVF_ROUTE_G1         EQU 191 ; the four guards met in battle (contiguous)
DEF ADVF_ROUTE_G2         EQU 192
DEF ADVF_ROUTE_G3         EQU 193
DEF ADVF_ROUTE_G4         EQU 194
DEF ADVF_ROUTE_L1         EQU 195 ; the lamps of each stretch switched off
DEF ADVF_ROUTE_L2         EQU 196
; The tank rescues and the lake's outlet (data/events/rescue.asm, maps/LakeOfRageOutlet.asm)
DEF ADVF_OUTLET_SEEN      EQU 197 ; the released #mon have been seen swimming out at the lake's outlet
; The Ilex kiln ring: the charcoal pit's smoke and the old burners' hearth (data/events/ring.asm, maps/IlexKilnRing.asm)
DEF ADVF_SMOKE_READ       EQU 198 ; the pit's smoke has been read: it leans west, to a gap in the trees
DEF ADVF_RING_SEEN        EQU 199 ; the old hearth in the clearing has been found
DEF ADVF_RING_KURT        EQU 200 ; Kurt has been told of the ring
; The Awakening's conclusion (R4-1; data/events/awakening.asm)
DEF ADVF_AWAKENING        EQU 201 ; Elm has presented the player's Album after the vigil
; Johto recognition (R4-2; data/events/recognition.asm): each said once
DEF ADVF_RECOG_JASMINE    EQU 202
DEF ADVF_RECOG_CHUCK      EQU 203
DEF ADVF_RECOG_MORTY      EQU 204
DEF ADVF_RECOG_CLAIR      EQU 205
; Celebi's through-line (R4-4): Prof. Oak has said he knows the player followed it into the past
DEF ADVF_CELEBI_OAK       EQU 206
; The endgame's closure (R4-6; data/events/letters.asm): Mom has handed over each letter (once each)
DEF ADVF_LETTER_EUSINE    EQU 207
DEF ADVF_LETTER_CLAIR     EQU 208
DEF ADVF_LETTER_LANCE     EQU 209
DEF ADVF_LETTER_SILVER    EQU 210
; In-world recognition (R4-2b; said once each): Silver at the Plateau, Lance after the League, Hale after his rescue, Eusine in Celadon
DEF ADVF_RECOG_SILVER     EQU 211
DEF ADVF_RECOG_LANCE      EQU 212
DEF ADVF_RECOG_HALE       EQU 213
DEF ADVF_RECOG_EUSINE     EQU 214
DEF ADVF_CLAIR_ROAD       EQU 215 ; Clair, on the road, has been found at Olivine Port (the letter said where)
; Echoes 3 redesigned: the digging of the Well (maps/WellHillPast.asm, data/events/echoes_well.asm)
DEF ADVF_ECHO3_G1         EQU 124 ; the four stones in the trench: set = pushed aside (contiguous)
DEF ADVF_ECHO3_G2         EQU 125
DEF ADVF_ECHO3_G3         EQU 126
DEF ADVF_ECHO3_G4         EQU 127
DEF ADVF_ECHO3_WATER      EQU 128 ; the water runs in the trench
; Echoes 2 redesigned: the Fire Night as a rescue (maps/FireTowerPast.asm, data/events/echoes_fire.asm): the three people reuse
; ADVF_ECHO2_SAGE / BOY / TRAINER as 'got out'; these count how far the fire has spread
DEF ADVF_ECHO2_SHAPES     EQU 129 ; the three shapes have risen from the ashes

; flags 256 to 511: Field Notes (data/events/field_notes.asm lists them in order)
	const_def 256
	const ADVF_NOTE_FIRST_LIGHT     ; the dawn sighting
	const ADVF_NOTE_FEATHER         ; the feather
	const ADVF_NOTE_JOURNAL         ; Elm's request
	const ADVF_NOTE_LYRA_SAW        ; Lyra saw it too
	const ADVF_NOTE_FEATHER_LIGHT   ; what the feather does in the light
	const ADVF_NOTE_ODD_BIRDS       ; Route 29 and 30: restless wild Pokemon
	const ADVF_NOTE_OLD_TREE        ; Route 30: the old tree at night
	const ADVF_NOTE_SHORE           ; Route 31: the pond at dusk
	const ADVF_NOTE_BELLS_SILENT    ; Sprout Tower: the silent bells
	const ADVF_NOTE_BELLS_ORDER     ; the order the bells were rung in
	const ADVF_NOTE_BELLS_RESTORED  ; the bells ring again
	const ADVF_NOTE_FEATHER_TOWER   ; the feather in the tower's morning light
	const ADVF_NOTE_HALE            ; Prof. Hale and Molly
	const ADVF_NOTE_HUM             ; the Ruins hum at night
	const ADVF_NOTE_GLYPH           ; the first glyph
	const ADVF_NOTE_ECHO1_WITNESSES ; three accounts of one morning
	const ADVF_NOTE_ECHO1_CLUES     ; what the glade shows
	const ADVF_NOTE_ECHO1_NOW       ; the bell in the present
	const ADVF_NOTE_KURT_OVEN       ; Kurt's oven fails
	const ADVF_NOTE_KURT_AIR        ; what the Ilex charcoal pit shows
	const ADVF_NOTE_KURT_FIXED      ; the oven burns
	const ADVF_NOTE_WELL_ECHO       ; the Well's late echo
	const ADVF_NOTE_SAW_RAIKOU      ; Raikou in the storm
	const ADVF_NOTE_SAW_ENTEI       ; Entei at night
	const ADVF_NOTE_SAW_SUICUNE     ; Suicune at dawn
	const ADVF_NOTE_ECHO3_PEOPLE    ; the keeper, the digger, the child
	const ADVF_NOTE_ECHO3_SHAFT     ; the shaft and its echo, in the past
	const ADVF_NOTE_ECHO3_NOW       ; the stone lip, in the present
	const ADVF_NOTE_ECHO2_SAGE      ; the fire night, as the sage saw it
	const ADVF_NOTE_ECHO2_BOY       ; ... as the boy saw it
	const ADVF_NOTE_ECHO2_TRAINER   ; ... as the trainer saw it
	const ADVF_NOTE_ECHO2_NOW       ; the beam, in the present
	const ADVF_NOTE_REC_SPROUT      ; glyph records, each from a different point of view
	const ADVF_NOTE_REC_BURNED
	const ADVF_NOTE_REC_WELL
	const ADVF_NOTE_REC_UNION
	const ADVF_NOTE_REC_ILEX
	const ADVF_NOTE_ALPH_READING    ; Hale's comparison and the player's reading
	const ADVF_NOTE_VIGIL           ; the Tin Tower dawn
	const ADVF_NOTE_LOST_CLUES      ; Goldenrod's lost things, and where they went
	const ADVF_NOTE_LOST_SOLVED     ; the one who took them
	const ADVF_NOTE_TIDES           ; the tide table
	const ADVF_NOTE_BEACON          ; the lighthouse mirrors
	const ADVF_NOTE_ANSWER          ; the answer from the sea
	const ADVF_NOTE_SHADOW          ; the shadow that is not a ship
	const ADVF_NOTE_REC_WHIRL       ; the sailor's glyph record in the tide cave
	const ADVF_NOTE_HALL_DISTURBED  ; the sealed hall: disturbed
	const ADVF_NOTE_HALL_LEFT       ; ... left alone
	const ADVF_NOTE_HALL_LISTENED   ; ... listened to
	const ADVF_NOTE_BREATH          ; the Trial of Breath
	const ADVF_NOTE_EUSINE_PAGE     ; Eusine's notebook page: it comes when I stop
	const ADVF_NOTE_QUIET_WATER     ; the water clearing
	const ADVF_NOTE_EUSINE_MORNING  ; Eusine's morning, as the player imagines it (told by what they own)
	const ADVF_NOTE_TRACKS_RAIKOU   ; reading tracks: Raikou's
	const ADVF_NOTE_TRACKS_ENTEI    ; ... Entei's
	const ADVF_NOTE_TRACKS_SUICUNE  ; ... Suicune's
	const ADVF_NOTE_ENTEI_END       ; Entei's place
	const ADVF_NOTE_RAIKOU_END      ; Raikou's ledger
	const ADVF_NOTE_STATION_FOUND   ; the hidden Station
	const ADVF_NOTE_STATION_TANKS   ; the tanks
	const ADVF_NOTE_STATION_EXECS   ; the executives, from what they left
	const ADVF_NOTE_STATION_RECORDS ; what became of the records
	const ADVF_NOTE_EMBER_HOLLOW    ; the cave under the Burned Tower
	const ADVF_NOTE_EMBER_ENTEI     ; the hearths lit and Entei at the fire
	const ADVF_NOTE_STORM_HOLLOW    ; the stormy hill under the Burned Tower
	const ADVF_NOTE_STORM_RAIKOU    ; following the lightning, and Raikou
	const ADVF_NOTE_COVE            ; the hidden cove behind the clear water
	const ADVF_NOTE_COVE_DRINK      ; Suicune drinks
	const ADVF_NOTE_ECHO4_RITE      ; the first rite at the Dragon's Den lake
	const ADVF_NOTE_ECHO4_NOW       ; the scale-shaped stone in the Den shrine
	const ADVF_NOTE_ECHO1_WORK      ; a day in the charcoal burners' camp
	const ADVF_NOTE_ECHO3_DIG       ; the stones, the water and the Slowpoke
	const ADVF_NOTE_ECHO2_RESCUE    ; the rescue on the fire night
	const ADVF_NOTE_EUSINE_COVE     ; Eusine's morning at the cove
	const ADVF_NOTE_LEGACY_HALL     ; the Elders' Hall and the rite of the torches
	const ADVF_NOTE_LEGACY_DONE     ; the duel, Clair's choice and the festival
	const ADVF_NOTE_DECODED         ; the records laid in an order that reads
	const ADVF_NOTE_ARCHIVE         ; the Archive's three questions and its answer
	const ADVF_NOTE_TOWER           ; the executives, met in the signal tower
	const ADVF_NOTE_SIGNAL          ; the signal shut down
	const ADVF_NOTE_TIDE_RUN        ; the Tide Run: the sluice wheels and the currents
	const ADVF_NOTE_STUDENTS        ; Chuck's students
	const ADVF_NOTE_LUGIA_PASSES    ; Lugia rises beneath the boat
	const ADVF_NOTE_THEATRE         ; the rehearsal at the dance theatre
	const ADVF_NOTE_THEATRE_SHOW    ; the dance remembers what I have seen
	const ADVF_NOTE_BOTTLES         ; the bottles on Cherrygrove's shore
	const ADVF_NOTE_BOTTLES_COVE    ; the hidden cove and its last dusk
	const ADVF_NOTE_PARK            ; the cartographer's map and what is really there
	const ADVF_NOTE_WRECK           ; the wreck under Olivine's pier
	const ADVF_NOTE_WRECK_DONE      ; the stranded #mon, and Amphy's light
	const ADVF_NOTE_MORTAR          ; the training under the falls
	const ADVF_NOTE_MORTAR_DONE     ; the bout with Kiyo
	const ADVF_NOTE_ROUTE           ; the freight route to the Station
	const ADVF_NOTE_ROUTE_LOG       ; the route's logbook
	const ADVF_NOTE_RESCUE          ; the tank rescues
	const ADVF_NOTE_OUTLET          ; the lake's outlet, and what swims there
	const ADVF_NOTE_SMOKE           ; which way the pit's smoke leans
	const ADVF_NOTE_RING            ; the old burners' hearth in the forest
	const ADVF_NOTE_AWAKENING       ; the Album, presented
DEF NUM_FIELD_NOTES EQU const_value - 256

; Trade and legacy ownership evidence, indexed by the exact capture engine
; flags from Ho-Oh through Galarian Moltres. Sudowoodo's bit is unused.
DEF ADVF_LEGENDARY_ACQUIRED EQU 512
DEF LEGENDARY_ACQUIRED_BYTES EQU 2
DEF ADVF_LEGENDARY_MIGRATED EQU ADVF_LEGENDARY_ACQUIRED + LEGENDARY_ACQUIRED_BYTES * 8
DEF ADV_LEGENDARY_OFFSET EQU NUM_ADV_COUNTERS + ADVF_LEGENDARY_ACQUIRED / 8
assert ADVF_LEGENDARY_ACQUIRED % 8 == 0
DEF ADVF_WRECK_EGG_CLAIMED EQU 544
DEF ADVF_FIRE_KEEPSAKE_CLAIMED EQU 545
DEF ADVF_WELL_SLOWPOKE_CLAIMED EQU 546
DEF ADVF_COVE_HORSEA_CLAIMED EQU 547
DEF ADVF_SPROUT_LESSON_CLAIMED EQU 548
DEF ADVF_ARCHIVE_FOSSIL_CLAIMED EQU 549
DEF ADVF_THEATRE_LESSON_CLAIMED EQU 550
DEF ADVF_MORTAR_LESSON_CLAIMED EQU 551
DEF ADVF_STATION_GRIMER_CLAIMED EQU 552
DEF ADVF_TIDE_CACHE_CLAIMED EQU 553
DEF ADVF_PARK_HERACROSS_CAUGHT EQU 554
DEF ADVF_DRAGON_LESSON_CLAIMED EQU 555
DEF ADVF_WORLD_SOLO_WIN EQU 556
DEF ADVF_WORLD_LINK_WIN EQU 557
DEF ADVF_CUP_ZOOM_LENS_BOUGHT EQU 558
DEF ADVF_CUP_MACHO_BRACE_BOUGHT EQU 559
DEF ADVF_CUP_WHITE_HERB_BOUGHT EQU 560
DEF ADVF_CUP_POWER_HERB_BOUGHT EQU 561
DEF ADVF_CUP_EJECT_BUTTON_BOUGHT EQU 562
DEF ADVF_CUP_CLOAK_BOUGHT EQU 563
DEF ADVF_SAMMY_PRIZE_PENDING EQU 564

; what the Rainbow Feather shows (engine/events/field_notes.asm, hScriptVar)
	const_def
	const FEATHER_LOOK_SAME     ; the light has not changed since the last look
	const FEATHER_LOOK_INDOORS
	const FEATHER_LOOK_MORNING
	const FEATHER_LOOK_DAY
	const FEATHER_LOOK_NIGHT
	const FEATHER_LOOK_RAIN
	const FEATHER_LOOK_STORM

; the result of ringing a Sprout Tower bell (data/events/sprout_bells.asm, hScriptVar)
	const_def
	const SPROUT_BELL_WRONG
	const SPROUT_BELL_RIGHT_1
	const SPROUT_BELL_RIGHT_2
	const SPROUT_BELL_COMPLETE
	const SPROUT_BELL_DONE

; the Adventure Album's pages, one per adventure, in the order the album shows them (AdvAlbumPages, data/events/field_notes.asm)
	const_def
	const ADVALBUM_FEATHER
	const ADVALBUM_BELLS
	const ADVALBUM_ALPH
	const ADVALBUM_ECHOES
	const ADVALBUM_KURT
	const ADVALBUM_LOST
	const ADVALBUM_BEASTS
	const ADVALBUM_VIGIL
	const ADVALBUM_SEA
	const ADVALBUM_DRAGON
	const ADVALBUM_STATION
	const ADVALBUM_THEATRE
	const ADVALBUM_BOTTLES
	const ADVALBUM_PARK
	const ADVALBUM_WRECK
	const ADVALBUM_MORTAR
	const ADVALBUM_AWAKENING
DEF NUM_ADVALBUM_PAGES EQU const_value

; reward points: places where an adventure ends and a reward could be attached (data/events/rewards.asm). Every point is a no-op until the
; Rewards, Progression and Pacing Review (docs/rewards-hooks.md); nothing here gives anything.
	const_def
	const REWARD_NONE
	const REWARD_EMBER_ENTEI      ; Entei comes to the fire
	const REWARD_STORM_RAIKOU     ; Raikou crosses the hill
	const REWARD_COVE_SUICUNE     ; Suicune drinks
	const REWARD_QUIET_WATER      ; the water clears
	const REWARD_ECHO1_BELL       ; the bell is wrapped
	const REWARD_ECHO2_SHAPES     ; the three shapes rise
	const REWARD_ECHO3_WATER      ; the water runs in the trench (the pebble answers)
	const REWARD_ECHO4_SCALE      ; the first scale
	const REWARD_VIGIL            ; the Tin Tower dawn
	const REWARD_EUSINE_COVE      ; Eusine's morning at the cove
	const REWARD_LEGACY_DONE      ; the Dragon Legacy's festival
	const REWARD_ARCHIVE          ; the Archive answers
	const REWARD_SIGNAL           ; the Station's signal shut down
	const REWARD_WHIRL_LUGIA      ; Lugia rises beneath the player (a sighting: not a capture)
	const REWARD_THEATRE          ; the first performance at the dance theatre
	const REWARD_BOTTLES          ; a bottle sent from the hidden cove
	const REWARD_PARK             ; the cartographer's map corrected
	const REWARD_WRECK            ; the wreck emptied
	const REWARD_MORTAR           ; the training completed (Tyrogue stays Kiyo's existing gift until R5b)
	const REWARD_OUTLET           ; the released #mon seen swimming out at the lake
	const REWARD_AWAKENING        ; the Awakening's conclusion (Elm presents the Album)
DEF NUM_REWARD_POINTS EQU const_value
