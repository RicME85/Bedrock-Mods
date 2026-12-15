# Handoff - Bedrock Seer

## Goal
A new take on the idea behind FoxyNoTail's Armor Stands & Markers, using **vanilla** armor stands: banner in hand + pose = overlay.

## History
1. v1 script pack (click counting, particles) - superseded, never tested.
2. v2 resource pack built on Foxy's pack (every one of those files was replaced by v1.1.7). First tests: nothing happened. Debug pack showed pose + banner reading works.
   Content Log showed the real cause: `query.biome_has_any_tag` (90 lines) is unsupported -> whole script dropped. Removed (v1.0.2).
3. v1.0.2/1.0.3 worked (chunk border, sphere, compass confirmed). Coordinates removed at the user's request (UI already shows them).
4. v1.1.0: user-chosen 16 effects (12 poses + 4 held items), tech-pack overlays (MIT), original slime-chunk code, bigger-bounds stand.

## Chosen effects
See `CLAUDE.md`. Effects dropped from the original idea: coordinates, nether coordinates, distance, day, time, biome.

## Update 2026-12-14 (v1.1.7)
* FoxyNoTail never answered the permission request, so the owner asked for nothing of his to stay in the pack or repo. The last files that came from his pack (6 animations, 5 render controllers, the FPS panel model, the compass base plate, a material entry and the two sphere tints) were replaced by new ones: `animations/overlays.json`, `render_controllers/overlays.json`, `models/entity/fps_readout.geo.json`, and generator code in `tools/make_models.py` and `tools/make_textures.py`. Entity variables are now `v.asm_*`. The diagnostics debug pack and `tools/legacy/` were deleted. **v1.1.7 needs an in-game test** (chunk borders, compass, spheres, spawner, FPS).
* He is credited as inspiration only, with links in `FOXY_ADDON_LINK.md`.

## Update 2026-12-14
* Checked against Minecraft Bedrock 26.70 (1.26.70.3): the armor stand override still matches vanilla and no Molang query used here changed. Owner tested in game: Content Log clean, all overlays fine. No pack change needed.
* After each game update: diff `entity/armor_stand.entity.json` against Mojang's bedrock-samples copy, and check Content Log File is still on (26.70 turned it off).
* `deploy.ps1 -Log` now only copies `ContentLog*.txt`.

## Update 2026-10-21
* **Game test passed.** The owner's pose list (1-based): 1 compass, 2 chunk 1x1, 3 chunk 3x3, 4 chunk 5x5, 5 spawn spheres, 6 slime chunks, 7 guardian spots, 8 witch hut, 9 spawner radius, 10 pillager outpost, 11 spider blocking, 12 FPS counter, 13 nothing. Held items sugar cane, water bucket, torch and treasure map all show the correct overlay.
* Slime: the owner thought one chunk showed. Checked at x3701 z3856 (chunk 231,241): the stand chunk and chunks (231,243),(232,243) were green and (231,240) clear, exactly as `tools/ref.py` predicts. Ground-level views simply hide far chunks.
* Torch light numbers: the complete Molang query list has no block light-level query (only `moon_brightness`). Not feasible in a resource pack.
* The owner asked about a 5x5 slime area; it is 7x7 now. Left as is.
* Testing method notes are in `docs/TESTING.md`.

## Update 2026-10-20
* The owner tested v1.1.0 in the game: it works overall. They installed it by copying the folder by hand because `deploy.ps1` could not find the Minecraft folder; `deploy.ps1` now checks the current GDK path too (untested).
* Git history was rebuilt as clean commits (v0.1.0 script pack -> v1.0.0 -> diagnostics -> v1.0.1/2/3 -> v1.1.0 -> tools/docs). Version tags could not be pushed from the cloud session; the repo has a root README and banner.
* The risk list below is the original one from before testing; everything on it turned out fine in game except things marked untested.

## Untested / risks in v1.1.0
* Slime chunks: animation controller `on_entry` with `loop(396)` and ~36k ops per frame. Logic proven in a Python test, engine behaviour unknown.
  If it errors, the other effects should be unaffected (isolated in a controller).
* Held items: `reeds` vs `sugar_cane` item name for sugar cane is a guess (both are tested).
* Tech overlays (guardian, witch, outpost, treasure) rely on `v.ta_*` alignment formulas copied from the tech pack; spider/sugar cane/crop/torch are static around the stand.
* Alignment of the slime grid assumes model z = -world z (same orientation as the chunk model); if cells look mirrored in z, flip the sign in `animation_controllers/slime.json` / `slime_molang.step_code()` (`v.sl_ck`).
* `should_update_bones_and_effects_offscreen` was added to scripts; remove it if the log complains.

## Next steps
1. `.\deploy.ps1 -Log`, test every pose and held item, read `logs\latest-content-log.txt`.
2. Fix whatever the log and the screen show. Keep changes small; one risky expression at a time.
3. Optional: nearest-biome finder as a separate script add-on (a resource pack cannot read biomes).
