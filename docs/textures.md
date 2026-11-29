# Textures

Everything here is original pixel art drawn by `tools/textures.py`. No vanilla or show art is used.
Run `python3 tools/textures.py`, then `python3 tools/build.py` to put the new resource pack in the pack.
Previews are in `docs/preview/`.

| What | Where | Notes |
|---|---|---|
| Walkers (6 looks) | `assets/minecraft/textures/entity/zombie/zombie.png` and `assets/minecraft/optifine/random/entity/zombie/zombie2..6.png` | The extra looks need **Entity Texture Features**; without it every walker uses the first one |
| Character skins (18) | `skins/*.png` | Standard 64x64 player skins. Load them on Easy NPC characters (Easy NPC's skin menu, custom skin) |
| Blocks (123) | `assets/minecraft/textures/block/` | Batch 1: weathered stone, bricks, planks, logs, dirt, dry grass, muted leaves, dirty cracked glass, grimy concrete. Batch 2 (`tools/blocks2.py`): rusty iron bars, boarded doors, trapdoor, asphalt (black concrete), red clay (terracotta), hay, barrels, farmland, dirt paths, spruce and birch, vines, dead bushes, cobwebs, crafting table, bookshelf, ladder. Batch 3 (`tools/blocks3.py`): hospital tiles (quartz), polished floors, stucco, sheet metal (iron block), iron cell doors and trapdoors, spruce house doors, stained wool, rusty stoves (furnace), birch and dark oak, mud, mud bricks, clay, moss, snow, rotting pumpkins, ores, bone blocks, rag torch. Batch 4 (`tools/blocks4.py`): rusted rails and bends, faded road paint (yellow concrete), dead street lamps (redstone lamp), copper stages as rust stages, sand, sandstone, granite, diorite, tally-marked chiseled stone bricks, stripped oak and spruce logs, dry wheat (8 stages), murky animated water |
| Grass and leaf colour | `assets/minecraft/textures/colormap/` | Late-summer, dried-out greens in every biome |
| Title screen | `assets/minecraft/textures/gui/title/` | "After the Turn" logo and "A survival story" under it |
| Items (46) | `assets/minecraft/textures/item/` (`tools/items.py`) | Vanilla items reskinned and renamed (lang file): bat, lead pipe, machete, kitchen knife, rebar spear, axes, pickaxe, shovel, hunting bow, crossbow, bolts, canned soup/beans/stew, jerky, stale bread, bruised apple, crackers, walker flesh, first aid kit, journal, lighter, moonshine, scrap metal, twine, rusty buckets |
| GUI (`tools/gui.py`) | `assets/minecraft/textures/gui/` | Title panorama (foggy dusk, treeline, ruined town, water tower), menu background, widgets.png (hotbar, selected slot, plank buttons, language and lock buttons), and stained-cardboard inventory, chest, crafting table and furnace screens drawn on the 1.20.1 slot positions |
| Pack icon | `pack.png` | |

To turn the resource pack on by default, enable `twd_resources` once in Options > Resource Packs before
exporting the pack from CurseForge (CurseForge keeps `options.txt`).
