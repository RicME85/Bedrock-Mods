# Reference packs reviewed

## Bedrock ChunkFinder v1.2.0 - by Gui64977 - GPL-3.0
Chunk borders, a bottom grid and slime chunks drawn with particles; slime chunks are computed in Molang. It also has a small armor-stand mode.
**Use here: ideas only.** GPL-3.0 would force this whole project to be GPL-3.0 if any code were copied. The slime-chunk code in this repository was written independently from the published algorithm.

## BE Technical Resource Pack v0.2.10 - by camerin - MIT
Overlays for guardian spots, witch huts, pillager outposts, buried treasure, spider blocking, sugar cane and crop water, torch light, spawn distances and more, switched on by the item held by an armor stand.
**Used here:** models, textures and alignment formulas for the overlays chosen in v1.1.0, with the MIT licence text and credit in `BedrockSeer_RP/credits/`.

Neither pack is stored in this repository.

## Slime-chunk algorithm
Bedrock: seed = (chunkX * 522133279) XOR chunkZ (32-bit), first output of MT19937, slime chunk when output mod 10 == 0. Reverse engineered by protolambda and jocopa3.
