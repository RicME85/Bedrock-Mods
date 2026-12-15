# tools
Python helpers (Python 3, `numpy` and `Pillow` for some). Run from this folder.
* `python validate_v2.py ..\BedrockSeer_RP` - checks JSON, cross references (animations, geometry, textures, render controllers), bone names, Molang syntax, lists queries used, and bans `biome_has_any_tag`. Run before every deploy.
* `python test_slime.py` - proves the Molang slime-chunk maths (limb arithmetic in float32) matches the reference algorithm in `ref.py`.
* `slime_molang.py` - generates the Molang used in `animation_controllers/slime.json`. If you change it, regenerate the controller (see docs/HANDOFF.md).
* `molang_mini.py` - tiny Molang subset interpreter used only for tests. It is NOT the game's engine.
* `make_models.py` - writes the chunk, sphere, spawner, compass and FPS models and the chunk grid texture (needs numpy and Pillow).
* `make_project_knowledge.py` - rebuilds `docs/claude-project/PROJECT_KNOWLEDGE.md` from the notes and the pack. Run after changing either.
* Release files are built by the repo's GitHub Action when an `bedrockseer-v*` tag is pushed (see the root README).

## setup-dev-environment.ps1
One-time (re-runnable) setup for a Windows PC: checks Git/Node/VS Code, installs the VS Code extensions, clones the Mojang reference repos into `Documents\GitHub\Reference`, and writes `.vscode\settings.json` so VS Code validates this pack's JSON against Mojang's schemas. Run from the project folder: `.\tools\setup-dev-environment.ps1`.

## make_textures.py
Redraws the compass, digit and FPS textures (original artwork, needs Pillow). Output goes straight into `BedrockSeer_RP/textures`.
