# Approach 1: Script API pack (abandoned)

The Script API cannot read an armor stand's pose, so this pack counted sneak-clicks and kept its own pose number in a dynamic property. 13 effects were drawn with particles and action-bar text, including a slime-chunk test (MT19937) and a biome locator.

**Why it was dropped:** reading Foxy's pack showed that a *resource pack* can read the real pose with `variable.armor_stand.pose_index`, so no scripts or click counting are needed, and the vanilla stand stays untouched.
