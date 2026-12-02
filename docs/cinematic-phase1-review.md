# Cinematic Phase 1: first-pass review

Branch `claude/sleepy-ramanujan-kc278b`. **Emulator evidence** (PyBoy for capture and replay; SameBoy CGB-E for the scenes that were changed). Nothing here is physical-hardware validation. Three kinds of statement are kept apart: **automatic validation** (the staging checks in `qa/cine`: the script ran, its scene commands ran, expected actors drawn, no unexpected battle), **rendered artistic review** (a person-or-AI reading the captured frames; here: a six-frame strip of every scene, then close frames where something looked wrong) and **physical hardware validation** (none yet; see the hardware checklist).

## Totals

| | Scenes |
|---|---|
| Discovered (registry: 105 scripts using scene commands, 7 authored plus Shamouti = 112, and 36 movement set pieces added later) | 148 |
| Launched (a capture was produced) | 112 |
| Automatic checks: validated | 52 |
| Automatic checks: validated as an injected script (nothing in the game starts it) | 7 |
| Automatic checks: entered, a check failed | 37 |
| Automatic checks: not entered (staging blocker) | 8 |
| Authored recipes without automatic checks | 8 |
| Rendered review done (every launched scene: a keyframe strip) | 112 |
| Corrected | 10 (table below) |
| Accepted without modification | those marked *accepted* below: the scene is visible, plays out, and shows no confirmed problem |
| Awaiting a real review | the 12 not entered and the 34 entered scenes whose scene commands did not run: only text or the outcome of an unmet condition was seen (blockers named below) |

The 112 entries are what the source scan finds. Scripted visuals that use no `scene_*` command (plain `applymovement` sequences, battle intros, the Cable Club, ending credits) are **not** in the registry; they are listed under "Not in the registry" and are the largest remaining gap.

> The per-scene batch tables below were generated from the run before the callback-aware staging; `docs/cine-evidence/coverage.md` is the current run (52 validated, 37 entered, 8 not entered).

## Corrections made

| Item | Change | Evidence |
|---|---|---|
| L73 follower across connected maps | `SpawnFollowerBehind`: created on the tile the player came from, shown on the next step (visible again about 6 frames after the crossing instead of about 25); doors unchanged (the follower emerges behind the player); Lake of Rage and Cerulean Cape keep followers (L31) | commit 1ee6e7936; follower.connection before/after strips; lake_of_rage on PyBoy and SameBoy CGB-0/CGB-E/AGB, connections, static tests pass |
| L85 sprites over the text box | `InitSprite` runs the text-box coverage test at draw time (a wild resident rewrites its facing every frame, so hiding by facing failed); the test also read the wrong row variable | commit 126424266; route29.feather frames 430-480 before/after; the detector flags the pre-fix ROM and not this one |
| L86 incomplete Ho-Oh fixture | `slice0_dawn_scene_feather_and_notes` clears `EVENT_LYRA_ROUTE_29` and fails if Lyra is never on screen | commit 1ee6e7936; test passes |
| L71 bottle: Lyra entrance and departure | `scene_enter` from the right, a shock emote, the player turns and smiles as she runs 6 right and 3 down to the rock; same end state and flags | commit 5d6ed1704; bottle and cove tests pass; scene 15.0 s to 19.1 s |
| L76/L79 Ho-Oh dawn pacing, light, sound | pan 15 to 8 steps, Ho-Oh placed to be centred when the camera arrives, `scene_tint TINT_GOLD`, `playmapmusic` under the pan, cry at the reveal | commit c417b43e8; hidden player 17.5 s to 11.9 s; silence over 1 s 23.5 s to 3.5 s; SameBoy 30 sprites, 8 per line |
| Shamouti lighting | no daylight interlude between the guardians and the song (the flash returned to the starting light: tint re-applied); the clearing rises through a white tint and a pause; **L88 explained**: the 192 to 170 step was the text box (white) closing, not a palette step | commit 0b0b6f121; brightness series 900-1000: 172 (daylight) to 84 (storm) |
| L87 Alph scanline | new `scene_follower_away` used in the statue illusion: 12 to 10 sprites on a line (PyBoy), 10 on SameBoy | commit 0be27caae |
| New: Sprout Tower painting crash | `SproutTower3FPaintingScriptFar` named text in another bank; jumptext read garbage and the game jumped to map 0,0. Fixed with `text_far`; a static test now checks every text reference against the symbol banks (the only offender) | this commit; qa/tests/test_static.py `script_text_is_in_the_scripts_bank` |
| Detectors | `sprite-over-textbox` needs a white box interior (dark scenes were false positives: 15 flagged scenes, 13 false); `palette-not-restored` ignores scenes that end on another map | selftest 32/32; validated against the real L85 defect on the pre-fix ROM |
| L89 release record | `docs/release-2.0/checklist.md` now says the recorded candidate predates the Lake of Rage fix; the stable build of this checkpoint is recorded below | checklist, ledger |

## Batch 1 Shared engine / follower

| Scene | Entry | Automatic result | Rendered review | Note |
|---|---|---|---|---|
| `follower.connection` | authored | authored (no automatic checks) | keyframe strip read | corrected (engine): follower walks across connections, back in view about 6 frames after the crossing (was about 25) |
| `follower.door` | authored | authored (no automatic checks) | keyframe strip read | accepted: follower emerges behind the player after one or two steps |
| `follower.interaction` | authored | authored (no automatic checks) | keyframe strip read | accepted after L75/L78 fixes (earlier checkpoint) |
| `route29.feather` | authored | authored (no automatic checks) | keyframe strip read | corrected (L78, L85): no phantom step; no sprite over the text box |

## Batch 2 Early Johto and local adventures

| Scene | Entry | Automatic result | Rendered review | Note |
|---|---|---|---|---|
| `cherrygrove.bottle3` | authored | reviewed (phase 2/3) | keyframe strip read | corrected: Lyra runs in and races off visibly (B1/B2), reaction emotes; three bottles kept |
| `route29.dawn` | authored | reviewed (phase 2/3) | keyframe strip read | corrected: 8-step pan (was 15), warm gold sunrise, Ho-Oh centred, route music under the pan (silence 23.5 s to 3.5 s) |
| `route29.dawn.morning` | authored | authored (no automatic checks) | keyframe strip read | same script as route29.dawn; 06:00 variant measured the same as the default hour |
| `awakening.ElmAwakeningFar` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `field_notes.FieldBookFeather` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `kurt.KurtOvenFar` | interaction | validated | keyframe strip read | accepted |
| `kurt.WellEchoFar` | step-on | validated | keyframe strip read | accepted |
| `lost_found.LostFind` | interaction | entered | partial: only text or an early branch seen | target-label: LostFind did not run (a trigger earlier in the chain did, or nothing did) |
| `mortar.MortarSignFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_pulse / script path taken: Tra |
| `park.ParkCartographerFar` | interaction | validated | keyframe strip read | accepted |
| `rescue.OutletSeeFar` | step-on | validated | keyframe strip read | accepted |
| `rescue.RescueOpened` | interaction | validated | keyframe strip read | accepted |
| `rescue.RescueTank2Far` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_pulse / script path taken: Roc |
| `rescue.RescueTank3Far` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_pulse, scene_move / script pat |
| `route.RouteLamp1Far` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_restore / script p |
| `route.RouteLamp2Far` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_restore / script p |
| `sea.LighthouseWindowFar` | interaction | validated | keyframe strip read | accepted |
| `sea.LookoutFar` | interaction | validated | keyframe strip read | accepted |
| `sea.MirrorCommon` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash, scene_pulse |
| `sprout_bells.SproutBellCommon` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_pulse, scene_flash / script pa |
| `sprout_bells.SproutTower3FPaintingScriptFar` | interaction | entered | partial: only text or an early branch seen | corrected: crash (text read from the wrong bank) fixed; scene itself not entered by the staging (needs the feather) |
| `station.StationEntryFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash / script pat |
| `station.StationSwitchCommon` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash, scene_pulse |
| `station.StationTankOpened` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `theatre.TheatrePerformance` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `theatre.TheatrePerformanceBody` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `theatre.TheatreSolvedScene` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `tower.TowerLanceFar` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `tower.TowerLeverFar` | interaction | validated | keyframe strip read | accepted |
| `wreck.WreckFreedCheck` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `wreck.WreckLanturnFar` | interaction | validated | keyframe strip read | accepted |
| `wreck.WreckRustedPlateFar` | interaction | validated | keyframe strip read | accepted |
| `wreck.WreckShellderFar` | interaction | validated | keyframe strip read | accepted |
| `wreck.WreckSparkOne` | interaction | entered | partial: only text or an early branch seen | target-label: WreckSparkOne did not run (a trigger earlier in the chain did, or nothing di |
| `wreck.WreckSparkTwo` | interaction | entered | partial: only text or an early branch seen | target-label: WreckSparkTwo did not run (a trigger earlier in the chain did, or nothing di |
| `wreck.WreckStaryuFar` | interaction | validated | keyframe strip read | accepted |

## Batch 3 Johto historical and legendary

| Scene | Entry | Automatic result | Rendered review | Note |
|---|---|---|---|---|
| `BurnedTowerPast.FirePastBoyScript` | interaction | validated | keyframe strip read | accepted |
| `BurnedTowerPast.FirePastCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `BurnedTowerPast.FirePastSageScript` | interaction | validated | keyframe strip read | accepted |
| `BurnedTowerPast.FirePastTrainerScript` | interaction | validated | keyframe strip read | accepted |
| `DragonsDenPast.DragonsDenPastCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `FireTowerPast.FireRescueCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `IlexClearingPast.IlexClearingCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `IlexForestPast.IlexPastCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `SlowpokeWellPast.WellPastCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `SlowpokeWellPast.WellPastShaftScript` | interaction | validated | keyframe strip read | accepted |
| `WellHillPast.WellHillCelebiScript` | interaction | validated | keyframe strip read | accepted |
| `beast_ends.EnteiEndFar` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: BurnedTower1FHoleAndLadder, BurnedTower1FHoleAndLadder.Next,  |
| `beast_ends.RaikouEndFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash, scene_pulse |
| `bottles.CoveOldBottleFar` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `bottles.CoveOldSeeFar` | step-on | validated | keyframe strip read | accepted |
| `echoes.EchoesShrineCheck` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint / script path taken: Ilex |
| `echoes.FirePastEntryFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint / script path taken: Burn |
| `echoes.WellPastEntryFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint / script path taken: Slow |
| `echoes_fire.FireRescueCheckAllOut` | injected-script | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash, scene_place |
| `echoes_ilex.EchoIlexBellFar` | interaction | validated | keyframe strip read | accepted |
| `echoes_ilex.EchoIlexKilnFar` | interaction | validated | keyframe strip read | accepted |
| `echoes_scale.EchoScaleRinFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: none; not run: scene_begin, scene_tint, scene_pulse, scene_flash, sce |
| `echoes_well.EchoWellPushed` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_pulse, scene_flash |
| `echoes_well.EchoWellShaftFar` | interaction | validated | keyframe strip read | accepted |
| `ember_hollow.EmberCheckAllLit` | interaction | entered | partial: only text or an early branch seen | target-label: EmberCheckAllLit did not run (a trigger earlier in the chain did, or nothing |
| `ember_hollow.EmberSourceFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash, scene_pulse |
| `eusine_cove.EusineCoveFar` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `legacy.LegacyClairFar` | interaction | validated | keyframe strip read | accepted |
| `legacy.LegacyDemoRite` | interaction | validated | keyframe strip read | accepted |
| `legacy.LegacyTorchRight` | interaction | entered | partial: only text or an early branch seen | target-label: LegacyTorchRight did not run (a trigger earlier in the chain did, or nothing |
| `legacy.LegacyTorchSolved` | interaction | entered | partial: only text or an early branch seen | target-label: LegacyTorchSolved did not run (a trigger earlier in the chain did, or nothin |
| `legacy.LegacyTorchWrong` | interaction | entered | partial: only text or an early branch seen | target-label: LegacyTorchWrong did not run (a trigger earlier in the chain did, or nothing |
| `presence.EnteiSightingScript` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `presence.RaikouSightingScript` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `presence.SuicuneSightingScript` | injected-script | validated (injected script) | keyframe strip read | accepted |
| `quiet_water.QuietWaterFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: none; not run: scene_begin, scene_tint, scene_pulse, scene_end / scri |
| `rite.DragonLakeFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_pulse / script pat |
| `storm_hollow.StormPad4Far` | step-on | validated | keyframe strip read | accepted |
| `storm_hollow.StormSeeFar` | step-on | validated | keyframe strip read | accepted |
| `suicune_cove.CoveSuicuneFar` | interaction | validated | keyframe strip read | accepted |
| `tide_run.TideLugiaFar` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `vigil.TinTowerDawnVigilFar` | step-on | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_pulse, scene_pan,  |
| `whirl.WhirlGapFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_flash / script pat |
| `whirl.WhirlHallDoorFar` | interaction | validated | keyframe strip read | accepted |
| `whirl.WhirlHallPoolFar` | interaction | validated | keyframe strip read | accepted |

## Batch 5 Movie campaigns (Mewtwo, Unown, Voice of the Forest) and Kanto

| Scene | Entry | Automatic result | Rendered review | Note |
|---|---|---|---|---|
| `CeruleanCaveB1F.CeruleanCaveCloneBattle` | interaction | validated | keyframe strip read | accepted |
| `IlexForest.IlexForestIronMaskScript` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: IlexForestMarauderPrizeScript, IlexForestMarauderPrizeScript. |
| `IlexForest.IlexForestSammyScene` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: IlexForestMarauderPrizeScript, IlexForestMarauderPrizeScript. |
| `OaksLab.Oak` | interaction | validated | keyframe strip read | accepted |
| `PalletTown.CameoAshScript` | interaction | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `PokemonMansionB1F.PokemonMansionDiary` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_begin, scene_pulse, scene_tint, scene_place, scene_shadow, scen |
| `RuinsOfAlphInnerChamber.HaleStatueScript` | interaction | validated | keyframe strip read | corrected: follower put away for the crowded illusion (12 to 10 sprites on a line) |
| `RuinsOfAlphResearchCenter.RuinsOfAlphResearchCenterMollyScript` | interaction | validated | keyframe strip read | accepted |
| `alph.AlphGlyphWallScriptFar` | interaction | validated | keyframe strip read | accepted |
| `alph.AlphHumSpotScriptFar` | interaction | validated | keyframe strip read | accepted |
| `archive.AnnexTableFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_pulse, scene_flash |
| `archive.ArchiveAnswerFar` | interaction | validated | keyframe strip read | accepted |
| `archive.ArchiveHumStoneFar` | interaction | entered | partial: only text or an early branch seen | scene-commands: ran: scene_end; not run: scene_begin, scene_tint, scene_restore / script p |
| `archive.ArchivePedestalFar` | interaction | validated | keyframe strip read | accepted |
| `archive.ArchiveRoadFar` | step-on | validated | keyframe strip read | accepted |

## Batch 6 Orange Islands, Power of One

| Scene | Entry | Automatic result | Rendered review | Note |
|---|---|---|---|---|
| `shamouti.power_of_one` | interaction | reviewed (phase 2/3) | keyframe strip read | corrected: storm stays dark after the guardian flash, no daylight interlude, clearing eases up; L88 explained (text box) |
| `BeautifulBeach.OrangeCrewRudyScript` | interaction | entered | partial: only text or an early branch seen | completed: the script was still running or never began before the capture ended |
| `FireIslandRoof.FireIslandBeacon` | interaction | validated | keyframe strip read | accepted |
| `IceIslandRoof.IceIslandBeacon` | interaction | validated | keyframe strip read | accepted |
| `LightningIslandRoof.LightningIslandBeacon` | interaction | validated | keyframe strip read | accepted |
| `RockyBeach.OrangeCrewDannyScript` | interaction | validated | keyframe strip read | accepted |
| `RockyPeak.RockyPeakSummitScript` | step-on | not entered | no scene seen: staging blocker | entered: script labels seen: none |
| `ShamoutiHouse.OrangeLeagueDrakeScript` | interaction | validated | keyframe strip read | accepted |
| `ShamoutiShrineRuins.ShamoutiShrineKeeper` | interaction | validated | keyframe strip read | accepted |
| `ShamoutiShrineRuins.ShamoutiShrineRuinsLawrenceScript` | interaction | validated | keyframe strip read | accepted |
| `ValenciaHouse.OrangeCrewLuanaScript` | interaction | entered | partial: only text or an early branch seen | completed: the script was still running or never began before the capture ended |
| `WarmBeach.OrangeCrewCissyScript` | interaction | validated | keyframe strip read | accepted |
## Not in the registry (discovered, not reviewed)

The registry finds scripts that use the `scene_*` commands. Scripted visuals written with plain commands are not found by it. A source count (not a review): 121 map files use `applymovement`, 143 use emotes, fades or screen shake. The movement-heavy ones, most likely to hold set pieces, are: AzaleaGym(30) BurnedTowerB1F(7) CeruleanCape(10) CherrygroveCity(13) CinnabarLab(14) CopycatsHouse2F(20) DragonShrine(9) ElmsLab(32) FastShip1F(10) IlexForest(36) KurtsHouse(6) LancesRoom(10) LavenderTown(8) MahoganyMart1F(6) NewBarkTown(9) OlivinePort(7) PokeCenter2F(8) Route10North(8) Route22Past(15) Route29(6) Route32(14) Route42(7) Route43Gate(8) SeafoamIslandsB4F(10) TeamRocketBaseB1F(16) TeamRocketBaseB2F(20) TeamRocketBaseB3F(8) TinTower1F(14) VermilionPort(6) (counts are `applymovement` lines). **Blocker:** each needs its own staging (the generated launcher starts from a trigger and a `scene_*` goal); none was reviewed in this pass. Also unreviewed: battle intros, Cable Club animations, the credits, the Hall of Fame, Fly, the Game Corner and other engine animations (`engine/movie`, `engine/events`), which are not scripts.

## Blockers on the registered scenes

* **8 not entered** (was 12; staging now also meets the map callback's own conditions for objects it hides): `awakening.ElmAwakeningFar`, `beast_ends.EnteiEndFar`, `bottles.CoveOldBottleFar`, `field_notes.FieldBookFeather`, `tide_run.TideLugiaFar`, `tower.TowerLanceFar`, `wreck.WreckFreedCheck`, `RockyPeak.RockyPeakSummitScript`. Earlier list, for the record: `awakening.ElmAwakeningFar`, `beast_ends.EnteiEndFar`, `bottles.CoveOldBottleFar`, `eusine_cove.EusineCoveFar`, `field_notes.FieldBookFeather`, `tide_run.TideLugiaFar`, `tower.TowerLanceFar`, `wreck.WreckFreedCheck`, `IlexForest.IlexForestIronMaskScript`, `IlexForest.IlexForestSammyScene`, `PalletTown.CameoAshScript`, `RockyPeak.RockyPeakSummitScript`. The staging reached the map but a condition decided by a menu, a returned value or a multi-stage story state kept the scene commands from running. Each bundle names the script path that ran (`script path taken`).
* **37 entered, scene commands did not run or a check failed** (the three newly entered, Pallet's Ash cameo among them, still miss their final branch): the same causes. For these only text or an early branch was seen, so they are **not** counted as reviewed scenes.
* **Battle-ending scenes** (Orange Crew, Molly, Lawrence, Drake): the fixture's level-10 Totodile loses and whites out, so the part after the battle is the white-out, not the story ending. A stronger fixture party is needed to review what follows.
* The player-hidden spans of 8 to 26 frames in menu-driven scenes (cup picks) are battle transitions.

## Remaining technical defects

* **L73 (doors)**: the follower still re-creates under the player at a door and shows after one or two steps. Reads as emerging from the door; left as is.
* **L77**: not reproduced as a white flash. Observed instead: an NPC in tall grass is drawn with a grass overlay in the NPC's own colour (Lyra's is orange-red; the player's is green). Probably intended by the engine's sprite-priority design; the owner may want a green overlay for NPCs. Recorded as L90.
* **L74**: followers have no collision by design (`IsNPCAtCoord` skips them); not reproduced.
* **`follower-on-player`** (15 scenes): the follower is drawn on the player's own tile, which costs sprites but is not visible; not corrected centrally because hiding it at the player's tile risks removing it mid-step.
* **Test failures present before this work** (also on the Phase 2 ROM): `test_save.corrupted_primary_save_recovers_from_backup` (the test calls `Game.save_sram`, which the PyBoy wrapper lacks) and `test_wild_density.wild_density_habitats` ("only 2 of 7 Water types met on land stood by the water"). Both are outside cinematics and are recorded as L91 and L92.
* Dawn and Shamouti were improved, not finished: Ho-Oh and Lugia are still small sprites on grass; reserved for Phase 2.

## Hardware resources

PyBoy and SameBoy readings of the scenes changed in this pass (sprites at most, on one scanline at most, frames missed): bottle 18/5/0, dawn 30/8/0, Shamouti 40/8/0 (was 10 on a line), Alph illusion 40/10/0 (was 12 on PyBoy), follower.connection 21/6/0. **No scanline above 10 on SameBoy in these five; one known 40-of-40 OAM peak** (Shamouti, 34 frames of earthquake and flash, thunderstorm weather uses about 20 sprites). The other 107 scenes were measured on PyBoy only (shadow OAM per scanline, not rendered): all at or under 10 except the Alph case fixed above. Not measured: VRAM, WRAM, ROM bank headroom per scene (free ROM 2,005,028 bytes at this build).

## Emulator and fixture limits

* Staging is injected (see each bundle); a validated scene is not proof a player reaches it that way.
* The text-box detector is pixel based; the follower and palette detectors are heuristics.
* Audio is PyBoy's or SameBoy's rendering, not a console's. No scene was checked on hardware.
* The default fixture is a new game with a level-10 Totodile.

## Stable build of this checkpoint

Default `polishedcrystal-3.2.3.gbc` SHA-1 `6a390fe472c360c9c1135151e6b2820b57dbe41e`; Faithful (clean worktree build) `1744143304a5da2576efa73cc7c0770553b68157`; free ROM 2,005,028 bytes. General regression on PyBoy: 141 pass, 1 fail, 1 error, 1 skip; the failure and the error are the two pre-existing tests above (identical on the previous ROM). Lake of Rage on PyBoy and SameBoy (CGB-0, CGB-E, AGB), every map connection crossed on foot, the static checks and the bottle, cove and slice-0 stories pass. Anime event checks (27) on Ben's save: 26/27 once `test_cinematic` was corrected (see L93); `utils/wild_mons/test_wild_mons.py` fails on the Phase 2 ROM too (L92). Release patches (BPS) were not regenerated.

## Recommended signature cinematics for Phase 2

1. **Shamouti, THE POWER OF ONE**: scale and presence of the guardians and Lugia; the build-up is already strong.
2. **Route 29 dawn and Ho-Oh**: now a warm sunrise with music; the flight itself (one pass, a real reveal) is still the camera moving past a standing sprite.
3. **Cerulean Cave Mewtwo and the Pokémon Mansion diary** (Mewtwo Strikes Back), **Ruins of Alph statue and Research Center** (Spell of the Unown), **Ilex Forest Marauder and Sammy** (Voice of the Forest; not yet enterable by the staging).
4. **The three beast sightings** (Ecruteak) and **Suicune's cove**: strong frames, a place to give each legend its own identity.
5. **The Celebi past scenes** (five near-identical tint, fade and map change formulas): the clearest repetition in the game.

## Addendum: movement set pieces added to the registry

Discovery now also registers any script with four or more `applymovement` lines and no scene command (the large unregistered group above). That adds **36** entries (registry now 148). Scene ids are now read from the map header order (14 of them could not launch before). Result of the same generated staging and checks: 22 entered, 8 not entered, 6 validated. A keyframe strip of every one was read.

* **No new defect found.** Seen: the Misty date interruption, the Cherrygrove guide, Kurt, the Violet City Earl, the ferry gate scenes and Vermilion's Lawrence all play out with natural staging for this pass.
* **Battle-triggered scenes** (the rival at Cherrygrove and the Plateau, Cianwood's Suicune and Eusine, Cinnabar's Celebi, Moltres, the Rocket boss, Giovanni, the Route 10 and Seafoam Lawrence encounters, the Azalea Gym cart) reach their battle and the level-10 fixture loses; what follows them was not reviewed.
* **Did not start or showed no action** (Battle Tower, Dragon Shrine, Elm's cop, Lance's room, Mahogany Mart, Tin Tower Suicune, Mount Moon's Clefairy dance, Copycat's house, Route 22 Past): the staging reached the map but not the branch; blockers are as for the scene-command group (menus, returned values, multi-stage story state).
* The remaining 85 or so movement lines in scripts with fewer than four are still unregistered.

## Addendum: strong party, post-battle sequences, engine animations and curated set pieces

Evidence level: emulator only (PyBoy; contact sheets every 0.75 s, `launch --full` bundles). No hardware validation. Commit 4528d04f7 and later.

* **Strong test party** (`party='strong'`, state `newgame_strong`): six level-100 Pokémon, 999 HP, 30 PP, moves from `STRONG_MOVES`; the existing `qa.gb.autobattle` plays battles with logged presses, so runs replay. It does not change gameplay difficulty. It still loses to cup/post-game foes at L160 to L179, so those scenes stay blocked.
* **Post-battle sequences:** 12 battle-triggered scenes were captured through the battle and reviewed afterwards. No defect found.
* **Engine animations, one capture per implementation:** Fly out/in (`engine.fly_from`, `fly_to`, `fly_full`), Hall of Fame, Card Flip, Unown puzzle, credits (plays to THE END), heal machine. One defect, **corrected**: the follower stayed on screen during the Fly animation (`callasm RemoveFollower` added before `FlyFromAnim`, `engine/events/overworld.asm`). Not captured: Cable Club/trade (needs the link harness), evolution, the wild-battle intro. No Game Corner slot machine exists in this build.
* **Short movement scripts:** 45 candidates were screened. 16 real set pieces were registered (`CURATED` in `qa/cine/registry.py`); ordinary NPC movement was not.
  * **Reviewed from frames, no defect:** Olivine Lighthouse Jasmine, Dark Cave Falkner (the cave is dark without Flash, as designed), Olivine rival, Rocket Base rival, Sprout Tower 3F rival, Dragon's Den Clair (TM59 gift). The "Aaaaaaa" player name is the fixture's.
  * **Launched and entered, not yet reviewed from frames:** Elm's ticket, Mr. Pokémon's/Oak, Mount Moon rival, Radio Tower 5F boss, Route 34 Lyra, Azalea rival 2, New Bark Lyra (intro and final), Elm's lab Lyra battle, Day Care grandma. Automatic checks passing does not make them reviewed.
* **Remaining blockers:** Rudy/Luana cup loops, Lance's room, Tin Tower Suicune, awakening, the six whiteout battle scenes (foes above L100), Cable Club/trade, evolution, wild-battle intro.

## Final closure of Phase 1

Evidence is emulator-only (PyBoy 2.9; SameBoy cross-checks from earlier batches). Contact sheets every 0.75 s were read for every scene named "reviewed" below, with `launch --full` bundles (every frame, audio) behind them. Nothing here says how a scene looks or sounds on a physical Game Boy Color. A scene that merely launched is not counted as reviewed.

### Test-only battle assistance
`python3 -m qa.cine launch ID --assist` keeps the foe at 1 HP and the lead at full HP while the existing auto-battle plays. Every write is a logged injection, so the run replays. The first use is marked in the bundle ("TEST-ONLY battle assist on"). The game's own faint, victory text, rewards, flags and the scripts after the battle run unchanged; no trainer, level or rule is altered. The ROM is never touched.

### Reviewed from frames in this closure (no defect found unless stated)
| Scene | Fixture | What was seen |
|---|---|---|
| Elm's ticket (`story.elm_ticket`) | flags, scene id placed | Elm, the S.S. Ticket, Lyra running in and announcing her challenge. The earlier generated capture never entered the script; it was unusable and was replaced |
| Mr. Pokémon's / Oak, Day Care grandma, Lyra intro, Elm's lab Lyra battle, Route 34 Lyra, Azalea rival 2 | existing captures | dialogue, entrances/exits and battle intros read. The black figure in Elm's lab is the lab scientist seen from behind, not a defect. The rival's name shows as "???" because the fixture never names the rival |
| Mount Moon rival, Radio Tower 5F boss, New Bark Lyra farewell | `--assist` (foes L143 to L165) | complete post-battle sequences: rival's confession and walk away, the Director's talk and key item, Lyra's goodbye and leaving |
| Giovanni's cave past (L160), Plateau rival Lyra (L171), Route 22 Past arrival (time travel, Silver, Giovanni), Moltres, Zapdos, Articuno | `--assist` where a battle occurs | whole sequences |
| Lance's room (`story.lances_room`) | door scene skipped, walk-up played, `--assist` | Lance's challenge, battle, Oak and Mary, the interview interruption, Hall of Fame arrival |
| Tin Tower 1F (`story.tin_tower_suicune`) | real warp from the Bellchime Trail, `--assist` | the three beasts, Suicune battle (L40), Eusine and the Sages |
| Rudy cup, Luana cup (`story.cup_rudy`, `story.cup_luana`) | Mystic Ticket flag, cup party, menu picks by logged presses, `--assist` | title card, rules, party picker, round tints, badge, the next-lead text |
| Elm's Awakening presentation (`story.elm_awakening`) | script injected | album speech, gold tint, white pulse, reward |
| Wild battle introduction (`engine.wild_intro`) | injected `loadwildmon`/`startbattle` | transition, send-out, first turn |
| Evolution (`engine.evolution_after_battle`) | experience placed, natural battle and level-up | readable text, silhouette, Croconaw reveal |
| Trade animation (`engine.trade_animation`) | injected NPC trade (the link trade uses the same `TradeAnimation`) | cable animation, both Game Boys, Machop reveal |
| Cable Club | `utils/linktest` with the repository's two-emulator cable and a v11 save on both sides | both sides reached the Trade Center through the real desk and cable: "Please come in", 0 setup errors. Only the end-state screenshot was kept; the desk was not frame-reviewed |

### Fixture findings, not game defects
* A `teleport` into a map does not start that map's arrival scene correctly: Tin Tower's and Route 22 Past's first player movement never completed. Entering by the real warp (`story.tin_tower_suicune`, `story.route22_past`) fixed both. The same stall appears on the build before Phase 1 (`5291713b8`), so it is not a regression.
* The evolution routine called straight from the overworld draws a garbled text box (identical on the pre-Phase-1 build). Through the natural path (a battle level-up) the text box is correct. Not a game defect.
* Elm's lab: the arrival scene must be disarmed before the map loads (the scene id goes in first).

### Corrections made in Phase 1 closure
None beyond the Fly follower fix recorded earlier: no new confirmed technical defect and no obvious basic presentation problem was found in the scenes above.

### Remaining blockers and limits
* Cable Club desk, trade desk and the live link battle were not frame-reviewed; the link harness only keeps an end-state screenshot (the uploaded v10 saves cannot boot on this build without the save upgrader's profiles).
* The door-lock scene at the start of Lance's room was skipped by the fixture (an `earthquake` script stalled with the player on the entry tile); it was reviewed in earlier batches only as launched.
* Not reviewed: evolution by stone/Hall of Fame variants, individual Pokémon, cosmetic variants, per-trainer battle intros.

### Validation and stable build (closure)
* **ROM:** default `polishedcrystal-3.2.3.gbc`, SHA-1 `eede6eeae76a48e43c08748529e3d7cc42326723`, built from commit `cd7442497`. Every commit after it (`Route 22 Past arrival fixture`, the closure docs) changes only `qa/` and `docs/`, not the ROM. Faithful was not rebuilt in the closure; the last recorded Faithful hash above predates the Fly change.
* **General regression (PyBoy, run once):** 144 runs, **141 pass, 1 fail, 1 error, 1 skip**, identical to the previous baseline. The failure (`test_wild_density.wild_density_habitats`: "only 2 of 7 Water types met on land stood by the water") and the error (`test_save.corrupted_primary_save_recovers_from_backup`: `Game` has no `save_sram`) are the two pre-existing items already in the ledger (L92); the skip is the unavailable Gearboy backend. No regression.
* **Fly follower correction:** verified by the `engine.fly_full` capture (the follower is put away before the take-off) and by the unchanged regression result. Nothing else in the ROM changed in the closure; every other change was to `qa/cine` and docs.
* Not run this closure: SameBoy, the full link battle suites, physical hardware.

## Prioritized inventory of signature cinematics recommended for Phase 2 (proposals, not decisions)
1. **Shamouti, THE POWER OF ONE** (ledger S1 to S5 in its review): fade from the storm straight into the song's blue, a held beat on Lugia, the guardians shown once in colour, and the unexplained `scene_end` light step. The strongest build-up, with the weakest payoff.
2. **Route 29 dawn and Ho-Oh**: the reveal still has the camera passing a standing sprite; one real flight would make it a signature.
3. **The Celebi past scenes** (five near-identical tint, fade and map-change formulas, plus the Route 22 Past arrival): the clearest repetition; give each its own identity.
4. **Tin Tower, the three beasts and Suicune** (reviewed in this closure: functional, the beasts leave by a sound and a hop) and the **Ecruteak sightings and Suicune's cove**: each legend should get its own light and music.
5. **Lance's room and the Hall of Fame** (reviewed: dialogue-heavy, the battle intro is the standard transition): the champion fight is the place for one memorable image.
6. **Cerulean Cave Mewtwo and the Mansion diary, Ruins of Alph (statue and Research Center), Ilex Forest Marauder and Sammy**: the movie campaigns; Ilex is still not enterable by the staging.
7. **Lyra's farewell at New Bark** and **the Plateau rival fights** (reviewed: warm, plain staging): the emotional payoffs of the rival thread.
8. **Orange Crew cups** (Rudy's per-round tint is a good start; Luana's and the others reuse text and a menu).
