# Season 1 map (private replica)

![Season 1 map](season1.png)

A private fan replica of Season 1's world, built by datapack functions in a superflat world. It follows
the show's geography and uses the show's names. It is not part of any public release.

The picture above is rendered from the same plan the datapack builds. The layout and look follow the
show as closely as a generator can; it is not a block-for-block copy of the filming locations.

## Build it

1. Create a 1.20.1 world: **World Type: Superflat** (the default Classic Flat preset is fine),
   **Generate Structures: OFF**, cheats on.
2. Copy `dist/twd_map_datapack.zip` (and `twd_story_datapack.zip` if you're not playing the modpack)
   into the world's `datapacks/` folder, then `/reload`.
3. Run `/function twd_map:s1/build`. A green boss bar shows progress. The build runs 463 steps, one
   per tick (under a minute), and says "the Season 1 map is built" at the end.
4. `/function twd:admin/reset_me` restarts the story outside the department store in Atlanta.

| Command | What it does |
|---|---|
| `/function twd_map:s1/help` | clickable list of teleport points |
| `/function twd_map:s1/tp/<place>` | teleport, e.g. `tp/hospital`, `tp/camp`, `tp/cdc`, `tp/grimes` |
| `/function twd_map:s1/stop` and `resume` | pause and carry on the build |

Mob spawning and block drops are off while it builds and come back on at the end.

## Layout

The map covers x 0 to 1023 and z 0 to 767 (north is up). Ground level is y = -52.

| Place | Where (x, z) | What's there |
|---|---|---|
| King County | 40-330, 470-740 | Main street, about 90 houses (some burnt), patrol cars |
| Harrison Memorial Hospital | 272-322, 610-640 | Three floors, chained front doors with the "DON'T OPEN DEAD INSIDE" sign, bodies under sheets out back, ambulances |
| King County Sheriff's Dept. | 204-235, 566-590 | Cells, gun lockers, flagpole, cruisers |
| Grimes house, Morgan & Duane's house | (110, 694), (110, 666) | Across the street from each other |
| Park | 146-196, 624-670 | Gazebo, benches, the bicycle girl and her bike |
| Gas station | 290-325, 564-590 | The opening scene: canopy, pumps, store, abandoned cars |
| Farmhouse and fields | 60-330, 290-455 | Dry wheat, barn, silo, the pasture with Rick's horse (two horses are summoned at the end of the build) |
| I-85 | (330, 600) to (610, 336) | Four lanes with a median barrier; the outbound lanes are jammed with abandoned cars, luggage and bodies; a bridge over the river |
| Army barricade | around (608, 358) | Sandbags, chain-link, a watch tower, army trucks, tents, bodies at the city edge |
| Atlanta | 470-750, 40-340 | 5 x 5 street grid, towers of 2 to 16 floors with ladder cores, some collapsed, parked and burnt cars, manholes, dead street lamps |
| Department store | 558-602, 188-232 | Five floors, shop windows, fire escape to the roof, Merle's pipe, chain and blood on the roof |
| The tank | (610, 180) | In the intersection, ringed by burnt cars |
| Construction site | 678-722, 68-112 | Steel frame, crane, the box truck; the red sports car out front |
| Skyline | (640, 150), (580, 90) | The tallest tower with its gold pyramid and spire; the round glass hotel tower |
| Vatos | 680-725, 350-390 | The nursing home behind a fence, boarded windows, cars barricading the gate |
| Quarry camp | 835-900, 255-302 | Dale's RV with the roof lookout, tents, campfire, laundry line, the group's cars, a lookout facing the city |
| Quarry lake | centre (920, 352) | Terraced pit with the lake at the bottom |
| Jim's graves | (885, 232) | Mounds with wooden markers on the hill above the camp |
| CDC (Zone 5) | 780-922, 40-148 | Concrete and dark-glass building, sealed blast doors, loading dock, fence and gate, sandbag nests, army trucks, body bags |

## Story hooks

Once the map is built, Chapter 1 uses fixed spots instead of distances from the player: the camp is
(865, 282), the CDC is at its gate (840, 150), and a restarted story begins outside the department store.
The story datapack defines two empty function tags (`#twd:map_site/<site>`, `#twd:map_start`) and the
map datapack fills them in. Without the map, nothing changes.

## How the generator works

`tools/mapgen/` (Python, numpy, Pillow):

- `core.py`: value-noise terrain, road fields, the voxel `Structure` (blocks in local coordinates with
  rotation; connects fences and bars; compresses into `fill` boxes under 32768 blocks), and the step writer.
- `props.py`: cars (sedan, van, pickup, taxi, police, ambulance, rusted or burnt), army trucks, the tank,
  the RV, houses, towers, shops, tents.
- `season1.py`: the Season 1 layout and its locations. Change a coordinate or the seed and rebuild.
- `build_map.py`: writes `build/datapack/twd_map/`, `dist/twd_map_datapack.zip` and the map picture.

The build is split into steps: terrain per 64 x 64 tile, then buildings and cars grouped by tile, then
details and foliage (trees use `/place feature`). Each step force-loads only the area it needs and waits
until those chunks are loaded. A new season gets its own file (`season2.py`) and its own area next to
this one, built with `twd_map:s2/build`.

```
python3 tools/mapgen/build_map.py
```
