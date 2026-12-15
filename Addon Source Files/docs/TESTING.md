# Testing the pack in the game (what works, what does not)

## Quick procedure
1. `.\deploy.ps1 -Log` (copies the pack to the current Minecraft folder, then copies the newest log into `logs\`).
2. Open a **Creative** world with cheats on and the pack active (World settings > Resource packs).
3. Put the stand down, then put a banner in its hand:
   `/summon armor_stand ~ ~ ~3` then
   `/replaceitem entity @e[type=armor_stand,c=1] slot.weapon.mainhand 0 banner`
   (Use `banner`; `white_banner` is a syntax error in this version.)
4. **Change pose: crouch (Shift) and right-click the stand with an empty hand.** Each click goes to the next pose. Pose 1 = compass; 13 = nothing.
5. Held items for the item overlays: map, sugar cane, water bucket, torch (no banner needed).
6. Run `.\deploy.ps1 -Log` again and read `logs\latest-content-log.txt` for errors.

## Slime chunk check (seed independent)
Slime chunks are the same in every world. Compute the expected map for the stand's chunk with `tools/ref.py` (`is_slime(cx, cz)`, chunk = floor(coordinate / 16)) and compare with the 7x7 area drawn. Look from above or walk toward the expected chunks, since far chunks are easy to miss from ground level.

## When Claude drives the game through computer control
Learned on 2026-10-20/21 (Windows 11, Minecraft GDK, Claude desktop app):
* The game window may open on a different monitor from the one first captured: use the display switch.
* Grant access to **both** "Minecraft for Windows" and `minecraft.windows.exe`.
* Access expires after 30 minutes of inactivity and needs re-approval.
* The game pauses when it loses focus. Press Escape (often twice, because the first press can hit the desktop) to resume.
* **Menu buttons need mouse-down then mouse-up** (a plain click does nothing); hover first.
* **Mouse look and right-click do not work in the game from the tool.** The camera cannot be turned by Claude, and right-click does not change the pose. Keyboard works: `slash` opens chat, typed commands run, movement keys work. Remapping Use Item to a key does not change the pose either (crouch plus click is needed and was not reproducible). The practical split: the owner turns the camera and clicks the stand, and Claude takes screenshots every few seconds.
* Chat: `slash` then the command text then `Return`. Take a screenshot straight after `Return` to read the response.
* A teleport using `facing ~ ~1 ~` inside `execute` pointed at the sky; use fixed coordinates and `tp @s x y z yaw pitch` instead.
* Do not use the survival world without asking: cheats are off there.
