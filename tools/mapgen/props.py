"""Reusable builds: cars, houses, towers, shops, tents and small props. All take a Structure and a random.Random."""
from core import Structure

CAR_COLORS = ["white", "light_gray", "gray", "black", "red", "blue", "brown", "green", "cyan", "white", "light_gray",
              "black", "orange", "yellow"]
RUST = ["brown", "orange", "gray", "light_gray"]
LOOT_HOUSE = "minecraft:chests/village/village_plains_house"
LOOT_TOOLS = "minecraft:chests/village/village_toolsmith"
LOOT_MED = "minecraft:chests/village/village_temple"
LOOT_ARMY = "minecraft:chests/village/village_weaponsmith"


def chest(facing, loot):
    return 'chest[facing=%s]{LootTable:"%s"}' % (facing, loot)


# ---------- vehicles ----------

def car(name, x, y, z, r, rng, kind="sedan", color=None, wreck=None):
    """A car pointing along local +x. kind: sedan, van, pickup, taxi, police, ambulance. wreck: None, rust, burnt."""
    L = {"sedan": 5, "taxi": 5, "police": 5, "van": 6, "pickup": 6, "ambulance": 6}[kind]
    s = Structure(name, x, y, z, r, L, 3)
    color = color or {"taxi": "yellow", "police": "black", "ambulance": "white"}.get(kind) or rng.choice(CAR_COLORS)
    if wreck is None:
        wreck = rng.choices([None, "rust", "burnt"], [6, 3, 1])[0]
    if wreck == "rust":
        color = rng.choice(RUST)
    body = f"{color}_concrete" if wreck != "burnt" else "black_concrete"
    top = f"{color}_carpet" if wreck != "burnt" else "black_carpet"
    glass = "glass" if wreck != "burnt" else "air"
    wheel = "coal_block" if wreck != "burnt" else "blackstone"
    for i in range(L):
        for j in range(3):
            s.set(i, 0, j, wheel if (i in (0, L - 1) and j in (0, 2) and kind != "van") or
                  (kind == "van" and i in (1, L - 2) and j in (0, 2)) else body)
    if kind in ("sedan", "taxi", "police"):
        s.fill(0, 1, 0, 0, 1, 2, top)
        s.fill(L - 1, 1, 0, L - 1, 1, 2, top)
        for i in range(1, L - 1):
            s.set(i, 1, 0, glass)
            s.set(i, 1, 2, glass)
            s.set(i, 2, 0, top)
            s.set(i, 2, 1, top)
            s.set(i, 2, 2, top)
        s.set(1, 1, 1, "glass" if wreck != "burnt" else "air")
        s.set(2, 1, 1, "spruce_stairs[facing=west]" if wreck != "burnt" else "air")
        if kind == "taxi":
            s.set(2, 2, 1, "yellow_concrete")
        if kind == "police":
            s.set(i, 2, 0, "white_carpet")
            s.set(2, 3, 0, "red_stained_glass")
            s.set(2, 3, 2, "blue_stained_glass")
            s.set(2, 2, 1, "black_concrete")
    elif kind in ("van", "ambulance"):
        s.fill(0, 1, 0, 0, 1, 2, glass)
        s.fill(1, 1, 0, L - 1, 2, 2, body)
        s.fill(1, 1, 1, L - 2, 1, 1, "air")
        s.set(1, 1, 0, glass)
        s.set(1, 1, 2, glass)
        s.fill(0, 2, 0, 0, 2, 2, top)
        s.fill(1, 3, 0, L - 1, 3, 2, top)
        if kind == "ambulance":
            s.fill(2, 2, 0, L - 1, 2, 0, "red_concrete")
            s.fill(2, 2, 2, L - 1, 2, 2, "red_concrete")
            s.set(2, 3, 1, "red_stained_glass")
    elif kind == "pickup":
        s.fill(0, 1, 0, 0, 1, 2, top)
        s.fill(1, 1, 0, 2, 1, 2, glass)
        s.set(1, 1, 1, "air")
        s.set(2, 1, 1, "spruce_stairs[facing=west]" if wreck != "burnt" else "air")
        s.fill(1, 2, 0, 2, 2, 2, top)
        s.fill(3, 1, 0, L - 1, 1, 0, body)
        s.fill(3, 1, 2, L - 1, 1, 2, body)
        s.set(L - 1, 1, 1, body)
        if rng.random() < 0.4:
            s.set(4, 1, 1, rng.choice(["barrel[facing=up]", "hay_block", "oak_planks"]))
    if wreck and rng.random() < 0.5:
        s.erase(rng.randrange(1, L - 1), 1, rng.choice([0, 2]))   # smashed window
    return s


def army_truck(name, x, y, z, r, rng):
    s = Structure(name, x, y, z, r, 8, 3)
    g = "green_concrete"
    for i in range(8):
        for j in range(3):
            s.set(i, 0, j, "coal_block" if i in (0, 3, 6, 7) and j in (0, 2) else g)
    s.fill(0, 1, 0, 1, 2, 2, g)
    s.fill(0, 2, 0, 0, 2, 2, "glass")
    s.fill(2, 1, 0, 7, 1, 0, "green_terracotta")
    s.fill(2, 1, 2, 7, 1, 2, "green_terracotta")
    for i in (2, 4, 7):
        s.set(i, 2, 0, "spruce_fence")
        s.set(i, 2, 2, "spruce_fence")
    s.fill(2, 3, 0, 7, 3, 2, "green_wool")
    s.fill(0, 3, 0, 1, 3, 2, "green_carpet")
    if rng.random() < 0.6:
        s.set(4, 1, 1, chest("south", LOOT_ARMY))
    return s


def tank(name, x, y, z, r):
    s = Structure(name, x, y, z, r, 9, 5)
    o = "green_terracotta"
    s.fill(0, 0, 0, 8, 0, 0, "coal_block")
    s.fill(0, 0, 4, 8, 0, 4, "coal_block")
    s.fill(0, 0, 1, 8, 0, 3, o)
    s.fill(0, 1, 0, 8, 1, 4, o)
    s.fill(0, 1, 0, 8, 1, 0, "green_concrete")
    s.fill(0, 1, 4, 8, 1, 4, "green_concrete")
    s.fill(3, 2, 1, 6, 2, 3, o)
    s.fill(3, 3, 1, 6, 3, 3, "green_carpet")
    s.set(5, 3, 2, "iron_trapdoor[half=bottom,open=true,facing=north]")
    s.fill(-4, 2, 2, 2, 2, 2, "polished_basalt[axis=x]")
    return s


def rv(name, x, y, z, r, rng):
    s = Structure(name, x, y, z, r, 10, 4)
    for i in range(10):
        for j in range(4):
            s.set(i, 0, j, "coal_block" if i in (1, 2, 7) and j in (0, 3) else "white_terracotta")
    s.fill(0, 1, 0, 9, 3, 3, "white_concrete")
    s.fill(1, 1, 1, 8, 2, 2, "air")
    s.fill(0, 2, 0, 0, 2, 3, "glass")
    s.fill(0, 3, 0, 0, 3, 3, "light_gray_carpet")
    for i in (2, 5, 8):
        s.set(i, 2, 0, "glass")
        s.set(i, 2, 3, "glass")
    s.fill(1, 1, 3, 7, 1, 3, "brown_concrete")
    s.set(4, 1, 0, "air")
    s.set(4, 2, 0, "air")
    s.fill(2, 4, 0, 9, 4, 3, "light_gray_carpet")
    s.fill(3, 2, -2, 6, 2, -1, "green_carpet")     # awning floor marker is replaced below
    s.fill(3, 2, -2, 6, 2, -1, "air")
    s.fill(3, 3, -2, 6, 3, -1, "green_wool")
    s.set(3, 1, -2, "spruce_fence")
    s.set(6, 1, -2, "spruce_fence")
    s.set(3, 2, -2, "spruce_fence")
    s.set(6, 2, -2, "spruce_fence")
    s.set(8, 1, 1, chest("west", LOOT_HOUSE))
    s.set(6, 1, 2, "crafting_table")
    s.set(2, 1, 2, "white_bed[facing=east,part=foot]")
    s.set(3, 1, 2, "white_bed[facing=east,part=head]")
    s.set(5, 5, 2, "spruce_stairs[facing=west]")    # lookout chair on the roof
    s.set(9, 1, 0, "ladder[facing=east]")
    return s


# ---------- houses and buildings ----------

WALLS = ["oak_planks", "spruce_planks", "birch_planks", "white_terracotta", "bricks", "light_gray_concrete",
         "white_concrete", "stripped_birch_log[axis=y]"]
ROOFS = ["dark_oak", "spruce", "stone_brick", "cobblestone", "brick", "deepslate_brick"]


def house(name, x, y, z, r, rng, w=None, d=None, floors=None, wall=None, roof=None, burnt=None, found=1):
    w = w or rng.choice([7, 9, 9, 11])
    d = d or rng.choice([7, 8, 9])
    floors = floors or rng.choice([1, 1, 2])
    wall = wall or rng.choice(WALLS)
    roof = roof or rng.choice(ROOFS)
    burnt = rng.random() < 0.08 if burnt is None else burnt
    s = Structure(name, x, y, z, r, w, d)
    trim = rng.choice(["stripped_oak_log[axis=y]", "stripped_spruce_log[axis=y]", "white_concrete", wall])
    s.fill(0, -found, 0, w - 1, -1, d - 1, "cobblestone")
    s.fill(0, 0, 0, w - 1, 0, d - 1, rng.choice(["oak_planks", "spruce_planks", "polished_andesite"]))
    H = 4 * floors
    for f in range(floors):
        y0 = 1 + 4 * f
        s.fill(0, y0, 0, w - 1, y0 + 2, 0, wall)
        s.fill(0, y0, d - 1, w - 1, y0 + 2, d - 1, wall)
        s.fill(0, y0, 0, 0, y0 + 2, d - 1, wall)
        s.fill(w - 1, y0, 0, w - 1, y0 + 2, d - 1, wall)
        for cx, cz in ((0, 0), (w - 1, 0), (0, d - 1), (w - 1, d - 1)):
            s.fill(cx, y0, cz, cx, y0 + 2, cz, trim)
        s.fill(1, y0 + 3, 1, w - 2, y0 + 3, d - 2, "oak_planks")
        s.fill(0, y0 + 3, 0, w - 1, y0 + 3, d - 1, trim if "log" not in trim else "stripped_oak_log[axis=x]")
        s.fill(1, y0 + 3, 1, w - 2, y0 + 3, d - 2, "oak_planks" if f < floors - 1 else "spruce_planks")
        # windows
        for xx in range(2, w - 2, 3):
            for zz in (0, d - 1):
                s.set(xx, y0 + 1, zz, window(rng))
        for zz in range(2, d - 2, 3):
            for xx in (0, w - 1):
                s.set(xx, y0 + 1, zz, window(rng))
    if floors > 1:
        s.set(1, 4, d - 2, "air")
        for yy in range(1, 5):
            s.set(1, yy, d - 3, "ladder[facing=north]")
    # door
    mid = w // 2
    s.set(mid, 1, 0, "spruce_door[facing=north,half=lower,hinge=left]" if rng.random() < 0.7 else "air")
    s.set(mid, 2, 0, "spruce_door[facing=north,half=upper,hinge=left]" if s.get(mid, 1, 0) != "air" else "air")
    s.set(mid, 0, -1, "cobblestone_slab")
    # gable roof, ridge along x
    stairs = f"{roof}_stairs"
    half = (d + 1) // 2
    for i in range(half + 1):
        yy = H + i
        zf, zb = i - 1, d - i
        if zf > zb:
            break
        for xx in range(-1, w + 1):
            if zf == zb:
                s.set(xx, yy, zf, f"{roof}_slab" if roof not in ("dark_oak", "spruce") else f"{roof}_slab")
            else:
                s.set(xx, yy, zf, f"{stairs}[facing=south]")
                s.set(xx, yy, zb, f"{stairs}[facing=north]")
        if zf + 1 <= zb - 1:
            s.fill(0, yy, zf + 1, 0, yy, zb - 1, wall)
            s.fill(w - 1, yy, zf + 1, w - 1, yy, zb - 1, wall)
    # porch
    if rng.random() < 0.5:
        s.fill(1, 0, -3, w - 2, 0, -1, "spruce_slab[type=top]")
        s.set(1, 1, -3, "spruce_fence")
        s.set(1, 2, -3, "spruce_fence")
        s.set(w - 2, 1, -3, "spruce_fence")
        s.set(w - 2, 2, -3, "spruce_fence")
        s.fill(1, 3, -3, w - 2, 3, -1, "spruce_slab")
        s.set(mid, 0, -1, "spruce_slab[type=top]")
    # inside
    s.set(w - 2, 1, d - 2, chest("west", LOOT_HOUSE))
    s.set(1, 1, 1, "crafting_table" if rng.random() < 0.3 else "barrel[facing=up]")
    s.set(w - 2, 1, 1, "oak_fence")
    s.set(w - 2, 2, 1, "oak_pressure_plate")
    if rng.random() < 0.6:
        s.set(2, 1, d - 2, "red_bed[facing=east,part=foot]")
        s.set(3, 1, d - 2, "red_bed[facing=east,part=head]")
    for _ in range(rng.randint(0, 3)):
        s.set(rng.randrange(1, w - 1), 3, rng.randrange(1, d - 1), "cobweb")
    damage(s, rng, w, H, d, 0.03 if not burnt else 0.18, burnt)
    return s


def window(rng):
    return rng.choices(["glass", "air", "oak_planks", "spruce_trapdoor[facing=north,open=true]"], [6, 3, 2, 1])[0]


def damage(s, rng, w, h, d, p, burnt=False):
    for key in list(s.blocks):
        if rng.random() < p:
            b = s.blocks[key]
            if "door" in b or "chest" in b or "ladder" in b or "bed" in b:
                continue
            if burnt:
                s.blocks[key] = rng.choice(["air", "air", "coal_block", "blackstone", "black_concrete"])
            else:
                s.blocks[key] = "air" if key[1] > s.oy else b
    if burnt:
        for key, b in list(s.blocks.items()):
            if "planks" in b or "log" in b:
                s.blocks[key] = rng.choice(["coal_block", "blackstone", b])


TOWER_WALLS = ["stone_bricks", "bricks", "light_gray_concrete", "white_concrete", "quartz_block", "smooth_stone",
               "gray_concrete", "cyan_terracotta", "polished_andesite", "mud_bricks"]
TOWER_GLASS = ["glass", "gray_stained_glass", "light_blue_stained_glass", "black_stained_glass", "glass"]


def tower(name, x0, z0, x1, z1, y, floors, rng, wall=None, glass=None, front="north", collapse=None, store=False):
    """An office or apartment block covering [x0..x1] x [z0..z1] (world coords, no rotation)."""
    s = Structure(name, x0, y, z0, 0, x1 - x0 + 1, z1 - z0 + 1)
    w, d = x1 - x0 + 1, z1 - z0 + 1
    wall = wall or rng.choice(TOWER_WALLS)
    glass = glass or rng.choice(TOWER_GLASS)
    trim = rng.choice(["smooth_stone", "polished_andesite", "stone_bricks", "light_gray_concrete", wall])
    style = rng.choice(["grid", "bands", "grid"])
    H = 4 * floors
    s.fill(0, -1, 0, w - 1, -1, d - 1, "stone")
    for f in range(floors):
        yb = 4 * f
        s.fill(0, yb, 0, w - 1, yb, d - 1, "smooth_stone" if f else "polished_andesite")
        for yy in range(yb + 1, yb + 4):
            band = yy in (yb + 1, yb + 2) and (f > 0 or not store)
            for xx in range(w):
                for zz in (0, d - 1):
                    s.set(xx, yy, zz, facade(xx, yy - yb, band, style, wall, glass, trim, xx in (0, w - 1)))
            for zz in range(1, d - 1):
                for xx in (0, w - 1):
                    s.set(xx, yy, zz, facade(zz, yy - yb, band, style, wall, glass, trim, False))
        if store and f == 0:
            # wide shop windows on the ground floor
            for xx in range(1, w - 1):
                for zz in (0, d - 1):
                    s.set(xx, 1, zz, glass)
                    s.set(xx, 2, zz, glass)
                    s.set(xx, 3, zz, trim)
            for zz in range(1, d - 1):
                for xx in (0, w - 1):
                    s.set(xx, 1, zz, glass)
                    s.set(xx, 2, zz, glass)
    # roof
    s.fill(0, H, 0, w - 1, H, d - 1, "smooth_stone")
    for xx in range(w):
        s.set(xx, H + 1, 0, trim)
        s.set(xx, H + 1, d - 1, trim)
    for zz in range(d):
        s.set(0, H + 1, zz, trim)
        s.set(w - 1, H + 1, zz, trim)
    for _ in range(max(1, w * d // 120)):
        ax, az = rng.randrange(2, w - 3), rng.randrange(2, d - 3)
        s.fill(ax, H + 1, az, ax + 1, H + 1, az + 1, rng.choice(["iron_block", "light_gray_concrete", "smooth_stone"]))
    if rng.random() < 0.35 and w > 8 and d > 8:
        ax, az = rng.randrange(2, w - 5), rng.randrange(2, d - 5)
        s.fill(ax, H + 1, az, ax + 2, H + 2, az + 2, "spruce_fence")
        s.fill(ax, H + 3, az, ax + 2, H + 5, az + 2, "spruce_planks")      # water tank
    # stair core: ladder up through every floor, the roof hatch included
    lx, lz = 1, d - 2
    for yy in range(1, H + 1):
        s.set(lx, yy, lz, "ladder[facing=north]")
    for f in range(1, floors + 1):
        s.set(lx, 4 * f, lz, "ladder[facing=north]")
    # doors on the front
    fx = w // 2
    door_side = {"north": (fx, 0), "south": (fx, d - 1), "west": (0, d // 2), "east": (w - 1, d // 2)}[front]
    dx, dz = door_side
    for yy in (1, 2):
        s.set(dx, yy, dz, "air")
        if front in ("north", "south"):
            s.set(dx - 1, yy, dz, "air")
        else:
            s.set(dx, yy, dz - 1, "air")
    # furniture and loot on some floors
    for f in range(floors):
        if rng.random() < 0.5:
            cx, cz = rng.randrange(2, w - 2), rng.randrange(2, d - 2)
            s.set(cx, 4 * f + 1, cz, chest("south", rng.choice([LOOT_HOUSE, LOOT_TOOLS])))
        for _ in range(rng.randint(1, 4)):
            s.set(rng.randrange(1, w - 1), 4 * f + 3, rng.randrange(1, d - 1), "cobweb")
        for _ in range(w * d // 60):
            s.set(rng.randrange(2, w - 2), 4 * f + 1, rng.randrange(2, d - 2),
                  rng.choice(["oak_planks", "barrel[facing=up]", "spruce_slab", "white_carpet", "gray_carpet"]))
    # broken windows
    for key, b in list(s.blocks.items()):
        if "glass" in b and rng.random() < 0.12:
            s.blocks[key] = "air"
    # collapse: the top floors are gone and lie in a heap next to the building
    collapse = rng.random() < 0.15 if collapse is None else collapse
    rubble = []
    if collapse and floors > 3:
        cut = 4 * rng.randint(max(2, floors // 2), floors - 1)
        for key in list(s.blocks):
            lx_, ly_, lz_ = key[0] - x0, key[1] - y, key[2] - z0
            slope = cut + (lx_ * 3 // max(1, w)) * 2 - (lz_ * 2 // max(1, d))
            if ly_ > slope:
                del s.blocks[key]
        side = rng.choice(["n", "s", "e", "w"])
        for _ in range(w * d // 2):
            rx = rng.randrange(-3, w + 3)
            rz = rng.randrange(-3, d + 3)
            if 0 <= rx < w and 0 <= rz < d:
                continue
            rubble.append((x0 + rx, z0 + rz))
        for (rx, rz) in rubble:
            ht = rng.randint(0, 2)
            for yy in range(0, ht + 1):
                s.blocks[(rx, y + yy, rz)] = rng.choice(["cobblestone", "gravel", wall, "stone_brick_stairs[facing=east]",
                                                          "andesite", "cobblestone_slab"])
    return s, H


def facade(i, yy, band, style, wall, glass, trim, corner):
    if corner:
        return trim
    if style == "bands":
        return glass if band else wall
    if band and i % 3 != 0:
        return glass
    return wall if i % 3 else trim


def shop(name, x, y, z, r, rng, w=None, d=None, floors=2, awning=None, wall=None):
    """Main street shop: big front windows, flat roof, awning. Front faces local north."""
    w = w or rng.choice([9, 11, 12, 13])
    d = d or rng.choice([10, 12])
    wall = wall or rng.choice(["bricks", "bricks", "mud_bricks", "white_terracotta", "stone_bricks", "light_gray_concrete"])
    s = Structure(name, x, y, z, r, w, d)
    H = 4 * floors
    s.fill(0, 0, 0, w - 1, 0, d - 1, "polished_andesite")
    s.fill(0, 1, 0, w - 1, H, d - 1, wall)
    s.fill(1, 1, 1, w - 2, H - 1, d - 2, "air")
    for f in range(1, floors):
        s.fill(1, 4 * f, 1, w - 2, 4 * f, d - 2, "spruce_planks")
    s.fill(1, 1, 0, w - 2, 3, 0, "glass")
    s.fill(w // 2, 1, 0, w // 2, 2, 0, "air")
    for f in range(1, floors):
        for xx in range(1, w - 1, 2):
            s.set(xx, 4 * f + 2, 0, window(rng))
    s.fill(0, H + 1, 0, w - 1, H + 1, 0, wall)
    awning = awning or rng.choice(["red", "green", "blue", "white", "brown", "gray"])
    s.fill(0, 4, -1, w - 1, 4, -1, f"{awning}_wool")
    s.fill(1, 1, d - 2, 3, 1, d - 2, "spruce_slab[type=top]")   # counter
    s.set(w - 2, 1, d - 2, chest("west", rng.choice([LOOT_HOUSE, LOOT_TOOLS])))
    for xx in range(2, w - 2, 3):
        s.set(xx, 1, d // 2, "oak_planks")
        s.set(xx, 2, d // 2, "barrel[facing=up]")
    if floors > 1:
        for yy in range(1, 5):
            s.set(w - 2, yy, 1, "ladder[facing=south]")
        s.set(w - 2, 4, 1, "ladder[facing=south]")
    damage(s, rng, w, H, d, 0.02)
    for key, b in list(s.blocks.items()):
        if b == "glass" and rng.random() < 0.3:
            s.blocks[key] = "air"
    return s


def tent(name, x, y, z, r, color):
    s = Structure(name, x, y, z, r, 4, 3)
    s.fill(0, 0, 0, 3, 0, 0, f"{color}_wool")
    s.fill(0, 0, 2, 3, 0, 2, f"{color}_wool")
    s.fill(0, 1, 1, 3, 1, 1, f"{color}_wool")
    s.fill(0, 0, 1, 3, 0, 1, "white_carpet")
    s.set(3, 0, 1, f"{color}_wool")
    return s


def street_lamp(s, x, y, z, rng):
    s.blocks[(x, y, z)] = "andesite_wall"
    s.blocks[(x, y + 1, z)] = "andesite_wall"
    s.blocks[(x, y + 2, z)] = "andesite_wall"
    s.blocks[(x, y + 3, z)] = "redstone_lamp" if rng.random() < 0.85 else "air"


def body(s, x, y, z, rng, sheet=False):
    """A corpse: bones, sometimes under a sheet."""
    s.blocks[(x, y, z)] = "white_carpet" if sheet else rng.choice(["bone_block[axis=x]", "bone_block[axis=z]", "brown_carpet"])
