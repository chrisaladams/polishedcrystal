SECTION "SRAM Bank 0", SRAM

sSaveVersion:: dw
sUpgradeStep:: db
sWritingBackup:: db ; 1 if we're saving, anything else if not.

sRTCStatusFlags:: ds 8

sLuckyNumberDay:: db
sLuckyIDNumber:: dw


SECTION "Save", SRAM

sOptions:: ds wOptionsEnd - wOptions

sCheckValue1:: db ; loaded with 99, used to check save corruption

sGameData::
sPlayerData::  ds wPlayerDataEnd - wPlayerData
sMapData::     ds wCurMapDataEnd - wCurMapData
sPokemonData:: ds wPokemonDataEnd - wPokemonData
sGameDataEnd::

sOptions3:: db

; The 392 bytes after sOptions3 ($ab84-$ad0b) were padding nothing reads or
; writes. The section ends here so the linker can place new records in them;
; "Save Checksum" stays at its address (layout.link and the asserts). A record
; placed there must check itself (a marker and checksum), as an older save's
; bytes there are whatever was left. See docs/sram-allocation.md.


SECTION "Save Checksum", SRAM

sSRAMAccessCount:: db
	assert sSRAMAccessCount == $ad0c, "SRAM access count has shifted."

sChecksum:: dw
	assert sChecksum == $ad0d, "Checksum has shifted."

sCheckValue2:: db ; loaded with 127, used to check save corruption

	; These need to remain constant. Otherwise, the game will fail to
	; recognize that a save exist.
	assert sCheckValue1 == $a007, "Save check value 1 has shifted."
	assert sCheckValue2 == $ad0f, "Save check value 2 has shifted."


SECTION "Backup Save", SRAM

sBackupOptions:: ds wOptionsEnd - wOptions

sBackupCheckValue1:: db ; loaded with 99, used to check save corruption

sBackupGameData::
sBackupPlayerData::  ds wPlayerDataEnd - wPlayerData
sBackupMapData::     ds wCurMapDataEnd - wCurMapData
sBackupPokemonData:: ds wPokemonDataEnd - wPokemonData
sBackupGameDataEnd::

sBackupOptions3:: db

; The 393 bytes after sBackupOptions3 ($bd84-$bf0c): padding, now free for the
; linker as above; "Backup Save Checksum" stays at its address.


SECTION "Backup Save Checksum", SRAM

sBackupChecksum:: dw
	assert sBackupChecksum == $bf0d, "Backup checksum has shifted."

sBackupCheckValue2:: db ; loaded with 127, used to check save corruption


SECTION "Link Battle Data", SRAM

sLinkBattleResults:: ds $c

sLinkBattleStats::
sLinkBattleWins::   dw
sLinkBattleLosses:: dw
sLinkBattleDraws::  dw

sLinkBattleRecord::
for n, 1, NUM_LINK_BATTLE_RECORDS + 1
sLinkBattleRecord{d:n}:: link_battle_record sLinkBattleRecord{d:n}
endr
sLinkBattleStatsEnd::


; Unused space after the backup save. Keep these totals on the cartridge
; across adventures. The layout of all existing save fields is unchanged.
SECTION "Link Card Records", SRAM

sLinkCardMarker:: ds 2
sLinkCardLifetime:: ds 3 * 3 ; wins, losses, draws, each a big-endian 24-bit count
sLinkCardYear:: ds 3 * 3
sLinkCardEnd::
	assert BANK(sLinkCardMarker) == BANK(sLinkBattleStats)

; Link Edition: Friend Battles (engine/link/friend_teams.asm), in bank 0's
; free space: after the second PokeDB part, and after the link card records.
SECTION "Friend Team 1", SRAM[$b14d], BANK[0]
sFriendTeam1:: ds FRIEND_TEAM_LENGTH
	assert sFriendTeam1 + FRIEND_TEAM_LENGTH <= $b200

SECTION "World Link", SRAM[$b1d5], BANK[0]
sWorldLink:: ds WORLD_LINK_LENGTH
	assert sWorldLink + WORLD_LINK_LENGTH <= $b200

; Each kept team's levels, for Unrestricted (engine/link/friend_teams.asm),
; in the gap after the World Link record. Cartridge lifetime, as the teams.
SECTION "Friend Team Levels", SRAM[$b1e9], BANK[0]
sFriendTeamLevels1:: ds FRIEND_LEVELS_LENGTH
sFriendTeamLevels2:: ds FRIEND_LEVELS_LENGTH


SECTION "Friend Team 2", SRAM[$bf24], BANK[0]
sFriendTeam2:: ds FRIEND_TEAM_LENGTH

SECTION "Link Card Players", SRAM

sLinkCardPlayerTag:: dw
sLinkCardPlayerCount:: db
sLinkCardPlayers:: ds LINK_CARD_ROW_SIZE * LINK_CARD_MAX_PLAYERS
sLinkCardPlayersEnd::
	assert BANK(sLinkCardPlayers) == BANK(sSRAMAccessCount)

SECTION "SRAM Hall of Fame", SRAM

sHallOfFame::
for n, 1, NUM_HOF_TEAMS + 1
sHallOfFame{02d:n}:: hall_of_fame sHallOfFame{02d:n}
endr
sHallOfFameEnd::


SECTION "SRAM Mail", SRAM

sPartyMail::
for n, 1, PARTY_LENGTH + 1
sPartyMon{d:n}Mail:: mailmsg sPartyMon{d:n}Mail
endr

sPartyMailBackup::
for n, 1, PARTY_LENGTH + 1
sPartyMon{d:n}MailBackup:: mailmsg sPartyMon{d:n}MailBackup
endr

sMailboxCount:: db
sMailbox::
for n, 1, MAILBOX_CAPACITY + 1
sMailbox{d:n}:: mailmsg sMailbox{d:n}
endr

sMailboxCountBackup:: db
sMailboxBackup::
for n, 1, MAILBOX_CAPACITY + 1
sMailbox{d:n}Backup:: mailmsg sMailbox{d:n}Backup
endr


SECTION "SRAM Battle Tower", SRAM

; Battle Tower data must be in SRAM because you can reset between battles
sBattleTowerChallengeState:: db ; current challenge progress status

sBattleTower::
sBT_CurTrainerAndSwap:: db

; Battle Tower trainers are saved here, so nobody appears more than once
sBTTrainers:: ds BATTLETOWER_STREAK_LENGTH

UNION
sBT_PartySelections:: ds PARTY_LENGTH
NEXTU
sBT_MonParty:: ds BATTLETOWER_PARTYDATA_SIZE
ENDU

; Repeat prevention
sBT_OTMonParties::
sBT_OTMonParty1:: ds BATTLETOWER_PARTYDATA_SIZE ; oldest
sBT_OTMonParty2:: ds BATTLETOWER_PARTYDATA_SIZE ; trainer before prev
sBT_OTMonParty3:: ds BATTLETOWER_PARTYDATA_SIZE ; previous trainer


SECTION "Box metadata", SRAM

for n, 1, NUM_BOXES + 1
sNewBox{d:n}:: newbox sNewBox{d:n}
endr
sNewBoxEnd::

for n, 1, NUM_BOXES + 1
sBackupNewBox{d:n}:: newbox sBackupNewBox{d:n}
endr


SECTION "PokeDB bank 1A",  SRAM

sBoxMons1A:: pokedb sBoxMons1A, MONDB_ENTRIES_A


SECTION "PokeDB bank 2A", SRAM

sBoxMons2A:: pokedb sBoxMons2A, MONDB_ENTRIES_A


SECTION "PokeDB bank 1B",  SRAM

sBoxMons1B:: pokedb sBoxMons1B, MONDB_ENTRIES_B


SECTION "PokeDB bank 2B", SRAM

sBoxMons2B:: pokedb sBoxMons2B, MONDB_ENTRIES_B


SECTION "PokeDB bank 1C",  SRAM

sBoxMons1C:: pokedb sBoxMons1C, MONDB_ENTRIES_C


SECTION "PokeDB bank 2C", SRAM

sBoxMons2C:: pokedb sBoxMons2C, MONDB_ENTRIES_C


; Link Edition: the adventure state record (constants/adventure_constants.asm),
; one copy beside each save copy, in the padding after its options. Both lines
; below are checked by asserts against the checksum that follows them.
;
; Lifetime: one adventure. It is written with every save and read back with
; the save it was written with: the save's checksum covers it (engine/menus/
; save.asm), so a copy whose record is from another save fails like any other
; corrupted copy and the other copy is used.
SECTION "Adventure State Record", SRAM[$ab84], BANK[1]

sAdventureState::
sAdventureMarker:: db ; ADV_STATE_MARKER once the record is complete
sAdventureVersion:: db
sAdventurePayload:: ds ADV_PAYLOAD_LENGTH
sAdventureStateEnd::
	assert sAdventureStateEnd <= $ad0c, "Adventure state record overlaps the save checksum."


SECTION "Backup Adventure State Record", SRAM[$bd84], BANK[0]

sBackupAdventureState::
sBackupAdventureMarker:: db
sBackupAdventureVersion:: db
sBackupAdventurePayload:: ds ADV_PAYLOAD_LENGTH
sBackupAdventureStateEnd::
	assert sBackupAdventureStateEnd <= $bf0d, "Backup adventure state record overlaps the backup checksum."
