# Minecraft Bedrock creator resources (reference notes)

Read on 2026-10-20 from the official Microsoft Learn pages and the Mojang GitHub repositories listed below. Facts here come from those pages. Where a page did not say something, this file says so instead of guessing. Re-check anything version-specific before relying on it, because the game and APIs change often.

## 1. The big picture (ELI5)

* **Add-on** = a pack of files that changes how the game looks or behaves.
* **Resource pack (RP)** = looks and client side: textures, models, animations, sounds, client entity files, render controllers, particles. *This project is an RP.*
* **Behavior pack (BP)** = rules and server side: entities' behaviour, blocks, items, loot, recipes, and **scripts**.
* **Script API** = write JavaScript/TypeScript inside a BP to react to events and change the world. Needs a `script` module in the manifest.
* **Molang** = a tiny maths language used inside the JSON files of both pack types (animations, render controllers, conditions).
* A pack is identified by `manifest.json` (unique UUIDs, version, module type, dependencies).

## 2. Where files go on Windows (current "GDK" install)

`%APPDATA%\Minecraft Bedrock\users\shared\games\com.mojang`

| Folder | Use |
|---|---|
| `development_resource_packs`, `development_behavior_packs` | Work-in-progress packs. Reloaded every time Minecraft launches. Use these for testing. |
| `resource_packs`, `behavior_packs`, `skin_packs` | Finished/installed packs. |
| `minecraftWorlds` | All worlds. Back up before installing a new build. |

* Logs (incl. content log and script profiles): `%APPDATA%\Minecraft Bedrock\logs\` (GDK, 1.21.120+).
* Preview builds use a different folder (Learn's "GDK migration" page describes it). The old Store (UWP) install used `%LOCALAPPDATA%\Packages\Microsoft.MinecraftUWP_8wekyb3d8bbwe\LocalState\...`.
* In File Explorer turn on *Hidden items* and *File name extensions*.
* `.mcpack` / `.mcaddon` / `.mcworld` open with Minecraft; a `.zip` can be renamed to one of those.
* A manifest change needs you to leave and re-enter the world. Stubborn problems: clear the `development_*` folder and redeploy.

## 3. Debugging checklist (use in this order)

1. **Content Log File** and **Content Log GUI**: *Settings > Creator*. Shows errors from JSON, Molang and scripts. Check the **top of the log** for load errors. (This is what found our real bug: `query.biome_has_any_tag` is not available in client entities, so the whole entity script was dropped.)
2. `/reload` reloads functions and scripts without leaving the world.
3. `console.warn()` in scripts writes to the content log.
4. Script debugger (VS Code) and profiler: section 5.
5. Molang rules of thumb (from the Molang intro page):
   * Invalid values become `0.0` (divide by zero, missing variable, null).
   * Malformed expressions raise content errors (from pack min_engine_version 1.17.40).
   * Multi-statement Molang must end with `return` or the result is `0.0` in contexts that use the return value.
   * `variable.` lasts for the entity's lifetime but is not saved; `temp.` lasts for one evaluation; `context.` is read-only.
   * Strings only support `==` and `!=`. `loop()` maximum is **1024** iterations. Use parentheses with nested ternaries.
   * Molang behaviour depends on the pack's `min_engine_version`.

## 4. Script API basics (@minecraft/server)

Manifest additions for a script BP:

```json
"modules": [
  { "type": "script", "uuid": "<new uuid>", "version": [1,0,0], "entry": "scripts/main.js" }
],
"dependencies": [ { "module_name": "@minecraft/server", "version": "<current version>" } ]
```

(The Learn intro page shows `1.5.0` and `min_engine_version [1,20,30]` as an example; use current versions from the module reference.)

* `system.run(fn)` runs on the next tick; call it again inside the function to loop. 20 ticks = 1 second. Use `system.currentTick % N === 0` for repeating work.
* Stable vs beta: `npm i @minecraft/server` (stable) or `@minecraft/server@beta`. Beta APIs need experiments enabled in the world.
* Important classes: `system`, `world`, `Player`, `Entity`, `Block`, `Dimension`.
* Check values for `undefined` before using them.
* TypeScript is supported (compile to JavaScript).
* Important for this project: a resource pack can read the armor stand's pose (`variable.armor_stand.pose_index`), but the Script API cannot. That is why this add-on is a pure RP.

## 5. VS Code setup (official tools)

* **Node.js LTS** (includes npm). On PowerShell you may need: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
* Extensions: **Minecraft Bedrock Edition Debugger** (`https://aka.ms/vscodescriptdebugger`), plus the community ones the Learn page recommends: **Blockception's Minecraft Bedrock Development** and **Bedrock Definitions**.
* **Type definitions:** in the BP folder run `npm i @minecraft/server` (and `@minecraft/server-ui`, `@minecraft/server-gametest` if used). Use `@beta` for beta APIs.
* **Debugger `.vscode/launch.json`:**

```json
{
  "version": "0.3.0",
  "configurations": [{
    "type": "minecraft-js", "request": "attach", "name": "Debug with Minecraft",
    "mode": "listen", "port": 19144,
    "localRoot": "${workspaceFolder}/",
    "targetModuleUuid": "<script module uuid, only needed if several script packs are active>"
  }]
}
```

  For TypeScript use `sourceMapRoot` and `generatedSourceRoot` (e.g. `dist/debug/`, `dist/scripts/`) instead of `localRoot`.
  Client: press **F5** (VS Code listens), then in the game run `/script debugger connect`. Dedicated server: the Learn page says VS Code connects (`mode: connect`) after `/script debugger listen 19144`; the debugger repo README describes it the same way. (The two pages differ on `mode` wording for the client case, so check the current README if it will not connect.)
  Dedicated-server settings: `allow-outbound-script-debugging`, `allow-inbound-script-debugging`, `force-inbound-debug-port`.
* **Same-PC debugging** may need a loopback exemption (`CheckNetIsolation.exe LoopbackExempt`, separate ids for Bedrock and Preview), run as administrator. The Learn page mentions this but does not give the command; the debugger README names the tool. Also allow port **19144** through the firewall.
* **Commands:** `/script debugger connect [host] [port]`, `/script debugger listen <port>`, `/script debugger close`, `/script profiler start|stop`, `/script diagnostics startcapture|stopcapture`, `/reload`.
* **Profiler:** `/script profiler start`, play, `/script profiler stop`. A `.cpuprofile` is written to the logs folder; open it in VS Code (open VS Code at the pack root so links resolve). Optional extension: Flame Chart.
* **Live stats:** command *Minecraft Diagnostics: Show Live Stats* (server 1.21.10+): entity counts, tick time vs 50 ms, memory, network.
* **In-world debug drawing:** `@minecraft/debug-utilities` (DebugBox, DebugSphere, DebugLine, DebugArrow, DebugCircle, DebugText) and runtime stats helpers. `@minecraft/diagnostics` has Sentry error-tracking integration. (Handy for a future script companion that draws spheres and boxes.)

## 6. The Mojang repositories

| Repo | What it is | Useful for us |
|---|---|---|
| [minecraft-debugger](https://github.com/Mojang/minecraft-debugger) | VS Code extension (MIT, v1.52.0 at time of reading): breakpoints, stepping, watches, profiler, live diagnostics, run slash commands. No immediate mode, cannot change variables. | Debugging any script add-on. |
| [minecraft-creator-tools](https://github.com/Mojang/minecraft-creator-tools) | "Minecraft Creator Tools" (MCT). Web app at mctools.dev and CLI on npm as `@minecraft/creator-tools`. Run from `app/`: `npm i`, `npm run all`, `npm start` (localhost:3000). Work in progress; outside pull requests not accepted. The README did not describe validation features, so check mctools.dev and the Learn docs before relying on them. | Try loading our RP into mctools.dev to look for validation help. |
| [minecraft-scripting-libraries](https://github.com/Mojang/minecraft-scripting-libraries) | Monorepo of helper libraries for script modules (in `libraries/`), published to npm and as pre-bundled files. Needs Node 22+, turbo. The README did not list package names. | Browse `libraries/` for helpers (e.g. vanilla data, math) when we do scripting. |
| [minecraft-editor](https://github.com/Mojang/minecraft-editor) | In-game Editor for building/editing worlds. **Bedrock Preview on Windows only**, keyboard and mouse. Launch via shortcut target `minecraft-preview:?Editor=true`. Early development. | World building; not needed for armor stand RP. |
| [minecraft-editor-extension-starter-kit](https://github.com/Mojang/minecraft-editor-extension-starter-kit) | Build your own Editor extensions in TypeScript. Windows, Node, Preview. `install.ps1`, `npm install --legacy-peer-deps`, `npm run prepare`, `npm run build`, `npm run launch`. Keep project on `C:`. `npm run make-addon` makes `.mceditoraddon`. | Future tools. |
| [minecraft-editor-extension-samples](https://github.com/Mojang/minecraft-editor-extension-samples) | 10 sample extensions (Empty, Minimal, Camera Grapple, Dye Brush, Farm / Portal / Tree Generator, Goto Mark, Simple Empty, **Simple Locate Biome** with Biome API example). | The biome sample shows a biome API exists in the Editor context, which a resource pack does not have. |
| [bedrock-schemas](https://github.com/Mojang/bedrock-schemas) | JSON Schema (draft-07) in `schemas/` (`bp/` and `rp/`, e.g. entities, blocks, items, loot, recipes, RP entities, models, particles), TypeScript types in `types/`, `catalog.json`, and a ready `settings-template.json` for VS Code. Auto-generated. The README did not mention manifest or Molang schemas. | Autocomplete and validation for our JSON (see setup step below). |
| [bedrock-samples](https://github.com/Mojang/bedrock-samples) | The vanilla resource and behavior pack files (`resource_pack`, `behavior_pack`, `documentation`, `metadata`). `main` = latest, `preview` = preview docs. Hosted docs: mojang.github.io/bedrock-samples. | **The best reference for us**: look up vanilla `armor_stand` files, render controllers, materials. Read directly via raw.githubusercontent.com/Mojang/bedrock-samples/main/resource_pack/... |
| [EducationContent](https://github.com/Mojang/EducationContent) | MakeCode coding lessons for Minecraft (folders like `coding-fun`, `computing`, `python`, `tutorials`). Not about Bedrock add-on JSON. | Learning to code; low priority. |

### Fact checked against bedrock-samples
The vanilla client entity `resource_pack/entity/armor_stand.entity.json` (identifier `minecraft:armor_stand`) uses geometry `geometry.armor_stand`, render controller `controller.render.armor_stand`, material `armor_stand`, texture `textures/entity/armor_stand`, `enable_attachables`, and animation controllers `controller.pose`, `controller.wiggling`, `controller.holding_heavy_core`. Its `initialize` sets `variable.armor_stand.pose_index = 0` and `variable.armor_stand.hurt_time = 0`. This matches how our pack overrides the file. If a game update breaks the add-on, diff our `armor_stand.entity.json` against this file first.

## 7. One-time setup checklist for this PC

Automated: run `.\tools\setup-dev-environment.ps1` from the project folder (steps 2, 3, 5 below plus schemas). It uses the schemas straight from the cloned `bedrock-schemas` repo (no npm package needed) and writes a local, git-ignored `.vscode/settings.json`. Extension ids in the script are from memory and not verified; if one fails, search its name in the Extensions panel.

Done already: VS Code, GitHub Desktop, repo cloned, Claude in VS Code.

1. **Install Node.js LTS** (if not present): then `node -v` in a terminal.
2. **VS Code extensions:** Minecraft Bedrock Edition Debugger, Blockception's Minecraft Bedrock Development, Bedrock Definitions.
3. **JSON schemas** (optional, gives autocomplete and red squiggles on our JSON): in the project run `npm i -D @minecraft/bedrock-schemas`, then copy `node_modules/@minecraft/bedrock-schemas/settings-template.json` to `.vscode/settings.json`. (The setup script uses the cloned repo instead, so this npm route is optional and unverified.)
4. **Content Log** on: *Settings > Creator > Content Log File* and *Content Log GUI*. Use `.\deploy.ps1 -Log` to copy the log into the repo.
5. **Reference clones** (read-only, keep outside this repo, e.g. `Documents\GitHub\Reference`): `bedrock-samples`, `bedrock-schemas`, `minecraft-scripting-libraries`, and the two forks `minecraft-samples` and `minecraft-scripting-samples`. Optional: `minecraft-debugger`, `minecraft-creator-tools`.
8. **Optional validator:** with Node 22+, `npm install -g @minecraft/creator-tools`, then `mct validate <path to BedrockSeer_RP>` (see section 8).
6. **Script debugging only when we add a script pack:** copy `ts-starter` (or equivalent) from `minecraft-scripting-samples` and use its `.vscode/launch.json`; allow port 19144.
7. **Preview** edition is a separate install and needed only for the Editor and beta APIs.

## 8. Minecraft Creator Tools (MCT) in practice

From the Learn overview page (and mctools.dev). Open source toolset, as a website and an interchangeable command-line tool.

* **Website (mctools.dev):** add a project as `.mcaddon`, `.mcpack`, or a ZIP with `behavior_packs` and `resource_packs` folders. In Chrome or Edge you can open a folder directly. Files are processed in your browser, not uploaded. Projects live in browser storage, so back them up.
* **Validation / Inspector:** a built-in rule suite checks a project before you test in game (choose full add-on, a content type, or a platform target). Results can be exported as CSV or HTML. You may need to switch the project from "Focused" to "Full" or "Raw" mode. Rule list: Learn "validation rules index" (`/minecraft/creator/reference/content/mctoolsvalreference/validationrulesindex`).
* **CLI** (needs **Node 22+**): `npm install -g @minecraft/creator-tools`, then `mct validate <folder>`, `mct create`, `mct add entity <folder>`, `mct --help`. It can also run a local web server, deploy to test worlds, render models/items to PNG, package `.mcaddon`, and **run as a local MCP server** so AI tools (like Claude Code) can inspect, generate and validate a project.
* **Try first:** upload `BedrockSeer_RP` to mctools.dev and run the Inspector; or run `mct validate` on it. Treat results as hints: our pack overrides a vanilla entity and uses unusual Molang.

## 9. Molang queries worth knowing (from the Learn query list)

Read from the page; the page's own text said some entries were not visible to me, so `time_of_day`, `get_equipped_item_name`, `light_level` and the A-Q range were **not** confirmed there (we use `get_equipped_item_name` already and it works in the game). Always check each query's own page before relying on it in a **client entity**, because the list does not say where each works. Proof: `biome_has_any_tag` looked reasonable and silently broke our entity.

| Group | Queries |
|---|---|
| Held / worn items | `is_item_equipped(slot)`, `is_item_name_any(slot, names...)`, `equipped_item_any_tag`, `equipped_item_all_tags`, `has_armor_slot`, `equipment_count`, `has_head_gear` |
| Rotation | `body_x_rotation`, `body_y_rotation`, `head_x_rotation`, `head_y_rotation`, `camera_rotation` |
| Position / distance | `position`, `position_delta`, `distance_from_camera`, `camera_distance_range_lerp(a,b)`, `heightmap`, `above_top_solid`, `ground_speed` |
| Bones | `bone_origin`, `bone_rotation`, `bone_aabb` |
| Biome | `entity_biome_has_any_tags`, `entity_biome_has_all_tags`, `entity_biome_has_any_identifier` (named for entities; **untested in our client entity** and may not work - the old `biome_has_any_tag` did not). Placement-context ones: `has_biome_tag` etc. |
| Blocks near the entity | `relative_block_has_any_tag(x,y,z, tags...)`, `relative_block_has_all_tags` (not yet tried; might allow ground checks) |
| Time / sky | `day`, `moon_phase` (FULL=0 ... WAXING_GIBBOUS=7), `moon_brightness` |
| Animation | `anim_time`, `life_time`, `state_time`, `all_animations_finished`, `any_animation_finished`, `last_frame_time` |
| Rendering context | `is_first_person`, `is_local_player`, `is_in_ui`, `is_on_screen`, `is_invisible`, `last_input_mode_is_any` |
| Pack settings | `is_pack_setting_enabled(name)`, `is_pack_setting_selected(name, value)`, `get_pack_setting(name)` |
| Debug | `query.log(value)` writes to the content log |

### Confirmed from the complete list (read 2026-10-21)
`query.get_equipped_item_name` and `query.time_of_day` (midnight 0.0, sunrise 0.25, noon 0.5, sunset 0.75) exist. There is **no** query for a block's light level or sky light (only `moon_brightness`), so a per-block light-level number overlay cannot be built in a resource pack.

### Ideas these open up (not started)

* **Pack settings** (toggles, dropdowns, sliders a player sets in the pack's settings screen) could let players switch effects on/off or change sizes without editing files. The query names exist; I did not find the manifest format for declaring settings. Search for it before promising anything.
* **`entity_biome_*` queries** might revive a biome label. Test one at a time behind a flag, with the content log open.
* **`query.log`** gives us a proper debug print for Molang.

## 10. Learn documentation map

Paths are under `https://learn.microsoft.com/en-gb/minecraft/creator/`:
* Hub: `?view=minecraft-bedrock-stable`
* Add-ons: `documents/gettingstarted`, `documents/resourcepack`, `documents/behaviorpack`
* Entities: `documents/introductiontoaddentity`, `documents/entitymodelingandanimation`, `documents/entitybehaviorintroduction`, `documents/entityevents`, `documents/introductiontoentityproperties`
* Blocks and items: `reference/content/blockreference/`, `reference/content/itemreference/`, `reference/content/recipereference/`, `documents/introductiontoloottables`, `documents/customblockrenderlighting`
* Molang: `reference/content/molangreference/` (query list at `.../molangreference/examples/molangconcepts/queryfunctions`)
* Scripting: `documents/scripting/introduction`, `documents/scripting/next-steps` (TypeScript), `documents/scriptdevelopertools`, API reference `scriptapi/`
* Reference lists: `reference/content/vanillalistingsreference/`, `reference/content/particlesreference/`, `reference/content/featuresreference/`, `reference/content/fogsreference/fogs`, `reference/content/schemasreference/`
* Tools: `documents/mctoolsoverview`, `documents/bedrockeditor/editoroverview`, `documents/editorextensionsintroduction`
* Commands and worlds: `commands/`, `documents/commandsintroduction`, `documents/commandblocks`, `documents/createaninworldgame`
* Training: `documents/learningjourneyguide`, `documents/gamedevoverview`
* Fetch tip: some Learn pages failed to load for me with the `en-gb` path; `en-us` or adding `&accept=text/markdown` sometimes works. Very long pages (like the query list) are truncated, so read in chunks.

## 11. Not yet read

* The two forks (`minecraft-samples`, `minecraft-scripting-samples`) were only listed, not opened.
* The @minecraft/server API reference, the A-Q part of the Molang query list, Molang math functions, the client entity and render controller reference pages (both failed to load), item/block JSON docs, and worlds/templates documentation were not read in full.
* The packages inside `minecraft-scripting-libraries/libraries`.
Next reading targets, in order of value for this project: client entity / render controller / animation controller reference (retry with other URLs), `bedrock-samples` resource pack (materials, render controllers), pack settings manifest format, then scripting samples.
