# Anima_nel overworld artwork migration

Status: **analysis checkpoint; no purchased art has been imported and the ROMs are unchanged.** Atlas progress, large-sprite findings and the native-size design are in `docs/anima-native-sizes.md`.
Reversible checkpoint: tag `pre-anima-migration` (commit `8209cc580`, the last commit before this work).

The owner chose to move the Gen 1 and Gen 2 follower art to the purchased Anima_nel GBC collection
(`GBC_POKEMON_WORLDWIDE`, `GBC_POKEMON_WORLDWIDE_GEN2` updated, `CELEBI UPDATE`, `3 pokemons color correction`).
This note records what the archives contain, what blocks a faithful import, and the tooling added so far.

## Licence and privacy (blocking)

- Gen 1 pack: "Full and Free Pack": commercial and non-commercial use and modification are allowed;
  **distributing or selling the assets directly (even modified) is not**; not for NFT/metaverse/AI projects.
- Gen 2 pack: "Free version": **non-commercial only**, no resale or redistribution, even modified.
- `chrisaladams/polishedcrystal` is a **public** repository (checked with the GitHub API). A converted sprite sheet is a
  modified copy of the asset, so neither the archives nor converted PNGs/2bpp can be committed or pushed.
- Implemented so far: the archives are extracted outside the repository (`/root/private_art`, mode 700); `gfx/followers_private/`
  is git-ignored; the Makefile builds `gfx/followers/<name>.2bpp` from `gfx/followers_private/<name>.png` when that file exists
  and from the tracked sprite otherwise. With no overlay the build is identical to before (checked with `make -n`).
- Consequence: a ROM built with the overlay must not be published either (it embeds the art). Public releases need the
  tracked art, or the repository and releases must be private. This needs an owner decision.

## What the archives contain

All four archives extract fully with `unrar` (7-Zip 23 fails on part of two of them with "Unsupported Method" and silently
leaves 0-byte files; do not use it).

- `POKEMON 1..8.png`, 1536 px wide: Gen 1 is 480 px tall (30 rows of 16 px cells), Gen 2 is 352 px (22 rows). Sheets are:
  1 normal with highlight, 2 normal without highlight, 3 shiny with highlight, 4 shiny without highlight, 5-8 the same four
  standing in grass. Sheets 2 and 4 share their layout cell for cell in Gen 1 (alpha identical); in Gen 2 they differ in places.
- Without highlight, 152 of 182 Gen 1 blocks and 115 of 127 Gen 2 blocks use exactly three colours (outline plus two), which fits
  the game's black outline + light + dark model (`OverworldMonIconColors`). A few have four and need a decision.
- Flying, Surfing and Flash sheets are untouched, reserved for the living-world update.
- The Celebi update (128x80) and colour correction (256x96, Eevee/Raikou/Pinsir-sized) are single small RGBA sheets.

## Layout (found by inspection)

The sheet is not a uniform grid and not in Pokédex order:

- 2-row block, 8 cells wide: row r = down x4 | left x4, row r+1 = up x4 | right x4 (the right frames mirror the left ones).
- 1-row block, 8 cells wide: down x2, up x2, then four side frames.
- Large Pokémon (Venusaur, Charizard, Blastoise ...) have 32 px side views spread over neighbouring cells and no 16x16 up
  view; they are **not compatible with the six-frame 16x16 format** and would keep their current sprite.
- Pokémon are grouped into bands (two-row families first, then one-row), so identity cannot be taken from position.

`utils/followers/anima/blocks.py` finds the regular blocks (178 in Gen 1, 127 in Gen 2 at mirror threshold 0.5, a few of them
false splits), `frames.py` gives their frame cells and `gallery.py` renders a gallery for naming them. A shape-only automatic
match against the existing followers was tried and rejected (about a quarter correct), so species still have to be named by hand
into an atlas (committed: names and cell coordinates only), then checked side by side with the current sprites.

## Remaining plan

1. Owner decision on the licence/privacy issue above and on large sprites staying as they are.
2. Name every regular block (about 250 entries), flag large and ambiguous ones as exceptions.
3. Convert to `gfx/followers_private/<name>.png`: frames 0-1 down, 2-3 up, 4-5 left, outline = black, the two body colours =
   light/dark; shiny sheet 4 gives the shiny colours; apply the Celebi update and colour correction.
4. Pick or add `PAL_MON_*` colours for the new normal/shiny pairs in `data/pokemon/overworld_icon_pals.asm`.
5. Contact sheet, then the follower suite, wild Pokémon tests, grass/water checks, cinematic regressions, Ho-Oh and Shamouti
   birds (their generated art stays as committed), both ROM variants, checksums.

Checksums at the checkpoint (unchanged by this commit): default `7680bfad07ba7d5e0677c7e917bef2cba1fd1cae7ebebfa16c8185412404cc0c`,
Faithful `786d3e423708a5d767e964f85fb472babdffab3ba74a65b1e06265db5167cc11`.

## Migration status (December 3, 2026)

The "not in Pokédex order" statement above was refined: the sheet **is** in Pokédex order, in reading order, as bands of two
rows with 12 eight-column slots per band (some slots hold tall 16x32 frames). That allowed an automatic alignment instead of
hand naming.

Tools (all in `utils/followers/anima/`, none contain art):

- `align_dex.py`: monotone dynamic-programming alignment of slots to Pokédex order, scored by silhouette IoU against the existing sprite.
- `build_regular.py`: converts a slot only if its similarity is at least 0.78 or it is listed in `regular_overrides.json`
  (slots verified by eye), the block is a regular 16x16 one-row/two-row block, and the slot is isolated (tall frames excluded).
  `--write` writes `gfx/followers_private/<name>.png` (git-ignored) and `atlas_regular.json` (names, cells, similarity).
- `contact.py`, `groups.py`, `verify_regular.py`: contact sheets and tracked-versus-overlay side-by-side galleries (private output).

Coverage: **113 of 251 species converted** (72 Gen 1, 41 Gen 2); every one checked by eye on side-by-side sheets.

- Gen 1: bulbasaur, butterfree, caterpie, charmander, charmeleon, clefable, clefairy, cubone, ditto, dragonair, drowzee, ekans, farfetch_d, fearow, gastly, gengar, golduck, golem, graveler, grimer, growlithe, hitmonchan, hitmonlee, hypno, ivysaur, kabutops, kadabra, kakuna, krabby, lickitung, machop, magmar, magnemite, magneton, mankey, marowak, meowth, metapod, muk, nidoran_f, nidoran_m, nidorino, oddish, omanyte, omastar, paras, pidgey, pikachu, pinsir, poliwag, poliwhirl, poliwrath, primeape, psyduck, raichu, rattata, rhyhorn, scyther, seel, shellder, slowpoke, spearow, squirtle, tentacool, tentacruel, venonat, victreebel, vulpix, wartortle, weedle, weepinbell, zubat
- Gen 2: aipom, azumarill, bayleef, blissey, cleffa, corsola, croconaw, cyndaquil, flaaffy, gligar, granbull, heracross, hoppip, igglybuff, jumpluff, larvitar, ledian, magby, magcargo, marill, miltank, natu, phanpy, piloswine, quagsire, remoraid, scizor, shuckle, skiploom, slugma, smeargle, sneasel, snubbull, spinarak, sunflora, swinub, togepi, togetic, totodile, tyrogue, xatu

Not migrated (138 species, they keep their existing sprites, nothing is lost): tall (16x32) and wide (W1) species, large or
irregular layouts (for example Venusaur, Blastoise, Nidoqueen/king, Ninetales, Golbat, Arcanine, Alakazam, Machamp, Dewgong, Onix,
Kingler, Rhydon, Kangaskhan, Tauros, Dragonite, Gyarados and the Gen 2 tall forms), Unown letters, slots with a low alignment
score, and regional forms. The tall ones need atlas `BIG` frame rectangles and `make_large.py`; that is the remaining work and
is a proposal, not done. Gen 2 identification is only partially verified beyond the similarity threshold.

Evidence (emulator only, PyBoy; no hardware validation), overlay builds (private, **must not be published**):

- standard overlay ROM `56510ed2630e33165d40ade90b0c6ced88c28bf89cce949c0248cb637ba8a023`
- hybrid (`make obj16`) overlay ROM `cad40a35561b912e99a45d1a95fd0bf98bffaf0e8c5edd6dfa5e4af4727c6ccb`
- footage (Pikachu, Bulbasaur, Gengar leads on Route 29, both variants) and the old/new gallery live outside the repository in
  `/home/user/private_footage/anima/`.
- Public no-overlay builds are unchanged by this work (the overlay is git-ignored and absent from a clean checkout).

## Migration status, final checkpoint (December 3, 2026)

> **Superseded.** This section records the earlier 219/32 checkpoint. The authoritative, final numbers (234 of 251, 17 exceptions) are in *Final stable checkpoint* at the end of this document; the exception list below is the old one.

Coverage after this checkpoint: **219 of 251 species migrated**, 32 unchanged (listed individually below).

- 177 regular 16x16 species (including the Celebi update): `utils/followers/anima/build_regular.py` and `build_native.py` write the overlay PNGs into the git-ignored `gfx/followers_private/`.
- 43 native-size species, rendered through the existing large-actor allocator with `make_large.py` (nothing is scaled; each frame is an exact rectangle of cells): aerodactyl, alakazam, ampharos, arbok, arcanine, articuno, blastoise, charizard, crobat, dewgong, dodrio, doduo, dragonite, entei, exeggcute, exeggutor, feraligatr, furret, golbat, houndoom, kangaskhan, lapras, machamp, mantine, meganium, mewtwo, moltres, nidoking, nidoqueen, ninetales, persian, raikou, rapidash, rhydon, snorlax, steelix, suicune, tauros, typhlosion, tyranitar, ursaring, venusaur, zapdos.

Tools added in this checkpoint (names and cell coordinates only, no artwork): `native_spec.py` (hand-curated layouts), `build_native.py`, `orient.py`, `verify_native.py`, `cmpslot.py`, `gallery_all.py`, `exceptions.json`, `atlas_native.json`. `frameseg.py` (automatic frame segmentation) proved unreliable and is kept only as a record.

Fixes found while completing the migration:
- **Orientation.** Side rows face either way per species on the sheet. `orient.py` compares each left frame with the tracked sprite's left frame (mirrored versus unmirrored overlap) and flips the overlay when the mirror matches better. This corrected the 64 species that were mirrored in the previous overlay. `make_large.py` applies the same test to native frames.
- **Shade polarity.** The game palettes were chosen for the tracked artwork, so the overlay swaps the two body shades when its majority shade differs from the tracked sprite.
- **Charizard / Rapidash side frames.** The 2x2 side rectangles covered two stacked views; they are 2x1 now (the second row faces the other way). Horizontal tile-column trimming centres narrow frames in wide rectangles.
- Misdreavus used the wrong row; Nidorina has no tracked follower sprite so it stays unchanged; Donphan and Kingdra layouts were uncertain and were withdrawn.

Colour and palettes (stated plainly): the Celebi update sheet has the same alpha as the main sheet and its shade partition agrees with the main sheet's first pose (1.00 for Exeggutor, Exeggcute and Pinsir, 0.91 for Raichu), so no separate colour correction was applied beyond the polarity swap. The update covers four poses only. Normal and shiny palette pairs are the existing per-species pairs with polarity aligned; shiny palettes were not re-derived. Proposal for the owner: a per-species palette review pass, since the shiny pairs were tuned for the old artwork.

### Species left unchanged (individual reasons)

- sandshrew: up walk frame missing in the sheet (4 of 6 frames)
- sandslash: only 3 of 6 required frames (no up pair)
- nidorina: the game has no follower sprite for it
- abra: no up frames in the sheet
- geodude: 4 frames only (no full facings)
- haunter: 4 frames only (no full facings)
- onix: segmented body: separate boulder cells, no single-sprite frames
- kingler: 4 frames only (no full facings)
- koffing: 4 frames only (no full facings)
- weezing: 4 frames only (no full facings)
- horsea: 4 frames only (no full facings)
- seadra: 4 frames only (no full facings)
- staryu: 4 frames only (rotation poses)
- starmie: 4 frames only (rotation poses)
- magikarp: 2 frames only
- gyarados: segmented serpent pieces, no single-sprite frames
- porygon: 4 frames only (no full facings)
- mew: 4 frames only (floating poses)
- ledyba: 4 frames only (no full facings)
- slowking: all 8 frames face front (no up or side views)
- unown: 28 letter forms; not supported
- wobbuffet: 4 frames only (no full facings)
- girafarig: slot not confidently identified (candidates 10,64 / 10,72 / 12,8)
- pineco: slot not confidently identified (candidates 10,64 / 10,72 / 12,8)
- forretress: slot not confidently identified (candidates 10,64 / 10,72 / 12,8)
- dunsparce: slot not confidently identified (candidates 10,64 / 10,72 / 12,8)
- kingdra: slot not confidently identified (candidates 16,0 / 16,16)
- donphan: candidate slot 16,24 looks the same in every facing
- porygon2: 4 frames only (no full facings)
- hitmontop: 4 frames only (no full facings)
- lugia: wide mixed layout, assignment unresolved (rows 20-21, cols 0-31)
- ho_oh: wide mixed layout, assignment unresolved (rows 20-21, cols 0-31)

All unchanged species keep their current tracked artwork, so their saves, menus and behaviour are unaffected. Slots for girafarig, pineco, forretress and dunsparce remain ambiguous (candidates listed above) and need manual confirmation before any migration.

Old-versus-new gallery for all 251 species: `utils/followers/anima/gallery_all.py` (output stays in `/home/user/private_footage/anima/gallery_all_0..5.png`, not committed). Unchanged species are labelled UNCHANGED with the reason; native-size species show their full-height frames.


## Final stable checkpoint (December 3, 2026)

Owner decision (recorded): accept **234 of 251 species migrated** and the 17 documented exceptions below. No further effort goes into the ambiguous artwork or into segmented Pokémon in this milestone.

Composition of the 234: 176 regular 16x16 species, 13 floating or direction-independent layouts (regular size, built by `build_native.py` from `FLOATING` entries in `native_spec.py`: existing sheet frames are reused for the missing facings, left frames oriented with `orient.py`), and 45 native-size species through `make_large.py` (the earlier 43 plus **Ho-Oh and Lugia**). Nothing is scaled. Recovered since the earlier checkpoint: Ho-Oh and Lugia (native size) and the 13 floating or direction-independent species (abra, geodude, haunter, horsea, kingler, koffing, magikarp, mew, porygon, seadra, starmie, staryu, weezing).

The 17 exceptions (`utils/followers/anima/exceptions.json`; they keep their tracked sprites): the ambiguous slots donphan, dunsparce, forretress, girafarig, kingdra and pineco (artwork cannot be identified with confidence); the segmented gyarados and onix; nidorina (the game has no follower sprite for it); and hitmontop, ledyba, porygon2, sandshrew, sandslash, slowking, unown and wobbuffet (frames missing or unsupported layouts). The per-species reason is in the JSON. Segmented Pokémon, specialized movement, the remaining ambiguous artwork and broader palette refinement are deferred to future milestones.

### Palettes (owner: preserve the current normal and shiny palettes)

Palettes are unchanged: the existing per-species normal and shiny pairs in `data/pokemon/overworld_icon_pals.asm`, with the shade polarity aligned per species. The Anima sheets use generic colour slots, so shiny palettes cannot be derived from them. `palette_review.py` (private output) compared each overlay's shade partition against its palette. **Four colour-family discrepancies are recorded for future visual review, not changed:** miltank, misdreavus, togetic, venonat. Judging them needs the owner's eye on a console; this is a proposal list, not a finding of error.

### Renderer regression evidence

See [obj16-feasibility.md](obj16-feasibility.md#final-validation-and-the-scanline-limiter-december-3-2026) for the scanline limiter, actor admission, the hide-frame investigation, performance and checksums. Physical Game Boy Color validation has **not** been done.

### Reproducing and checking builds

- Clean no-overlay builds are reproducible from `git ls-files` alone (the overlay PNGs and `data/sprites/large*_private.asm` are git-ignored): standard and `make obj16` both build and run the regression suite without the overlay.
- Every validation ROM must be tested with its own `.sym`. `python3 -m qa.gb.pin write <rom>` writes `<rom>.pin` (ROM and symbol SHA-256); `qa/gb/emu.py` `Game.__init__` refuses a mismatched pin, or a symbol file older than its ROM when there is no pin. A stale symbol file once produced false regression failures.
