# Mod list (Minecraft 1.20.1, Forge 47.3+)

Add these in the CurseForge app after importing the pack (see the README). Pick the newest file for
**1.20.1 / Forge** for each one. Versions were not checked from this build machine (it can't reach
CurseForge), so if a mod has no 1.20.1 Forge file, note it and we'll swap in the alternative.

## Required: the story engine

| Mod | Why | Notes |
|---|---|---|
| KubeJS | Loads the story datapack in every world (`kubejs/data/`) and will hold scripts later | needs Rhino and Architectury API |
| Rhino | KubeJS dependency | |
| Architectury API | dependency for KubeJS and FTB mods | |
| FTB Quests | The quest book. Chapters live in `config/ftbquests/quests/` | needs FTB Library and FTB Teams |
| FTB Library | dependency | |
| FTB Teams | dependency; lets friends share quest progress | |
| Easy NPC | Proper player-shaped NPCs with skins (replaces the placeholder villagers later) | optional for the first playtest |

## Walkers and survival

| Mod | Why | Alternative |
|---|---|---|
| Zombie Awareness | Walkers track sound, light and blood | Enhanced AI |
| The Hordes (by Smileycorp) | Scheduled herds, plus optional bite infection | |
| Improved Mobs | Smarter mob AI (break doors, etc.) | |
| Tough As Nails | Thirst and temperature | |
| First Aid | Body-part injuries, bandages | |
| Serene Seasons | Hard winters | |
| Spice of Life: Carrot Edition | Rewards a varied diet | optional |

## Weapons

| Mod | Why |
|---|---|
| Timeless and Classics Zero (TaCZ) | Guns. They're loud, so walkers come running |
| Better Combat + Player Animator | Melee that feels good (knives, machetes, bats) |
| Simply Swords | Extra melee weapons (in use). Consider turning off the magical unique weapons in its config to keep the tone gritty |

## World

| Mod | Why |
|---|---|
| The Lost Cities | Abandoned, overgrown cities and highways (use a ruined/"wasteland" profile) |
| Towns and Towers | Scattered settlements |
| Xaero's Minimap + World Map | Maps (set to fog-of-war; no entity radar, so walkers stay scary) |
| Waystones | Limited fast travel between safe zones (optional) |

## Visuals, performance and quality of life

| Mod | Why |
|---|---|
| Embeddium | Performance (Sodium port) |
| Oculus | Shader loader (Iris port). `config/oculus.properties` turns shaders on |
| Entity Texture Features | Lets the resource pack give named NPCs their own textures |
| Fresh Animations (resource pack, needs Entity Model Features) | Shambling walker animations |
| FerriteCore, ModernFix, Entity Culling | Memory and FPS |
| JEI, Jade | Recipes and tooltips |

## Shader pack

**Complementary Shaders – Unbound** (or Reimagined). Put the zip in `shaderpacks/` and make sure the
file name matches `config/oculus.properties`. Suggested settings for the look: fog density up,
saturation around 80%, warmer sunlight, light rain more often.
