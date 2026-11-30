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
3. Run `/function twd_map:s1/build`. A green boss bar shows progress. The build runs 594 steps, one
   per tick (under a minute), and says "the Season 1 map is built" at the end.
4. `/function twd:admin/reset_me` restarts the story outside the department store in Atlanta.

| Command | What it does |
|---|---|
| `/function twd_map:s1/help` | clickable list of teleport points |
| `/function twd_map:s1/tp/<place>` | teleport, e.g. `tp/hospital`, `tp/camp`, `tp/cdc`, `tp/grimes` |
| `/function twd_map:s1/stop` and `resume` | pause and carry on the build |

Mob spawning and block drops are off while it builds and come back on at the end.

## Layout

The map covers x 0 to 1023 and z 0 to 1023 (north is up). Ground level is y = -52. It follows the real
geography of Rick's trip: Newnan in the south-west, I-85 north-east into downtown Atlanta, the quarry camp
to the north-west and the CDC to the north-east, with the Chattahoochee down the west side.

| Place | Where (x, z) | What's there |
|---|---|---|
| King County (Newnan) | 60-350, 740-1010 | Main street, about 90 houses (some burnt), patrol cars |
| Harrison Memorial Hospital | 292-342, 880-910 | Three floors, chained front doors with the "DON'T OPEN DEAD INSIDE" sign, bodies under sheets out back, ambulances |
| King County Sheriff's Dept. | 224-255, 836-860 | Cells, gun lockers, flagpole, cruisers |
| Grimes house, Morgan & Duane's house | (130, 964), (130, 936) | Across the street from each other |
| Park | 166-216, 894-941 | Gazebo, benches, the bicycle girl and her bike |
| I-85 | (350, 870) to downtown (610, 666) | Starts at the end of Newnan's main street. Four lanes with a median barrier; the outbound lanes are jammed with abandoned cars, luggage and bodies |
| Gas station | 410-445, 850-876 | The opening scene, just off I-85 and alone: canopy, pumps, store, rusted cars, nothing built near it |
| Farm | 530-680, 730-872 | Further up I-85 on the right: farmhouse, barn, silo, wheat fields, and the pasture with Rick's horse (two horses are summoned at the end of the build) |
| Army barricade | around (608, 688) | Sandbags, chain-link, a watch tower, army trucks, tents, bodies where I-85 meets downtown |
| Downtown Atlanta | 470-750, 370-670 | 5 x 5 street grid, towers of 2 to 16 floors with ladder cores, some collapsed, parked and burnt cars, manholes, dead street lamps |
| Department store | 558-602, 518-562 | Five floors, shop windows, fire escape to the roof, Merle's pipe, chain and blood on the roof |
| The tank | (610, 510) | In the intersection, ringed by burnt cars |
| Construction site | 678-722, 398-442 | Steel frame, crane, the box truck; the red sports car out front |
| Skyline | (640, 480), (580, 420) | The tallest tower with its gold pyramid and spire; the round glass hotel tower |
| Vatos | 680-725, 680-720 | The nursing home just south-east of downtown, behind a fence, boarded windows, cars barricading the gate |
| Interstate north and exit | (490, 375) north to the map edge, exit at (470, 240) | Out of downtown to the north-west; the exit road and a dirt track lead straight to the camp |
| Quarry camp | 380-445, 190-237 | Dale's RV with the roof lookout, tents, campfire, laundry line, the group's cars, a lookout |
| Quarry lake | centre (360, 300) | Terraced pit with the lake at the bottom, below the camp |
| Jim's graves | (400, 175) | Mounds with wooden markers just north of the camp |
| CDC (Zone 5) | 800-942, 100-208 | North-east of downtown up its own road: concrete and dark-glass building, sealed blast doors, loading dock, fence and gate, sandbag nests, army trucks, body bags |

## Story hooks

Once the map is built, Chapter 1 uses fixed spots instead of distances from the player: the camp is
(410, 217), the CDC is at its gate (860, 210), and a restarted story begins outside the department store.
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
