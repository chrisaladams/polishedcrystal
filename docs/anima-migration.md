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
