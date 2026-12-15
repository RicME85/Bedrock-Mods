# Changelog

Bedrock Seer: Armor Stand Overlays (called Armor Stand Markers up to v1.1.7).

Reconstructed from the working sessions: each entry is one revision that was built and (where noted) tested in the game.

## v1.1.8 - renamed to Bedrock Seer: Armor Stand Overlays
- New name, so it no longer sounds like FoxyNoTail's *Armor Stands & Markers*. The pack shows in Minecraft as "Bedrock Seer: Armor Stand Overlays".
- Folders renamed: `In Development/BedrockSeer` and `BedrockSeer_RP`. Release tags are now `bedrockseer-v<version>`.
- `deploy.ps1` now installs to `development_resource_packs\BedrockSeer_RP` and removes the old `ArmorStandMarkers_RP` copy there (same pack UUID, so both would clash).
- Same pack UUID as before, so Minecraft treats it as an update. No overlay changes.

## v1.1.7 - nothing of FoxyNoTail's left
FoxyNoTail did not answer the permission request, so every file that still came from his pack was replaced with new work. He is now credited as inspiration only, with links in `FOXY_ADDON_LINK.md`.
- New `animations/overlays.json` and `render_controllers/overlays.json` replace 6 animations and 5 render controllers that were copied in v1.0.0. Two unused animations (screen_h, screen_m) are gone.
- The FPS readout model (`fps_readout.geo.json`, replacing `screen_k.geo.json`), the compass base plate and all geometry headers are now written by `tools/make_models.py`. The sphere tints are drawn by `tools/make_textures.py`. The overlay material entry is now `asm_overlay`.
- The entity script's chunk-corner and FPS maths were rewritten and its variables renamed to `v.asm_*`. The chunk wall height offset moved into the model.
- Deleted the `diagnostics/ASM_DEBUG_RP` debug pack and `tools/legacy/` (both were built from his pack).
- Should look and behave exactly like v1.1.6. **Not yet tested in the game:** check the chunk borders, compass, spawn spheres, spawner radius and FPS counter.

## v1.1.6 - pack icon and first release build
- Added an original pixel-art `pack_icon.png` (256x256): a wooden armor stand inside a cyan chunk-border box, holding a compass. Since v1.1.1 the pack had no icon and Minecraft showed its default one.
- Version bumped so Minecraft treats the pack with the new icon as an update rather than the same v1.1.5 already imported.
- First packaged release: `Release/ArmorStandMarkers_v1.1.6.mcpack` at the repo root (only the files in `ArmorStandMarkers_RP`, manifest at the top level). No overlay, model or Molang changes.

## 2026-12-14 - checked against Minecraft Bedrock 26.70 (no pack change)
- Read the 26.0 to 26.70 changelogs and creator notes. No change touches the Molang queries, the armor stand or the formats this pack uses.
- Compared `entity/armor_stand.entity.json` with Mojang's vanilla 1.26.70.3 copy (bedrock-samples): same animations, initialize, animate list, materials, textures, 13 poses and model bones, so the override hides nothing new.
- `min_engine_version` stays 1.21.130 (raising it would only lock out older clients).
- **Tested in the game on 26.70: Content Log clean, all overlays looked fine.**
- The game update had switched Settings > Creator > Content Log File off; turn it back on after updates.
- `deploy.ps1 -Log` now copies only `ContentLog*.txt` (the game also writes a `ClientCorrelation*.dat` there, which the script would have copied instead).

## v1.1.5
- Tried matching the chunk walls' transparency to the spheres; walls vanished in game, so reverted to the v1.1.4 look.

## v1.1.4
- Spawn spheres now cover the whole sphere (v1.1.3 only built half of the rings). Not yet tested.

## v1.1.3
- Chunk borders (1x1, 3x3, 5x5), spawn spheres and spawner radius models, and the chunk grid texture are now generated from scratch (`tools/make_models.py`). Pack is credited as inspired by FoxyNoTail's Armor Stands & Markers.
- **Not yet tested in the game.**

## v1.1.2 - compass letters moved outside the ring
In the game the N/S/E/W letters were hidden under the blue ring. Each direction now has a separate letter panel about 1.5 blocks from the centre, and the arms are pointed arrows lifted slightly above the ring so they no longer fight with it. FPS counter checked in game: fine. **Compass change not yet tested in the game.**

## v1.1.1 - own artwork, default pack icon
Redrew the compass, the digits 0-9 and the FPS label as original artwork (same layout, so the models are unchanged) and removed the green "MARKERS" pack icon so Minecraft shows its own default. Credits and the MIT licence notice stay. **Not yet tested in the game: please check the compass and the FPS counter.**

## v1.1.0 - the 16 chosen effects
Banner + pose: compass, chunk (1x1, 3x3, 5x5), spawn spheres, slime chunks, guardian spots, witch hut, spawner radius, pillager outpost, spider blocking, FPS. Held items: treasure map, sugar cane, water bucket, torch. Overlays from the BE Technical Resource Pack (MIT), slime-chunk code written for this project, larger-bounds armor stand so far overlays are not culled. Removed: coordinates, Nether coordinates, distance, day, time, biome. **Tested in the game on 2026-10-21: all 12 poses and all 4 held items show the right overlay.** Slime chunks were checked against the reference algorithm at a real location (stand chunk and two chunks 2 south were green, the chunk to the north was clear). Known limits: no light-level numbers on the torch (no such Molang query exists), slime area is 7x7.

## v1.0.3 - coordinates effect switched off
Requested: the game UI already shows coordinates, so the effect is not needed.

## v1.0.2 - root cause fixed
The Content Log showed `query.biome_has_any_tag` is not available in client entity files any more (90 lines used it). One failing line made the game drop the whole script. Removed: the biome locator, and the Nether/Overworld coordinate switch. **Chunk border, sphere and compass worked.**

## v1.0.1 - simpler banner check
Replaced the long banner test (16 colours, both hands) with the check proven by ASM_DEBUG. **Still nothing happened.**

## v1.0.0 - resource pack rebuilt from Foxy's pack
Foxy's 3D markers drawn on the vanilla armor stand. Banner in either hand, pose chooses the effect. Added 4 new biome labels. Installed fine but **no effect appeared** in the game.

## v0.1.0 - script pack (abandoned)
Behavior pack using the Script API: sneak-click the stand to cycle a tracked pose, effects drawn with particles. Never tested in the game. Replaced because the resource pack can read the real pose directly.

