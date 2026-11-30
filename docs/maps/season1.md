# Season 1 map

![Season 1 map sketch](season1.png)

A generated, explorable county built by datapack functions in a superflat world. It is inspired by
Season 1, not a copy of its sets: every place is a generic stand-in (a county hospital, a downtown, a
quarry, a disease control center) laid out so the Chapter 1 story walks across it.

The sketch above is rendered from the same plan the datapack builds, so it shows what you get.

## Build it

1. Create a 1.20.1 world: **World Type: Superflat** (the default Classic Flat preset is fine),
   **Generate Structures: OFF**, cheats on.
2. Copy `dist/twd_map_datapack.zip` (and `twd_story_datapack.zip` if you're not playing the modpack)
   into the world's `datapacks/` folder, then `/reload`.
3. Run `/function twd_map:s1/build`. A green boss bar shows progress. It runs one step per tick
   (455 steps, under a minute) and says "the Season 1 map is built" at the end.
4. `/function twd:admin/reset_me` restarts the story at the pawn shop downtown.

Other commands:

| Command | What it does |
|---|---|
| `/function twd_map:s1/help` | clickable list of teleport points |
| `/function twd_map:s1/tp/<place>` | teleport, e.g. `tp/camp`, `tp/cdc`, `tp/hospital` |
| `/function twd_map:s1/stop` and `resume` | pause and carry on the build |

While it builds, mob spawning and block drops are off, and the area being built is force-loaded. Both
gamerules come back on at the end.

## Layout

The map covers x 0 to 1023 and z 0 to 767 (north is up). Ground level is y = -52.

| Zone | Where (x, z) | What's there |
|---|---|---|
| Millbrook (hometown) | 40-330, 470-740 | Main street with shops, county hospital (chained doors, bodies under sheets out back, ambulances), sheriff's station (cells, gun lockers, cruisers), church, town park with gazebo, gas station, about 90 houses (some burnt), the deputy's and the neighbor's houses |
| Farmland | 60-330, 290-455 | Dry wheat fields with irrigation ditches, pasture fence, farmhouse, barn with hay, silo, an abandoned pickup |
| Highway 9 | (330, 600) to (540, 466) | Four lanes with a median barrier; the lanes out of the city are jammed with abandoned cars, with luggage and bodies between cars; a bridge over the river |
| Army checkpoint | around (540, 485) | Sandbags, chain-link, a watch tower, army trucks, tents, bodies |
| Downtown | 400-680, 170-470 | 5 x 5 street grid with sidewalks, dead street lamps, manholes; towers of 2 to 16 floors with ladder cores up to the roofs, some collapsed into rubble; parked and burnt cars; parking lots |
| Department store | 488-532, 318-362 | Five floors, shop windows, fire-escape ladder to the roof (the rooftop beat) |
| Pawn shop (story start) | 500-510, 381-392 | The doorway at (505, 375), across from the department store |
| Tank intersection | (540, 310) | An abandoned tank in a ring of burnt cars |
| Construction site | 608-652, 198-242 | Steel frame, scaffolding, tower crane, site office |
| City plaza | 428-472, 258-302 | Fountain, benches, trees |
| Nursing home | 690-735, 250-290 | One-storey L-shaped home behind a fence, boarded windows, cars barricading the gate, a lookout |
| Quarry camp | 765-830, 315-362 | RV with a roof lookout, tents, campfire ring, laundry line, water, cars; a lookout tower facing the city |
| Quarry pit | centre (850, 412) | Terraced rock pit with a pond at the bottom, a shed and a rusty conveyor |
| Fishing lake | centre (935, 585) | Sandy and muddy shore, reached by a dirt track from the camp |
| Disease control center | 720-862, 30-138 | Six-storey concrete and dark-glass block, sealed blast doors, loading dock, fence and gate, sandbag nests, army trucks, a parking lot of abandoned cars, body bags |
| Woods | north-west and the whole east | Pine, oak, birch and spruce, podzol and coarse dirt floor, ferns and berry bushes |

Foliage everywhere else: grass and weeds, tall grass, dandelions and poppies, dead bushes on bare dirt,
scattered trees along the roads and in yards.

## Story hooks

Once the map is built, Chapter 1 uses fixed spots instead of distances from the player:

- the quarry camp site is (795, 340), the disease center site is (782, 120);
- a player whose story (re)starts is put at the pawn shop doorway.

This works through two function tags the story datapack defines empty (`#twd:map_site/<site>`,
`#twd:map_start`) and the map datapack fills in. Without the map, nothing changes.

## How the generator works

`tools/mapgen/` (Python, numpy, Pillow):

- `core.py`: value-noise terrain, road fields, the voxel `Structure` (writes blocks in local
  coordinates with rotation, connects fences and bars, compresses into `fill` boxes under 32768
  blocks), and the step writer.
- `props.py`: cars (sedan, van, pickup, taxi, police, ambulance, rusted or burnt), army trucks, the
  tank, the RV, houses (size, floors, walls, roofs, porches, damage), towers, shops, tents.
- `season1.py`: the Season 1 layout. Change a coordinate or a seed there and rebuild.
- `build_map.py`: writes `build/datapack/twd_map/`, `dist/twd_map_datapack.zip` and this sketch.

The build is split into steps: terrain per 64 x 64 tile, then buildings and cars grouped by tile,
then details and foliage per tile (trees use `/place feature`). Each step force-loads only the area
it needs; the next step waits until its chunks are loaded. A new season gets its own file
(`season2.py`) and its own area next to this one, built with `twd_map:s2/build`.

```
python3 tools/mapgen/build_map.py
```
