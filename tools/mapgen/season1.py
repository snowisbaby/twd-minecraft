"""Season 1 map: Newnan/King County, I-85 and Atlanta, as in the show (a private fan replica).

World layout (x east, z south), 1024 x 1024 blocks from (0, 0). Ground level y = -52 (grass on top).
Follows the real geography Rick travels: King County (Harrison Memorial, the sheriff's department, the
Grimes and Jones houses, the park) in the south-west; I-85 runs north-east past the lone gas station and
the farm with the horse into downtown Atlanta (department store, tank, construction site, Vatos). North of
downtown the road splits: an interstate north-west to the quarry camp exit, and a road north-east to the CDC.
The Chattahoochee runs down the west side.
"""
import math
import random
import numpy as np

import props as P
from core import (Terrain, Structure, Step, TILE, value_noise, box_blur, polyline_field, point_along,
                  polyline_length, fill_cmd)

W, D, G = 1024, 1024, -52
SEED = 1951

# zone ids (foliage rules)
RURAL, WOODS, CITY, TOWN, FARM, QUARRY, CDC, CAMP, SHORE, PARK = range(10)

# ---------- layout ----------

CITY_R = (470, 370, 750, 670)
TOWN_R = (60, 740, 350, 1010)
TOWN_OFF = (20, 270)               # King County's builder is written at these offsets
FARM_R = (520, 725, 690, 880)
CDC_AREA = (800, 100, 942, 208)
CDC_OFF = (80, 70)                 # the CDC, camp, Vatos and barricade builders are written at these offsets
CAMP_AREA = (380, 190, 445, 237)
CAMP_OFF = (-385, -125)
NURSING = (680, 680, 725, 720)
NURSING_OLD = (690, 250, 735, 290)
NURSING_OFF = (-10, 430)
CHECKPOINT_OFF = (70, 200)
QUARRY_C = (360, 300, 62, 46)    # cx, cz, rx, rz

CITY_XS = [490, 550, 610, 670, 730]          # streets running north-south
CITY_ZS = [390, 450, 510, 570, 630]          # streets running east-west
HIGHWAY = [(350, 870), (400, 840), (470, 780), (540, 720), (585, 692), (610, 666)]   # I-85, Newnan to downtown
NORTH_INTERSTATE = [(490, 375), (484, 300), (472, 200), (478, 0)]                   # out of downtown to the north-west
RIVER = [(200, 0), (240, 200), (220, 380), (160, 520), (80, 640), (15, 720), (0, 760)]   # the Chattahoochee

HIGHWAY_K, STREET_K, ROAD_K, DIRT_K = 1, 2, 3, 4
ROADS = (
    [(STREET_K, [(x, 375), (x, 666)]) for x in CITY_XS] +
    [(STREET_K, [(475, z), (745, z)]) for z in CITY_ZS] +
    [(STREET_K, [(60, 870), (350, 870)]),                    # King County main street
     (ROAD_K, [(0, 870), (60, 870)]),
     (ROAD_K, [(80, 800), (340, 800)]), (ROAD_K, [(80, 950), (340, 950)])] +
    [(ROAD_K, [(x, 750), (x, 1000)]) for x in (100, 160, 220, 280)] +
    [(ROAD_K, [(470, 240), (446, 232)]),                       # interstate exit to the quarry
     (DIRT_K, [(446, 232), (432, 222)]),                       # camp track
     (ROAD_K, [(745, 390), (800, 390), (860, 320), (860, 206)]),  # north-east to the CDC gate
     (ROAD_K, [(730, 666), (750, 680), (750, 700)]),           # to Vatos
     (DIRT_K, [(750, 700), (731, 700)]),
     (HIGHWAY_K, HIGHWAY),
     (HIGHWAY_K, NORTH_INTERSTATE)]
)
ROAD_HALF = {HIGHWAY_K: 9.5, STREET_K: 7.5, ROAD_K: 4.5, DIRT_K: 2.5}

PLACES = {   # name: (x, z, label for the sketch)
    "start": (575, 575, "Story start: outside the department store"),
    "store": (580, 540, "Department store (Merle's rooftop)"),
    "tank": (610, 510, "The tank"),
    "plaza": (520, 480, "Downtown plaza"),
    "construction": (700, 420, "Construction site (box truck)"),
    "westin": (580, 420, "Round glass hotel tower"),
    "bofa": (640, 480, "Tallest tower (gold spire)"),
    "barricade": (608, 688, "Army barricade"),
    "highway": (470, 790, "I-85: outbound lanes jammed"),
    "hospital": (317, 900, "Harrison Memorial Hospital"),
    "sheriff": (240, 850, "King County Sheriff's Dept."),
    "grimes": (130, 964, "Grimes house"),
    "jones": (130, 936, "Morgan & Duane's house"),
    "park": (190, 915, "Park (bicycle girl)"),
    "gas": (428, 862, "Gas station (opening scene)"),
    "farm": (560, 750, "Farm (Rick's horse)"),
    "vatos": (702, 700, "Vatos (nursing home)"),
    "exit": (468, 240, "Interstate exit to the quarry"),
    "camp": (410, 217, "Quarry camp"),
    "quarry": (360, 300, "Quarry lake"),
    "graves": (400, 175, "Jim's graves"),
    "cdc": (860, 150, "CDC (Zone 5)"),
}


def skyscraper_spire(x0, z0, x1, z1, y, rng):
    """The city's tallest tower: a stepped granite shaft with a gold lattice pyramid and spire."""
    s = Structure("tallest tower", x0, y, z0, 0)
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    half, top = 13, 96
    for yy in range(0, top):
        h = half - (yy > 70) * 2 - (yy > 84) * 2
        for dx in range(-h, h + 1):
            for dz in range(-h, h + 1):
                edge = abs(dx) == h or abs(dz) == h
                if yy == 0 or yy % 4 == 0:
                    s.blocks[(cx + dx, y + yy, cz + dz)] = "smooth_stone" if not edge else "granite"
                elif edge:
                    corner = abs(dx) == h and abs(dz) == h
                    s.blocks[(cx + dx, y + yy, cz + dz)] = (
                        "polished_granite" if corner or (dx + dz) % 3 == 0 else "brown_stained_glass")
    for i in range(0, 10):          # gold pyramid
        h = 9 - i
        for dx in range(-h, h + 1):
            for dz in range(-h, h + 1):
                if abs(dx) == h or abs(dz) == h:
                    s.blocks[(cx + dx, y + top + i, cz + dz)] = "gold_block" if (dx + dz + i) % 2 == 0 else "air"
    for yy in range(top + 10, top + 26):    # spire
        s.blocks[(cx, y + yy, cz)] = "gold_block" if yy < top + 20 else "lightning_rod[facing=up]"
    for yy in range(1, top):
        s.blocks[(cx - half + 1, y + yy, cz)] = "ladder[facing=east]"
    for (dx, dz) in ((0, half), (1, half)):
        s.blocks[(cx + dx, y + 1, cz + dz)] = "air"
        s.blocks[(cx + dx, y + 2, cz + dz)] = "air"
    return s


def round_tower(x0, z0, x1, z1, y, rng):
    """The round glass hotel tower with the ring on top."""
    s = Structure("round glass tower", x0, y, z0, 0)
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    R_, top = 11, 72
    for yy in range(0, top + 6):
        r = R_ + 2 if top <= yy < top + 5 else R_
        for dx in range(-r - 1, r + 2):
            for dz in range(-r - 1, r + 2):
                d = (dx * dx + dz * dz) ** 0.5
                if yy % 4 == 0 and d <= r:
                    s.blocks[(cx + dx, y + yy, cz + dz)] = "smooth_stone" if yy < top else "gray_concrete"
                elif r - 1 < d <= r:
                    s.blocks[(cx + dx, y + yy, cz + dz)] = ("gray_concrete" if yy >= top else
                                                            ("light_blue_stained_glass" if rng.random() > 0.08 else "air"))
    for dx in range(-3, 4):          # base podium
        for yy in range(1, 3):
            s.blocks[(cx + dx, y + yy, cz + R_)] = "air"
    for yy in range(1, top + 5):
        s.blocks[(cx, y + yy, cz + R_ - 2)] = "ladder[facing=north]"
    return s


class Season1:
    def __init__(self):
        self.t = Terrain(W, D, G, SEED)
        self.rng = random.Random(SEED)
        self.structures = []
        self.extra = {}   # per-tile loose blocks (lamps, walls, plants on roads): (x, y, z) -> block
        self.off = (0, 0)  # offset applied to structures while a builder written at other coordinates runs

    # ---------- terrain ----------
    def plan_terrain(self):
        t, nrng = self.t, np.random.default_rng(SEED)
        n = 0.55 * value_noise(W, D, 150, nrng) + 0.3 * value_noise(W, D, 60, nrng) + 0.15 * value_noise(W, D, 22, nrng)
        strength = np.full((W, D), 3.0)
        woods = np.maximum(np.maximum(t.rect_mask(0, 0, 1023, 300, 60), t.rect_mask(0, 300, 330, 700, 50)),
                           np.maximum(t.rect_mask(760, 720, 1023, 1023, 60), t.rect_mask(800, 260, 1023, 640, 50)))
        strength += 6 * woods
        strength = box_blur(strength, 20)
        t.h = np.clip(np.rint(strength * (n - 0.42) * 2.6), 0, None).astype(int)
        # zones
        t.zone[:] = RURAL
        wz = (woods > 0.5) & (n > 0.38)
        t.zone[wz] = WOODS
        for (x0, z0, x1, z1), zid, feather in [(CITY_R, CITY, 25), (TOWN_R, TOWN, 25), (FARM_R, FARM, 20),
                                                (CDC_AREA, CDC, 25), (CAMP_AREA, CAMP, 18), (NURSING, CITY, 12)]:
            m = t.rect_mask(x0, z0, x1, z1, feather)
            t.flatten(m * (0.8 if zid == FARM else 1.0))
            t.zone[t.rect_mask(x0, z0, x1, z1) > 0] = zid
        # roads: flatten a band, remember the road fields for painting
        self.road_fields = []
        for kind, pts in ROADS:
            half = ROAD_HALF[kind]
            dist, side, along, sdir = polyline_field(t, pts, half + 10)
            t.flatten(np.clip(1 - (dist - half) / 9, 0, 1))
            self.road_fields.append((kind, pts, dist, side, along, sdir))
        # quarry: terraced pit with a pond, raised rim
        cx, cz, rx, rz = QUARRY_C
        e = t.ellipse(cx, cz, rx, rz)
        rim = (e >= 1) & (e < 1.8)
        t.h[rim] += np.rint(4 * (1 - (e[rim] - 1) / 0.8)).astype(int)
        pit = e < 1
        depth = 10 * (1 - e[pit]) ** 0.9
        t.h[pit] = -np.minimum(9, 3 * np.ceil(depth / 3)).astype(int)
        t.water[pit] = -7
        t.water[pit & (e > 0.55)] = -99
        t.zone[e < 1.25] = QUARRY
        # river
        dist, side, along, sdir = polyline_field(t, RIVER, 16)
        n2 = value_noise(W, D, 40, nrng)
        width = 5.5 + 2.5 * n2
        riv = dist < width
        t.h[riv] = -np.clip(np.rint(4 * (1 - (dist[riv] / width[riv]) ** 2) + 0.5), 1, 4).astype(int)
        t.water[riv] = -1
        bank = (dist >= width) & (dist < width + 4)
        t.h[bank] = np.minimum(t.h[bank], 0)
        t.zone[bank] = SHORE
        self.river = (dist, width)

    def paint_surface(self):
        t, rng = self.t, np.random.default_rng(SEED + 1)
        M = t.mat
        r = rng.random((W, D))
        n = value_noise(W, D, 18, rng)
        s = t.surf
        z = t.zone
        s[(z == WOODS) & (n > 0.62)] = M("podzol")
        s[(z == WOODS) & (n < 0.3)] = M("coarse_dirt")
        s[(z == RURAL) & (n > 0.8)] = M("coarse_dirt")
        s[(z == CITY) & (r < 0.5)] = M("coarse_dirt")
        s[(z == CITY) & (r < 0.25)] = M("gravel")
        s[(z == CITY) & (n > 0.6)] = M("grass_block")
        s[(z == CAMP) & (n > 0.5)] = M("coarse_dirt")
        s[(z == CDC)] = M("grass_block")
        q = z == QUARRY
        s[q & (t.h < 0)] = M("stone")
        s[q & (t.h < 0) & (r < 0.3)] = M("andesite")
        s[q & (t.h < 0) & (r > 0.8)] = M("gravel")
        s[q & (t.h > 0) & (n > 0.55)] = M("stone")
        s[q & (t.h == -9)] = M("gravel")
        shore = z == SHORE
        s[shore] = M("sand")
        s[shore & (n > 0.5)] = M("gravel")
        s[shore & (r < 0.2)] = M("mud")
        s[(t.water > -99) & (t.h < 0) & ~q] = M("clay")
        s[(t.water > -99) & (t.h < 0) & ~q & (n > 0.5)] = M("gravel")
        s[(t.water > -99) & (t.h < 0) & ~q & (r < 0.25)] = M("mud")
        t.sub["sand"] = "dirt"
        # roads, lowest priority first
        order = {DIRT_K: 0, ROAD_K: 1, STREET_K: 2, HIGHWAY_K: 3}
        self.median = np.zeros((W, D), bool)
        self.sidewalk = np.zeros((W, D), bool)
        for kind, pts, dist, side, along, sdir in sorted(self.road_fields, key=lambda f: order[f[0]]):
            half = ROAD_HALF[kind]
            band = (dist <= half) & (t.h == 0)
            if kind == HIGHWAY_K:
                band &= ~(t.water > -99)
            a = np.abs(side)
            asphalt = M("black_concrete")
            if kind == DIRT_K:
                s[band] = np.where(r[band] < 0.55, M("dirt_path"), M("coarse_dirt"))
                s[band & (a < 0.6) & (r < 0.6)] = 0
            elif kind == ROAD_K:
                s[band] = asphalt
                s[band & (a > half - 1)] = M("gravel")
                s[band & (a < 0.5) & ((along % 8) < 4)] = M("yellow_concrete")
            elif kind == STREET_K:
                s[band] = asphalt
                s[band & (a > 4.5)] = M("polished_andesite")
                self.sidewalk |= band & (a > 4.5)
                s[band & (a < 0.5) & ((along % 10) < 5)] = M("yellow_concrete")
            elif kind == HIGHWAY_K:
                s[band] = asphalt
                s[band & (a < 1.5)] = M("polished_andesite")
                self.median |= band & (a < 0.5)
                s[band & (np.abs(a - 5) < 0.5) & ((along % 12) < 5)] = M("white_concrete")
                s[band & (a > 8.5)] = M("gravel")
            t.road[band] = kind
            if kind != DIRT_K:
                cracks = band & (s == asphalt) & (r < 0.035)
                s[cracks] = np.where(n[cracks] > 0.5, M("cobblestone"), M("gravel"))
                s[band & (s == asphalt) & (r > 0.995)] = M("andesite")
        t.occ |= t.road > 0
        # city lots ground and the CDC grounds
        t.surf[825:906, 163:176] = M("smooth_stone")
        t.surf[805:936, 176:201] = M("black_concrete")
        for xx in range(808, 934, 4):
            t.surf[xx, 178:183] = M("white_concrete")
            t.surf[xx, 194:199] = M("white_concrete")
        t.surf[856:865, 176:209] = M("black_concrete")

    # ---------- structures ----------
    def y_at(self, x0, z0, x1, z1):
        return G + int(self.t.h[max(0, x0):x1 + 1, max(0, z0):z1 + 1].max()) + 1

    def free(self, x0, z0, x1, z1, pad=1):
        a = self.t.occ[max(0, x0 - pad):x1 + pad + 1, max(0, z0 - pad):z1 + pad + 1]
        w = self.t.water[max(0, x0):x1 + 1, max(0, z0):z1 + 1]
        r = self.reserved[max(0, x0 - pad):x1 + pad + 1, max(0, z0 - pad):z1 + pad + 1]
        return x0 >= 0 and z0 >= 0 and x1 < W and z1 < D and not a.any() and not r.any() and not (w > -99).any()

    def claim(self, x0, z0, x1, z1):
        self.t.occ[max(0, x0):x1 + 1, max(0, z0):z1 + 1] = True

    def add(self, s, claim=True, shifted=False):
        if not s.blocks:
            return s
        dx, dz = self.off
        if (dx or dz) and not shifted:
            s.blocks = {(x + dx, y, z + dz): b for (x, y, z), b in s.blocks.items()}
            s.ox, s.oz = s.ox + dx, s.oz + dz
        self.structures.append(s)
        if claim:
            x0, z0, x1, z1 = s.bbox()
            self.claim(x0, z0, x1, z1)
        return s

    def place_house(self, name, x0, z0, facing, rng, check=True, **kw):
        """facing: the side the front door faces (north, east, south, west)."""
        x0, z0 = x0 + self.off[0], z0 + self.off[1]
        w = kw.pop("w", None) or rng.choice([7, 9, 9, 11])
        d = kw.pop("d", None) or rng.choice([7, 8, 9])
        r = {"north": 0, "east": 1, "south": 2, "west": 3}[facing]
        ww, dd = (w, d) if r % 2 == 0 else (d, w)
        if check and not self.free(x0 - 3, z0 - 3, x0 + ww + 2, z0 + dd + 2, 0):
            return None
        y = self.y_at(x0, z0, x0 + ww - 1, z0 + dd - 1)
        found = y - (G + int(self.t.h[x0:x0 + ww, z0:z0 + dd].min()))
        s = P.house(name, x0, y, z0, r, rng, w=w, d=d, found=max(1, found), **kw)
        return self.add(s, shifted=True)

    def place_car(self, name, cx, cz, along_x, rng, check=True, **kw):
        cx, cz = cx + self.off[0], cz + self.off[1]
        kind = kw.pop("kind", None) or rng.choices(["sedan", "van", "pickup", "taxi"], [10, 3, 4, 1])[0]
        L = 6 if kind in ("van", "pickup", "ambulance") else 5
        flip = rng.random() < 0.5
        if along_x:
            r, x0, z0, x1, z1 = (0 if flip else 2), cx - L // 2, cz - 1, cx - L // 2 + L - 1, cz + 1
        else:
            r, x0, z0, x1, z1 = (1 if flip else 3), cx - 1, cz - L // 2, cx + 1, cz - L // 2 + L - 1
        if check and (self.t.occ_car[max(0, x0):x1 + 1, max(0, z0):z1 + 1].any() or
                      (self.t.water[max(0, x0):x1 + 1, max(0, z0):z1 + 1] > -99).any() or x0 < 0 or z0 < 0 or x1 >= W or z1 >= D):
            return None
        y = self.y_at(x0, z0, x1, z1)
        s = P.car(name, x0, y, z0, r, rng, kind=kind, **kw)
        self.t.occ_car[x0:x1 + 1, z0:z1 + 1] = True
        return self.add(s, claim=True, shifted=True)

    def build_structures(self):
        self.t.occ_car = np.zeros((W, D), bool)
        self.reserved = np.zeros((W, D), bool)
        rng = self.rng
        self.build_city(rng)
        self.off = CHECKPOINT_OFF
        self.build_checkpoint(rng)
        self.off = (0, 0)
        self.off = TOWN_OFF
        self.build_town(rng)
        self.off = (0, 0)
        self.build_gas_station(rng)
        self.build_farm(rng)
        self.off = NURSING_OFF
        self.build_nursing(rng)
        self.off = CAMP_OFF
        self.build_camp(rng)
        self.off = CDC_OFF
        self.build_cdc(rng)
        self.off = (0, 0)
        self.build_graves(rng)
        self.build_skyline_props(rng)
        self.build_bridge(rng)
        self.build_road_details(rng)
        self.build_cars(rng)
        self.build_rural_houses(rng)

    def build_city(self, rng):
        cx, cz = 610, 510
        blocks = []
        for i in range(len(CITY_XS) - 1):
            for j in range(len(CITY_ZS) - 1):
                blocks.append((CITY_XS[i] + 8, CITY_ZS[j] + 8, CITY_XS[i + 1] - 8, CITY_ZS[j + 1] - 8))
        for i in range(len(CITY_XS) - 1):
            blocks.append((CITY_XS[i] + 8, CITY_ZS[-1] + 8, CITY_XS[i + 1] - 8, 662))
        y = G + 1
        for (x0, z0, x1, z1) in blocks:
            if (x0, z0) == (558, 518):     # department store, the rooftop scene
                s, H = P.tower("department store", x0, z0, x1, z1, y, 5, rng, wall="bricks", glass="glass",
                               front="south", collapse=False, store=True)
                for yy in range(1, 4 * 5 + 1):
                    s.blocks[(x1 + 1, y + yy, z0 + 6)] = "ladder[facing=east]"     # fire escape to the roof
                self.add(s)
                continue
            if (x0, z0) == (558, 578):     # pawn shop where the story starts, facing the store
                self.add(P.shop("pawn shop", 570, y, 581, 0, rng, w=11, d=12, floors=2, awning="red", wall="bricks"))
                self.add(P.shop("diner", 583, y, 581, 0, rng, w=12, d=12, floors=1, awning="white"))
                self.add(P.shop("hardware store", 558, y, 581, 0, rng, w=11, d=12, floors=2))
                self.city_block(558, 596, x1, z1, y, rng, cx, cz)
                continue
            if (x0, z0) == (618, 458):
                self.add(skyscraper_spire(x0, z0, x1, z1, y, rng))
                continue
            if (x0, z0) == (558, 398):
                self.add(round_tower(x0, z0, x1, z1, y, rng))
                continue
            if (x0, z0) == (498, 458):
                self.build_plaza(x0, z0, x1, z1, y, rng)
                continue
            if (x0, z0) == (678, 398):
                self.build_construction(x0, z0, x1, z1, y, rng)
                continue
            self.city_block(x0, z0, x1, z1, y, rng, cx, cz)
        self.add(P.tank("tank", 603, y, 507, 0))
        # the old city hospital stand-in is left out on purpose; Season 1 never goes inside one in the city
        for xx in CITY_XS:
            for zz in range(380, 662, 22):
                for sx in (xx - 6, xx + 6):
                    if not any(abs(zz - z) < 9 for z in CITY_ZS):
                        P.street_lamp(self.extra_s(), sx, y, zz, rng)
        for zz in CITY_ZS:
            for xx in range(480, 742, 22):
                if not any(abs(xx - x) < 9 for x in CITY_XS):
                    for sz in (zz - 6, zz + 6):
                        P.street_lamp(self.extra_s(), xx, y, sz, rng)
        # manholes
        for xx in CITY_XS:
            for zz in CITY_ZS:
                self.extra[(xx + 2, G, zz + 12)] = "iron_trapdoor[half=top,facing=north]"

    def extra_s(self):
        class _S:
            pass
        o = _S()
        o.blocks = self.extra
        return o

    def city_block(self, x0, z0, x1, z1, y, rng, cx, cz):
        lots = [(x0, z0, x1, z1)]
        for _ in range(rng.randint(1, 2)):
            nl = []
            for (a, b, c, d) in lots:
                if c - a > 20 and (c - a >= d - b or rng.random() < 0.3):
                    m = rng.randint(a + 10, c - 10)
                    nl += [(a, b, m - 1, d), (m + 2, b, c, d)]
                elif d - b > 20:
                    m = rng.randint(b + 10, d - 10)
                    nl += [(a, b, c, m - 1), (a, m + 2, c, d)]
                else:
                    nl.append((a, b, c, d))
            lots = nl
        for (a, b, c, d) in lots:
            dist = math.hypot((a + c) / 2 - cx, (b + d) / 2 - cz)
            big = max(0.0, 1 - dist / 200)
            if rng.random() < 0.12 and dist > 60:
                self.parking(a, b, c, d, rng)
                continue
            floors = max(2, int(rng.randint(2, 5) + big * rng.randint(4, 12)))
            ia, ib, ic, id_ = a + rng.randint(0, 2), b + rng.randint(0, 2), c - rng.randint(0, 2), d - rng.randint(0, 2)
            front = rng.choice(["north", "south", "east", "west"])
            s, H = P.tower(f"tower {a},{b}", ia, ib, ic, id_, y, floors, rng, front=front)
            self.add(s)

    def parking(self, a, b, c, d, rng):
        M = self.t.mat
        self.t.surf[a:c + 1, b:d + 1] = M("black_concrete")
        for xx in range(a + 1, c, 4):
            self.t.surf[xx, b + 1:b + 6] = M("white_concrete")
            self.t.surf[xx, d - 5:d] = M("white_concrete")
        for xx in range(a + 3, c - 2, 4):
            if rng.random() < 0.45:
                self.place_car("parked car", xx, b + 3, False, rng)
            if rng.random() < 0.45:
                self.place_car("parked car", xx, d - 3, False, rng)
        self.claim(a, b, c, d)

    def build_plaza(self, x0, z0, x1, z1, y, rng):
        M = self.t.mat
        self.t.zone[x0:x1 + 1, z0:z1 + 1] = PARK
        self.t.surf[x0:x1 + 1, z0:z1 + 1] = 0
        mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
        self.t.surf[mx - 1:mx + 2, z0:z1 + 1] = M("polished_andesite")
        self.t.surf[x0:x1 + 1, mz - 1:mz + 2] = M("polished_andesite")
        s = Structure("fountain", mx - 3, y, mz - 3, 0, 7, 7)
        s.fill(0, -1, 0, 6, -1, 6, "stone_bricks")
        s.fill(0, 0, 0, 6, 0, 6, "stone_brick_wall")
        s.fill(1, 0, 1, 5, 0, 5, "water")
        s.fill(3, 0, 3, 3, 2, 3, "chiseled_stone_bricks")
        s.set(3, 3, 3, "stone_brick_slab")
        for (bx, bz) in ((mx - 8, mz - 3), (mx - 8, mz + 3), (mx + 8, mz - 3), (mx + 8, mz + 3)):
            s.blocks[(bx, y, bz)] = "spruce_stairs[facing=%s]" % ("east" if bx < mx else "west")
        self.add(s)
        self.claim(mx - 1, z0, mx + 1, z1)
        self.claim(x0, mz - 1, x1, mz + 1)

    def build_construction(self, x0, z0, x1, z1, y, rng):
        M = self.t.mat
        self.t.surf[x0:x1 + 1, z0:z1 + 1] = M("coarse_dirt")
        self.t.surf[x0 + 4:x1 - 3, z0 + 4:z1 - 3] = M("gravel")
        s = Structure("construction site", x0, y, z0, 0, x1 - x0 + 1, z1 - z0 + 1)
        w, d = x1 - x0 + 1, z1 - z0 + 1
        # chain-link fence
        for xx in range(w):
            s.set(xx, 0, 0, "iron_bars")
            s.set(xx, 1, 0, "iron_bars")
            s.set(xx, 0, d - 1, "iron_bars")
            s.set(xx, 1, d - 1, "iron_bars")
        for zz in range(d):
            s.set(0, 0, zz, "iron_bars")
            s.set(0, 1, zz, "iron_bars")
            s.set(w - 1, 0, zz, "iron_bars")
            s.set(w - 1, 1, zz, "iron_bars")
        s.fill(w // 2 - 2, 0, d - 1, w // 2 + 2, 1, d - 1, "air")
        # steel frame, unfinished
        fx0, fz0, fx1, fz1 = 6, 6, 30, 26
        for fl in range(0, 6):
            yy = 4 * fl
            top = 6 - (fl // 2)
            for xx in range(fx0, fx1 + 1, 6):
                for zz in range(fz0, fz1 + 1, 5):
                    s.fill(xx, yy, zz, xx, yy + 3, zz, "iron_block" if fl < 5 or xx < 20 else "air")
            if fl < 4:
                s.fill(fx0, yy + 3, fz0, fx1, yy + 3, fz0, "iron_block")
                s.fill(fx0, yy + 3, fz1, fx1, yy + 3, fz1, "iron_block")
                s.fill(fx0, yy + 3, fz0, fx0, yy + 3, fz1, "iron_block")
                s.fill(fx1, yy + 3, fz0, fx1, yy + 3, fz1, "iron_block")
                if fl < 2:
                    s.fill(fx0 + 1, yy + 3, fz0 + 1, fx1 - 1, yy + 3, fz1 - 1, "smooth_stone_slab[type=top]")
        for yy in range(0, 16):
            s.set(fx0 + 1, yy, fz0 + 1, "scaffolding[distance=0,bottom=false]")
        # tower crane
        cxl, czl = 36, 34
        for yy in range(0, 34):
            s.set(cxl, yy, czl, "yellow_concrete" if yy % 4 else "iron_block")
            s.set(cxl + 1, yy, czl, "iron_bars")
        for xx in range(cxl - 22, cxl + 8):
            s.set(xx, 34, czl, "yellow_concrete")
        s.fill(cxl + 4, 33, czl - 1, cxl + 7, 35, czl + 1, "gray_concrete")      # counterweight
        s.fill(cxl - 1, 35, czl - 1, cxl + 1, 36, czl + 1, "yellow_concrete")
        for yy in range(20, 34):
            s.set(cxl - 16, yy, czl, "chain")
        s.set(cxl - 16, 19, czl, "iron_block")
        # site stuff
        s.fill(30, 0, 4, 37, 2, 7, "white_terracotta")      # site office
        s.fill(31, 0, 5, 36, 1, 6, "air")
        s.set(33, 0, 4, "air")
        s.set(35, 0, 6, P.chest("west", P.LOOT_TOOLS))
        for i in range(6):
            s.set(4 + i, 0, d - 6, rng.choice(["stone_bricks", "bricks", "oak_planks"]))
        s.fill(10, 0, 30, 14, 1, 33, "gravel")
        self.add(s)

    def build_checkpoint(self, rng):
        y = G + 1
        s = Structure("army checkpoint", 0, y, 0)
        # sandbag walls across the road out, with a gap
        for xx in range(526, 556):
            if 539 <= xx <= 543:
                continue
            for zz in (480, 481):
                s.blocks[(xx, y, zz)] = "packed_mud"
                s.blocks[(xx, y + 1, zz)] = "mud_brick_slab"
        for zz in range(472, 500, 3):
            s.blocks[(526, y, zz)] = "packed_mud"
            s.blocks[(555, y, zz)] = "packed_mud"
        # chain-link fence lines and a watch post
        for xx in range(516, 566):
            if 526 <= xx <= 555:
                continue
            for yy in range(3):
                s.blocks[(xx, y + yy, 478)] = "iron_bars"
        for yy in range(5):
            for (px, pz) in ((520, 486), (523, 486), (520, 489), (523, 489)):
                s.blocks[(px, y + yy, pz)] = "spruce_fence"
        for px in range(519, 525):
            for pz in range(485, 491):
                s.blocks[(px, y + 5, pz)] = "spruce_planks"
                if px in (519, 524) or pz in (485, 490):
                    s.blocks[(px, y + 6, pz)] = "spruce_fence"
        for yy in range(1, 6):
            s.blocks[(521, y + yy, 485)] = "ladder[facing=north]"
        self.add(s)
        for i, (x, z) in enumerate([(560, 486), (560, 494), (506, 470)]):
            self.add(P.army_truck("army truck", x, y, z, 1, rng))
        for i, (x, z) in enumerate([(566, 470), (566, 478)]):
            self.add(P.tent("army tent", x, y, z, 0, "green"))
        b = Structure("bodies", 0, y, 0)
        for _ in range(14):
            P.body(b, rng.randint(528, 556), y, rng.randint(482, 498), rng)
        self.add(b, claim=False)

    def build_town(self, rng):
        y = G + 1
        # main street shops, north side faces south, south side faces north
        x = 142
        while x < 286:
            if 200 <= x <= 240:
                x = 242
                continue
            w = rng.choice([10, 11, 12, 13])
            if x + w > 286:
                break
            self.add(P.shop(f"shop {x}", x, y, 579, 2, rng, w=w, d=12))
            x += w + rng.choice([0, 0, 1, 2])
        x = 146
        while x < 262:
            w = rng.choice([10, 11, 12])
            self.add(P.shop(f"shop {x}", x, y, 608, 0, rng, w=w, d=12))
            x += w + rng.choice([0, 1, 2])
        # sheriff's station
        s = Structure("sheriff's station", 204, y, 566, 0, 32, 22)
        s.fill(0, -1, 0, 31, -1, 21, "stone")
        s.fill(0, 0, 0, 31, 0, 21, "polished_andesite")
        s.fill(0, 1, 0, 31, 4, 21, "bricks")
        s.fill(1, 1, 1, 30, 3, 20, "air")
        s.fill(0, 5, 0, 31, 5, 21, "smooth_stone_slab")
        for xx in range(2, 30, 3):
            s.set(xx, 2, 21, P.window(rng))
            s.set(xx, 2, 0, P.window(rng))
        s.fill(14, 1, 21, 17, 3, 21, "glass")
        s.fill(15, 1, 21, 16, 2, 21, "air")
        s.fill(20, 1, 1, 20, 3, 10, "iron_bars")         # cells
        s.fill(21, 1, 5, 30, 3, 5, "iron_bars")
        s.set(25, 1, 2, P.chest("south", P.LOOT_ARMY))   # gun locker
        s.set(26, 1, 2, P.chest("south", P.LOOT_ARMY))
        for xx in range(3, 12, 4):
            s.set(xx, 1, 8, "spruce_planks")
            s.set(xx, 1, 9, "spruce_planks")
            s.set(xx + 1, 1, 8, "spruce_stairs[facing=west]")
        for yy in range(1, 9):
            s.set(10, yy, 24, "iron_bars")                # flagpole out front
        s.fill(11, 7, 24, 13, 8, 24, "blue_wool")
        s.set(10, 9, 24, "iron_block")
        self.add(s)
        for i, xx in enumerate((206, 213, 228)):
            self.place_car("police car", xx, 596 + (i % 2), True, rng, kind="police", wreck=None if i else "rust", check=False)
        # county hospital: three floors, a side wing, bodies under sheets out back
        s, H = P.tower("county hospital", 272, 610, 322, 640, y, 3, rng, wall="quartz_block", glass="light_blue_stained_glass",
                       front="north", collapse=False)
        for yy in range(0, 12):
            s.blocks[(280, y + yy, 641)] = "quartz_block"
        for xx in range(294, 301):
            for zz in range(603, 610):
                if xx in (294, 300):
                    s.blocks[(xx, y, zz)] = "quartz_pillar[axis=y]"
                    s.blocks[(xx, y + 1, zz)] = "quartz_pillar[axis=y]"
                    s.blocks[(xx, y + 2, zz)] = "quartz_pillar[axis=y]"
            s.blocks[(xx, y + 3, 603)] = "smooth_quartz_slab"
        for zz in range(603, 610):
            for xx in range(294, 301):
                s.blocks[(xx, y + 3, zz)] = "smooth_quartz_slab"
        # chained doors: the way in is barred from inside
        s.blocks[(296, y + 1, 610)] = "iron_bars"
        s.blocks[(297, y + 1, 610)] = "iron_bars"
        s.blocks[(296, y + 2, 610)] = "chain[axis=x]"
        s.blocks[(297, y + 2, 610)] = "chain[axis=x]"
        sign = ('oak_wall_sign[facing=north]{front_text:{color:"red",has_glowing_text:0b,'
                'messages:[\'"DON\\\'T"\',\'"OPEN"\',\'"DEAD"\',\'"INSIDE"\']}}')
        s.blocks[(298, y + 2, 609)] = sign
        for (cx_, cz_) in ((276, 640), (300, 618), (316, 620)):
            s.blocks[(cx_, y + 1, cz_)] = P.chest("south", P.LOOT_MED)
        # red cross on the front
        for d_ in (-1, 0, 1):
            s.blocks[(310 + d_, y + 9, 609)] = "red_concrete"
            s.blocks[(310, y + 9 + d_, 609)] = "red_concrete"
        self.add(s)
        b = Structure("sheet bodies", 0, y, 0)
        for i in range(18):
            b.blocks[(276 + (i % 9) * 3, y, 646 + (i // 9) * 3)] = "white_carpet"
            b.blocks[(276 + (i % 9) * 3, y, 647 + (i // 9) * 3)] = "white_carpet"
        self.add(b)
        self.place_car("ambulance", 315, 646, True, rng, kind="ambulance", wreck=None, check=False)
        self.place_car("ambulance", 268, 655, False, rng, kind="ambulance", wreck="rust", check=False)
        # town park behind the south shops
        self.t.zone[166:217, 894:941] = PARK
        self.reserved[166:217, 894:941] = True
        g = Structure("gazebo", 166, y, 640, 0, 9, 9)
        g.fill(0, 0, 0, 8, 0, 8, "spruce_planks")
        for (px, pz) in ((0, 0), (8, 0), (0, 8), (8, 8), (4, 0), (0, 4), (8, 4), (4, 8)):
            g.fill(px, 1, pz, px, 3, pz, "white_concrete" if (px + pz) % 8 == 0 else "birch_fence")
        g.fill(-1, 4, -1, 9, 4, 9, "dark_oak_slab")
        g.fill(1, 5, 1, 7, 5, 7, "dark_oak_slab")
        g.fill(3, 6, 3, 5, 6, 5, "dark_oak_slab")
        self.add(g)
        p = Structure("park bits", 0, y, 0)
        for (bx, bz) in ((152, 630), (152, 650), (190, 630), (190, 660), (175, 668)):
            p.blocks[(bx, y, bz)] = "oak_stairs[facing=east]"
            p.blocks[(bx, y, bz + 1)] = "oak_stairs[facing=east]"
        p.blocks[(158, y, 662)] = "iron_bars"                   # a dropped bike
        p.blocks[(159, y, 662)] = "iron_trapdoor[half=bottom,facing=north]"
        p.blocks[(160, y, 662)] = "iron_bars"
        P.body(p, 160, y, 663, rng)
        self.add(p, claim=False)
        # neighborhoods: houses along the residential streets and the cross streets
        self.place_house("Grimes house", 104, 688, "north", rng, check=False, w=11, d=9, floors=2, wall="white_concrete",
                         roof="dark_oak", burnt=False)
        self.place_house("Jones house", 104, 664, "south", rng, check=False, w=11, d=8, floors=2, wall="bricks",
                         roof="spruce", burnt=False)
        for zc in (530, 680):
            for x in range(62, 318, 15):
                if any(abs(x + 5 - c) < 11 for c in (80, 140, 200, 260)):
                    continue
                self.place_house("house", x + rng.randint(0, 2), zc - 9 - 9 - rng.randint(0, 2), "south", rng)
                self.place_house("house", x + rng.randint(0, 2), zc + 9 + rng.randint(0, 2), "north", rng)
        for xc in (80, 140, 200, 260):
            for z in range(485, 728, 14):
                if any(abs(z + 4 - c) < 12 for c in (530, 600, 680)):
                    continue
                self.place_house("house", xc - 9 - 9 - rng.randint(0, 2), z, "east", rng)
                self.place_house("house", xc + 9 + rng.randint(0, 2), z, "west", rng)

    def build_gas_station(self, rng):
        y = G + 1
        # the lone gas station off I-85, nothing else around it
        s = Structure("gas station", 410, y, 850, 0, 36, 27)
        s.fill(0, 0, 0, 35, 0, 26, "smooth_stone")
        s.fill(2, 1, 2, 13, 4, 11, "white_terracotta")      # store
        s.fill(3, 1, 3, 12, 3, 10, "air")
        s.fill(4, 1, 11, 11, 3, 11, "glass")
        s.fill(7, 1, 11, 8, 2, 11, "air")
        s.fill(1, 5, 1, 14, 5, 12, "red_concrete")
        for xx in range(4, 12, 2):
            s.set(xx, 1, 5, "oak_planks")
            s.set(xx, 2, 5, P.chest("south", P.LOOT_HOUSE) if xx == 6 else "barrel[facing=up]")
        for (px, pz) in ((18, 8), (32, 8), (18, 20), (32, 20)):
            s.fill(px, 1, pz, px, 5, pz, "white_concrete")
        s.fill(16, 6, 6, 34, 6, 22, "white_concrete")
        s.fill(16, 6, 6, 34, 6, 6, "red_concrete")
        for (px, pz) in ((22, 12), (28, 12), (22, 16), (28, 16)):
            s.fill(px, 1, pz, px, 2, pz, "iron_block")
            s.set(px, 3, pz, "red_concrete")
        for yy in range(1, 12):
            s.set(34, yy, 25, "iron_bars")
        s.fill(32, 12, 25, 35, 14, 25, "red_concrete")
        self.add(s)
        self.reserved[380:480, 835:910] = True
        self.place_car("gas car", 435, 864, True, rng, check=False, wreck="rust")
        self.place_car("gas car", 429, 870, False, rng, check=False, wreck="rust")

    def build_farm(self, rng):
        M = self.t.mat
        fields = [(560, 800, 620, 835), (626, 800, 680, 835), (560, 842, 680, 872)]
        self.fields = fields
        for (a, b, c, d) in fields:
            self.t.surf[a:c + 1, b:d + 1] = M("farmland[moisture=7]")
            for zz in range(b + 4, d, 9):
                self.t.surf[a:c + 1, zz] = M("water")
                self.t.water[a:c + 1, zz] = 0
            self.claim(a, b, c, d)
            self.t.zone[a:c + 1, b:d + 1] = FARM
        y = G + 1
        # pasture fence
        f = Structure("pasture fence", 0, y, 0)
        for xx in range(575, 651):
            f.blocks[(xx, y, 730)] = "oak_fence"
            f.blocks[(xx, y, 790)] = "oak_fence"
        for zz in range(730, 791):
            f.blocks[(575, y, zz)] = "oak_fence"
            f.blocks[(650, y, zz)] = "oak_fence"
        del f.blocks[(575, y, 760)]
        self.add(f, claim=False)
        self.place_house("farmhouse", 555, 745, "north", rng, check=False, w=13, d=9, floors=2, wall="white_terracotta",
                         roof="dark_oak", burnt=False)
        # barn
        s = Structure("barn", 530, y, 770, 0, 18, 26)
        s.fill(0, 0, 0, 17, 0, 25, "coarse_dirt")
        s.fill(0, 1, 0, 17, 6, 25, "red_terracotta")
        s.fill(1, 1, 1, 16, 6, 24, "air")
        s.fill(7, 1, 0, 10, 4, 0, "air")
        s.fill(7, 1, 25, 10, 4, 25, "air")
        for i in range(10):
            s.fill(-1 + i, 7 + i // 2 + (i > 4) * (i - 4), -1, -1 + i, 7 + i // 2 + (i > 4) * (i - 4), 26, "dark_oak_planks")
            s.fill(18 - i, 7 + i // 2 + (i > 4) * (i - 4), -1, 18 - i, 7 + i // 2 + (i > 4) * (i - 4), 26, "dark_oak_planks")
        s.fill(1, 4, 1, 16, 4, 8, "spruce_slab[type=top]")
        for _ in range(16):
            s.set(rng.randint(1, 16), 1, rng.randint(10, 24), "hay_block")
        s.set(2, 1, 22, P.chest("east", P.LOOT_TOOLS))
        self.add(s)
        s = Structure("silo", 550, y, 778, 0, 7, 7)
        for yy in range(0, 16):
            for xx in range(7):
                for zz in range(7):
                    if 2.4 <= math.hypot(xx - 3, zz - 3) <= 3.4:
                        s.set(xx, yy, zz, "iron_block" if yy % 5 else "smooth_stone")
        for xx in range(7):
            for zz in range(7):
                r_ = math.hypot(xx - 3, zz - 3)
                if r_ <= 3.4:
                    s.set(xx, 16 + (r_ < 2) + (r_ < 1), zz, "iron_block")
        self.add(s)
        self.place_car("tractor", 562, 795, True, rng, kind="pickup", color="green", check=False)

    def build_nursing(self, rng):
        y = G + 1
        x0, z0, x1, z1 = NURSING_OLD
        s = Structure("nursing home", x0, y, z0, 0)
        def wing(a, b, c, d):
            for xx in range(a, c + 1):
                for zz in range(b, d + 1):
                    s.blocks[(xx, y - 1, zz)] = "stone"
                    s.blocks[(xx, y, zz)] = "polished_andesite"
                    edge = xx in (a, c) or zz in (b, d)
                    for yy in (1, 2, 3):
                        if edge:
                            s.blocks[(xx, y + yy, zz)] = "white_terracotta"
                    s.blocks[(xx, y + 4, zz)] = "smooth_stone_slab"
            for xx in range(a + 2, c - 1, 4):
                for zz in (b, d):
                    s.blocks[(xx, y + 2, zz)] = rng.choice(["oak_planks", "spruce_planks", "glass"])
            for zz in range(b + 2, d - 1, 4):
                for xx in (a, c):
                    s.blocks[(xx, y + 2, zz)] = rng.choice(["oak_planks", "spruce_planks", "glass"])
        wing(x0, z0, x1, z0 + 15)
        wing(x0, z0 + 15, x0 + 15, z1)
        for zz in range(z0 + 1, z0 + 15):
            if zz % 4 == 0:
                for xx in range(x0 + 1, x1):
                    s.blocks[(xx, y + 1, zz)] = "white_terracotta"
                    s.blocks[(xx, y + 2, zz)] = "white_terracotta"
                    s.blocks[(xx, y + 3, zz)] = "white_terracotta"
        for zz in range(z0 + 1, z0 + 15):
            for yy in (1, 2, 3):
                s.blocks[(x0 + 22, y + yy, zz)] = "air"
        s.blocks[(x1, y + 1, z0 + 7)] = "air"
        s.blocks[(x1, y + 2, z0 + 7)] = "air"
        for i in range(6):
            s.blocks[(x0 + 3 + i * 6, y + 1, z0 + 2)] = "white_bed[facing=south,part=head]"
            s.blocks[(x0 + 3 + i * 6, y + 1, z0 + 3)] = "white_bed[facing=south,part=foot]"
        for (cx_, cz_) in ((x0 + 5, z0 + 10), (x0 + 30, z0 + 10), (x0 + 6, z0 + 28)):
            s.blocks[(cx_, y + 1, cz_)] = P.chest("south", rng.choice([P.LOOT_MED, P.LOOT_ARMY]))
        # chain-link fence around it, a gate on the drive, barricade of cars
        for xx in range(x0 - 4, x1 + 6):
            for zz in (z0 - 4, z1 + 4):
                s.blocks[(xx, y, zz)] = "iron_bars"
                s.blocks[(xx, y + 1, zz)] = "iron_bars"
        for zz in range(z0 - 4, z1 + 5):
            for xx in (x0 - 4, x1 + 5):
                if xx == x1 + 5 and abs(zz - 270) <= 2:
                    continue
                s.blocks[(xx, y, zz)] = "iron_bars"
                s.blocks[(xx, y + 1, zz)] = "iron_bars"
        for yy in range(0, 4):
            s.blocks[(x1 + 3, y + yy, z1 + 2)] = "scaffolding[distance=0,bottom=false]"
        s.blocks[(x1 + 3, y + 4, z1 + 2)] = "spruce_slab"
        self.add(s)
        self.place_car("barricade car", 738, 266, True, rng, check=False, wreck="rust")
        self.place_car("barricade car", 738, 276, True, rng, check=False, wreck="rust")

    def build_camp(self, rng):
        x0, z0, x1, z1 = CAMP_AREA
        def gy(x, z):
            return G + int(self.t.h[x + CAMP_OFF[0], z + CAMP_OFF[1]]) + 1
        self.add(P.rv("rv", 786, gy(790, 330), 326, 0, rng))
        colors = ["green", "blue", "orange", "brown", "gray", "red", "cyan", "lime"]
        spots = [(770, 340), (775, 352), (790, 356), (803, 356), (816, 352), (822, 340), (812, 322), (770, 322)]
        for i, (tx, tz) in enumerate(spots):
            self.add(P.tent("tent", tx, gy(tx, tz), tz, rng.choice([0, 1]), colors[i % len(colors)]))
        s = Structure("camp", 0, 0, 0)
        cy = gy(797, 342)
        s.blocks[(797, cy, 342)] = "campfire[lit=false]"
        for (lx, lz, ax) in ((794, 342, "z"), (800, 342, "z"), (797, 339, "x"), (797, 345, "x")):
            s.blocks[(lx, gy(lx, lz), lz)] = f"stripped_oak_log[axis={ax}]"
        # laundry line between two posts
        for yy in range(0, 3):
            s.blocks[(805, gy(805, 333) + yy, 333)] = "oak_fence"
            s.blocks[(813, gy(813, 333) + yy, 333)] = "oak_fence"
        for xx in range(806, 813):
            s.blocks[(xx, gy(805, 333) + 2, 333)] = "oak_fence"
            if xx % 2:
                s.blocks[(xx, gy(805, 333) + 1, 333)] = rng.choice(["white_carpet", "blue_wool", "light_gray_wool"])
        # table and water barrels
        s.blocks[(808, gy(808, 344), 344)] = "spruce_planks"
        s.blocks[(809, gy(809, 344), 344)] = "spruce_planks"
        s.blocks[(808, gy(808, 345), 345)] = "spruce_stairs[facing=north]"
        for (bx, bz) in ((784, 336), (784, 337)):
            s.blocks[(bx, gy(bx, bz), bz)] = "cauldron"
        s.blocks[(783, gy(783, 335), 335)] = P.chest("east", P.LOOT_HOUSE)
        s.blocks[(819, gy(819, 330), 330)] = "oak_log[axis=y]"
        # lookout at the edge facing the city
        for yy in range(0, 5):
            for (px, pz) in ((766, 330), (768, 330), (766, 332), (768, 332)):
                s.blocks[(px, gy(px, pz) + yy, pz)] = "spruce_fence"
        top = gy(767, 331) + 5
        for px in range(765, 770):
            for pz in range(329, 334):
                s.blocks[(px, top, pz)] = "spruce_planks"
        for yy in range(1, 6):
            s.blocks[(769, top - 6 + yy, 331)] = "ladder[facing=east]"
        self.add(s)
        for (cx_, cz_, ax, kind) in ((780, 360, True, "van"), (812, 362, True, "pickup"), (826, 330, False, "sedan"),
                                     (775, 316, True, "sedan")):
            self.place_car("camp car", cx_, cz_, ax, rng, kind=kind, wreck=None, check=False)
        # an old quarry conveyor and shed on the rim
        cx, cz, rx, rz = QUARRY_C
        sh = Structure("quarry shed", 0, 0, 0)
        sx, sz = 805, 395
        yb = gy(sx, sz)
        for xx in range(sx, sx + 8):
            for zz in range(sz, sz + 6):
                sh.blocks[(xx, yb - 1, zz)] = "stone"
                for yy in range(0, 4):
                    if xx in (sx, sx + 7) or zz in (sz, sz + 5):
                        sh.blocks[(xx, yb + yy, zz)] = "iron_block" if yy < 3 else "iron_block"
                sh.blocks[(xx, yb + 4, zz)] = "iron_block"
        sh.blocks[(sx + 3, yb, sz + 5)] = "air"
        sh.blocks[(sx + 3, yb + 1, sz + 5)] = "air"
        sh.blocks[(sx + 2, yb, sz + 2)] = P.chest("south", P.LOOT_TOOLS)
        for i in range(18):
            xx, zz = sx + 2, sz + 6 + i
            yy = yb + 3 - i // 2
            sh.blocks[(xx, yy, zz)] = "iron_trapdoor[half=top,facing=north]"
            if i % 4 == 0:
                for k in range(yy - 1, yy - 12, -1):
                    sh.blocks[(xx, k, zz)] = "iron_bars"
        self.add(sh)

    def build_cdc(self, rng):
        y = G + 1
        s, H = P.tower("disease control center", 745, 50, 825, 92, y, 6, rng, wall="light_gray_concrete",
                       glass="black_stained_glass", front="south", collapse=False)
        # front lobby: two storeys of glass and a canopy
        for xx in range(770, 801):
            for yy in range(1, 8):
                s.blocks[(xx, y + yy, 92)] = "black_stained_glass" if xx % 5 else "gray_concrete"
            for zz in range(93, 99):
                s.blocks[(xx, y + 8, zz)] = "smooth_stone_slab"
        for xx in (770, 800):
            for yy in range(1, 8):
                s.blocks[(xx, y + yy, 98)] = "gray_concrete"
        for xx in range(783, 788):
            for yy in (1, 2):
                s.blocks[(xx, y + yy, 92)] = "iron_block"       # sealed blast doors
        # loading dock with a rolling shutter on the side
        for zz in range(60, 68):
            for yy in range(1, 5):
                s.blocks[(825, y + yy, zz)] = "iron_trapdoor[half=bottom,facing=east,open=true]" if yy < 4 else "gray_concrete"
        # air vents on the roof
        for xx in range(755, 820, 12):
            for zz in (60, 80):
                for yy in (1, 2, 3):
                    s.blocks[(xx, y + H + yy, zz)] = "iron_block"
        self.add(s)
        # fence with a gate on the drive
        x0, z0, x1, z1 = (720, 30, 862, 138)   # written at the old spot, moved by CDC_OFF
        f = Structure("cdc fence", 0, y, 0)
        for xx in range(x0, x1 + 1):
            for zz in (z0, z1):
                if zz == z1 and 775 <= xx <= 785:
                    continue
                for yy in range(3):
                    f.blocks[(xx, y + yy, zz)] = "iron_bars"
        for zz in range(z0, z1 + 1):
            for xx in (x0, x1):
                for yy in range(3):
                    f.blocks[(xx, y + yy, zz)] = "iron_bars"
        for (px, pz) in ((774, z1), (786, z1)):
            for yy in range(4):
                f.blocks[(px, y + yy, pz)] = "gray_concrete"
        # sandbag nests and barriers at the gate and the entrance
        for xx in list(range(764, 774)) + list(range(788, 798)):
            f.blocks[(xx, y, 132)] = "packed_mud"
            f.blocks[(xx, y + 1, 132)] = "mud_brick_slab"
        for xx in range(774, 798):
            if 782 <= xx <= 788:
                continue
            f.blocks[(xx, y, 102)] = "packed_mud"
        self.add(f, claim=False)
        for i, (tx, tz) in enumerate([(730, 116), (739, 116), (748, 116)]):
            self.add(P.army_truck("army truck", tx, y, tz, 3, rng))
        for xx in range(758, 852, 4):
            for zz in (110, 126):
                if rng.random() < 0.55:
                    self.place_car("staff car", xx + 1, zz, False, rng)
        b = Structure("bodies", 0, y, 0)
        for _ in range(26):
            P.body(b, rng.randint(764, 806), y, rng.randint(99, 134), rng)
        for i in range(10):     # body bags along the plaza
            b.blocks[(750 + i * 2, y, 99)] = "black_carpet"
            b.blocks[(750 + i * 2, y, 100)] = "black_carpet"
        self.add(b, claim=False)

    def build_graves(self, rng):
        """Jim's graves on the hillside above the camp: mounds with wooden markers."""
        s = Structure("graves", 0, 0, 0)
        for i in range(12):
            x, z = 390 + (i % 6) * 4, 168 + (i // 6) * 5
            gy = G + int(self.t.h[x, z]) + 1
            s.blocks[(x, gy - 1, z)] = "coarse_dirt"
            s.blocks[(x, gy - 1, z + 1)] = "coarse_dirt"
            if i < 9:
                s.blocks[(x, gy, z)] = "spruce_fence"
                s.blocks[(x, gy + 1, z)] = "spruce_fence"
        gy = G + int(self.t.h[414, 174]) + 1
        s.blocks[(414, gy, 174)] = "spruce_trapdoor[half=bottom,facing=north]"
        self.add(s)

    def build_skyline_props(self, rng):
        y = G + 1
        # Merle's spot on the department store roof: a pipe, the chain and the blood
        s = Structure("rooftop", 0, 0, 0)
        roof = y + 4 * 5 + 1
        for yy in range(0, 3):
            s.blocks[(590, roof + yy, 530)] = "iron_bars"
        s.blocks[(590, roof + 3, 530)] = "iron_bars"
        s.blocks[(591, roof, 530)] = "chain[axis=x]"
        s.blocks[(592, roof, 530)] = "red_carpet"
        s.blocks[(592, roof, 531)] = "red_carpet"
        self.add(s, claim=False)
        # the box truck at the construction site and the red sports car with its alarm
        self.place_car("box truck", 690, 438, True, rng, kind="van", color="white", wreck=None, check=False)
        self.place_car("red sports car", 712, 455, True, rng, kind="sedan", color="red", wreck=None, check=False)

    def build_bridge(self, rng):
        t = self.t
        kind, pts, dist, side, along, sdir = [f for f in self.road_fields if f[0] == HIGHWAY_K][0]
        rdist, rwidth = self.river
        span = (dist <= 9.5) & (rdist < rwidth + 4)
        xs, zs = np.nonzero(span)
        s = Structure("highway bridge", 0, G, 0)
        for x, z in zip(xs, zs):
            a = abs(side[x, z])
            s.blocks[(int(x), G, int(z))] = "polished_andesite" if a < 1.5 else ("gravel" if a > 8.5 else "black_concrete")
            if a > 8.6:
                s.blocks[(int(x), G + 1, int(z))] = "stone_brick_wall"
            if a < 0.5:
                s.blocks[(int(x), G + 1, int(z))] = "andesite_wall"
            if int(along[x, z]) % 12 == 0 and (a < 1.5 or 7 < a < 9):
                for k in range(int(t.h[x, z]), 0):
                    s.blocks[(int(x), G + k, int(z))] = "stone_bricks"
        self.add(s, claim=False)

    def build_road_details(self, rng):
        t = self.t
        xs, zs = np.nonzero(self.median & (t.h == 0))
        meds = {}
        for x, z in zip(xs, zs):
            meds.setdefault((x // TILE, z // TILE), Structure("highway median", 0, G, 0)).blocks[(int(x), G + 1, int(z))] = "andesite_wall"
        for med in meds.values():
            self.add(med, claim=False)
        # main street lamps in town
        for xx in range(64, 350, 20):
            for zz in (864, 876):
                P.street_lamp(self.extra_s(), xx, G + 1, zz, rng)
        # rubble and junk on city streets
        xs, zs = np.nonzero((t.road == STREET_K) & (t.zone == CITY))
        for i in rng.sample(range(len(xs)), len(xs) // 120):
            x, z = int(xs[i]), int(zs[i])
            self.extra[(x, G + 1, z)] = rng.choice(["cobblestone_slab", "gravel", "barrel[facing=up]", "cobweb", "stone_button[face=floor]",
                                                    "white_carpet", "gray_carpet", "brown_carpet"])

    def build_cars(self, rng):
        t = self.t
        # jammed highway: the lanes out of the city are packed, the lanes in are mostly empty
        L = polyline_length(HIGHWAY)
        for lane, dense in ((3.3, 0.85), (6.7, 0.8), (-3.3, 0.12), (-6.7, 0.1)):
            tt = 6.0
            while tt < L - 4:
                x, z, ux, uz = point_along(HIGHWAY, tt)
                px, pz = x - uz * lane, z + ux * lane    # left-hand normal
                if rng.random() < dense:
                    kind = rng.choices(["sedan", "van", "pickup", "taxi", "ambulance", "police"], [12, 4, 5, 1, 0.3, 0.4])[0]
                    self.place_car("jam car", int(round(px)), int(round(pz)), abs(ux) >= abs(uz), rng, kind=kind)
                tt += rng.uniform(6.2, 9) if dense > 0.5 else rng.uniform(10, 30)
        # luggage, bags and bodies between the jammed cars
        for _ in range(60):
            tt = rng.uniform(10, L - 10)
            x, z, ux, uz = point_along(HIGHWAY, tt)
            off = rng.uniform(1.8, 8.4)
            px, pz = int(round(x - uz * off)), int(round(z + ux * off))
            if not t.occ_car[px, pz] and t.h[px, pz] == 0:
                self.extra[(px, G + 1, pz)] = rng.choice(["barrel[facing=up]", "brown_carpet", "bone_block[axis=x]", "chest[facing=north]{LootTable:\"minecraft:chests/village/village_plains_house\"}",
                                                          "white_carpet", "black_carpet"])
        # city streets: cars along the curbs, a few wrecks in the middle
        for xx in CITY_XS:
            for zz in range(380, 662, 9):
                if any(abs(zz - c) < 10 for c in CITY_ZS):
                    continue
                if rng.random() < 0.4:
                    self.place_car("street car", xx + rng.choice([-3, 3]), zz, False, rng)
        for zz in CITY_ZS:
            for xx in range(482, 742, 9):
                if any(abs(xx - c) < 10 for c in CITY_XS):
                    continue
                if rng.random() < 0.4:
                    self.place_car("street car", xx, zz + rng.choice([-3, 3]), True, rng)
        for _ in range(6):    # burnt pile-up around the tank
            self.place_car("burnt car", 610 + rng.randint(-12, 12), 510 + rng.randint(-12, 12), rng.random() < 0.5, rng, wreck="burnt")
        # town streets and rural roads
        for kind, pts, dist, side, along, sdir in self.road_fields:
            if kind != ROAD_K:
                continue
            L = polyline_length(pts)
            tt = rng.uniform(5, 30)
            while tt < L - 5:
                x, z, ux, uz = point_along(pts, tt)
                lane = rng.choice([-2, 2])
                px, pz = x - uz * lane, z + ux * lane
                self.place_car("road car", int(round(px)), int(round(pz)), abs(ux) >= abs(uz), rng)
                tt += rng.uniform(25, 70)

    def build_rural_houses(self, rng):
        # farmhouses and trailers dotted along the country roads
        spots = [(360, 760, "south"), (300, 700, "south"), (700, 880, "north"), (760, 840, "west"), (820, 600, "north"),
                 (900, 560, "north"), (60, 1000, "north"), (640, 300, "south"), (700, 260, "south")]
        for (x, z, f) in spots:
            self.place_house("country house", x, z, f, rng)

    # ---------- foliage ----------
    def plan_foliage(self):
        t, rng = self.t, np.random.default_rng(SEED + 7)
        M = t.mat
        dens = np.zeros((W, D))
        dens[t.zone == RURAL] = 0.004
        dens[t.zone == WOODS] = 0.04
        dens[t.zone == TOWN] = 0.006
        dens[t.zone == PARK] = 0.012
        dens[t.zone == SHORE] = 0.004
        dens[t.zone == CDC] = 0.0015
        dens[t.zone == FARM] = 0.001
        dens[t.zone == QUARRY] = 0.01
        dens[t.zone == CAMP] = 0.003
        n = value_noise(W, D, 30, rng)
        dens *= 0.4 + 1.2 * n
        grassy = (t.surf == 0) | (t.surf == M("podzol")) | (t.surf == M("coarse_dirt"))
        ok = grassy & ~t.occ & (t.water == -99) & (t.h >= 0)
        # keep trees back from roads and buildings
        near = np.zeros((W, D), bool)
        oc = t.occ
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                near |= np.roll(np.roll(oc, dx, 0), dz, 1)
        cand = ok & ~near & (rng.random((W, D)) < dens)
        cand[t.surf == M("coarse_dirt")] &= rng.random(int((t.surf == M("coarse_dirt")).sum())) < 0.4
        xs, zs = np.nonzero(cand)
        trees = []
        taken = set()
        for x, z in zip(xs, zs):
            key = (x // 4, z // 4)
            if key in taken:
                continue
            taken.add(key)
            zone = t.zone[x, z]
            if zone == WOODS:
                kind = rng.choice(["pine", "oak", "birch", "fancy_oak", "spruce", "oak", "pine"])
            elif zone == SHORE:
                kind = rng.choice(["swamp_oak", "birch", "oak"])
            elif zone in (TOWN, PARK):
                kind = rng.choice(["oak", "fancy_oak", "birch"])
            else:
                kind = rng.choice(["oak", "pine", "fancy_oak", "birch", "oak"])
            trees.append((int(x), int(z), kind))
        self.trees = trees
        # ground plants
        r = rng.random((W, D))
        plants = {}
        ground = (t.surf == 0) & ~t.occ & (t.water == -99)
        tree_set = {(x, z) for x, z, _ in trees}
        for x, z in zip(*np.nonzero(ground & (r < np.where(t.zone == WOODS, 0.32, np.where(t.zone == CITY, 0.12, 0.2))))):
            if (x, z) in tree_set:
                continue
            q = r[x, z]
            zone = t.zone[x, z]
            if zone == WOODS:
                p = "fern" if q < 0.08 else ("tall" if q < 0.12 else ("sweet_berry_bush[age=3]" if q < 0.125 else "grass"))
            else:
                p = "tall" if q < 0.02 else ("dandelion" if q < 0.024 else ("poppy" if q < 0.027 else "grass"))
            plants[(int(x), int(z))] = p
        cd = (t.surf == M("coarse_dirt")) & ~t.occ & (r < 0.04)
        for x, z in zip(*np.nonzero(cd)):
            plants[(int(x), int(z))] = "dead_bush"
        for x, z in zip(*np.nonzero((t.surf == M("podzol")) & ~t.occ & (r < 0.1))):
            plants[(int(x), int(z))] = rng.choice(["fern", "brown_mushroom", "large_fern"])
        # dry wheat on the fields
        for (a, b, c, d) in self.fields:
            for x in range(a, c + 1):
                for z in range(b, d + 1):
                    if t.water[x, z] == -99:
                        plants[(x, z)] = "wheat[age=7]" if r[x, z] < 0.75 else ("wheat[age=4]" if r[x, z] < 0.9 else "air")
        self.plants = plants

    # ---------- steps ----------
    def steps(self):
        t = self.t
        out = []
        tx_n, tz_n = (W + TILE - 1) // TILE, (D + TILE - 1) // TILE
        for tz in range(tz_n):
            for tx in range(tx_n):
                x0, z0 = tx * TILE, tz * TILE
                out.append(Step(f"terrain {tx},{tz}", t.tile_commands(tx, tz), (x0, z0, x0 + TILE - 1, z0 + TILE - 1)))
        # structures, grouped by tile so each step only loads a small area
        groups = {}
        for s in self.structures:
            x0, z0, x1, z1 = s.bbox()
            key = (((x0 + x1) // 2) // TILE, ((z0 + z1) // 2) // TILE)
            groups.setdefault(key, []).append(s)
        for key in sorted(groups, key=lambda k: (k[1], k[0])):
            cur, bb = [], None
            for s in groups[key]:
                cmds = s.commands()
                b = s.bbox()
                nb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
                if cur and (len(cur) + len(cmds) > 6000 or (nb[2] - nb[0]) > 200 or (nb[3] - nb[1]) > 200):
                    out.append(Step(f"buildings {key}", cur, bb))
                    cur, nb = [], b
                cur += cmds
                bb = nb
            if cur:
                out.append(Step(f"buildings {key}", cur, bb))
        # loose details and foliage per tile
        for tz in range(tz_n):
            for tx in range(tx_n):
                x0, z0 = tx * TILE, tz * TILE
                cmds = []
                for (x, y, z), b in self.extra.items():
                    if x0 <= x < x0 + TILE and z0 <= z < z0 + TILE:
                        cmds.append(f"setblock {x} {y} {z} {b}")
                for (x, z), p in self.plants.items():
                    if x0 <= x < x0 + TILE and z0 <= z < z0 + TILE:
                        y = G + int(t.h[x, z]) + 1
                        if p in ("tall", "large_fern"):
                            nm = "tall_grass" if p == "tall" else "large_fern"
                            cmds.append(f"setblock {x} {y} {z} {nm}[half=lower]")
                            cmds.append(f"setblock {x} {y + 1} {z} {nm}[half=upper]")
                        elif p != "air":
                            cmds.append(f"setblock {x} {y} {z} {p}")
                for (x, z, kind) in self.trees:
                    if x0 <= x < x0 + TILE and z0 <= z < z0 + TILE:
                        cmds.append(f"place feature minecraft:{kind} {x} {G + int(t.h[x, z]) + 1} {z}")
                if cmds:
                    out.append(Step(f"details {tx},{tz}", cmds, (x0 - 8, z0 - 8, x0 + TILE + 7, z0 + TILE + 7)))
        return out

    def plan(self):
        self.plan_terrain()
        self.paint_surface()
        self.build_structures()
        self.plan_foliage()
        return self
