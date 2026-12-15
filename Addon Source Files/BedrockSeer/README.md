# Bedrock Seer: Armor Stand Overlays

_Formerly Armor Stand Markers._

A Minecraft Bedrock **resource pack** that turns a **vanilla armor stand** into a set of overlay tools.
Put a **banner** in the stand's hand, then click the stand to change its pose. Each pose shows a different overlay.

Inspired by FoxyNoTail's *Armor Stands & Markers* (2022), made from scratch for the current game (1.21.130+). No files from that pack are used; see [FOXY_ADDON_LINK.md](FOXY_ADDON_LINK.md) for where to find it.

## Banner in hand - one effect per pose
| Pose | Effect |
|---|---|
| 1 (default) | Compass |
| 2 | Chunk border, current chunk |
| 3 | Chunk borders, 3x3 chunks |
| 4 | Chunk borders, 5x5 chunks |
| 5 | Mob-spawning spheres (inner and outer) |
| 6 | Slime chunks (7x7 chunks around the stand) |
| 7 | Guardian spots (ocean monuments) |
| 8 | Witch hut spawning area |
| 9 | Spawner radius (inner and outer) |
| 10 | Pillager outpost spawn spots |
| 11 | Spider blocking range |
| 12 | FPS counter |
| 13 | Nothing |

## Held items instead of a banner
| Item in hand | Effect |
|---|---|
| Treasure map | Buried treasure spawn spots |
| Sugar cane | Sugar cane water range |
| Water bucket | Crop water range |
| Torch | Light level |

## Development
* `BedrockSeer_RP/` is the pack.
* `.\deploy.ps1` copies it into Minecraft's `development_resource_packs` folder. Add `-Log` to also copy the newest Content Log to `logs\`.
* Turn on **Settings > Creator > Content Log File** and **Content Log GUI** to see pack errors.
* Hard-won lessons: a single bad Molang line makes the game drop the *whole* entity script silently. `query.biome_has_any_tag` is no longer available in client entity files.

## Credits
See `BedrockSeer_RP/credits/`. The guardian, witch hut, outpost, spider, treasure, sugar cane, crop and torch overlays
come from the BE Technical Resource Pack by camerin (MIT). Everything else (models, textures, slime-chunk code) is original.
The idea comes from FoxyNoTail's *Armor Stands & Markers*; none of its files are used.
