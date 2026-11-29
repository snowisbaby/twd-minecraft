"""Third batch of block textures: the hospital and cell blocks, houses, swamps, winter, farm and caves.
Called from tools/textures.py. Uses its helpers."""
import math
from textures import (hexc, shade, mix, jitter, desat, ramp, fbm, clamp, t_planks, t_log_side, t_dirt,
                      t_stone, t_concrete)
from blocks2 import metal, clear, t_log_top_generic, t_leaves_sparse, RUST


def t_tile(px, rng, n, base="#c8c6bc", grout="#8a877e", size=8, dirty=0.12):
    b, g = hexc(base), hexc(grout)
    for y in range(n):
        for x in range(n):
            if x % size == size - 1 or y % size == size - 1:
                c = g
            else:
                c = shade(b, 0.95 + rng.uniform(-0.03, 0.03))
            if rng.random() < dirty * (y / n + 0.3):
                c = mix(c, hexc("#6a604c"), 0.35)
            px[x, y] = c + (255,)
    if rng.random() < 0.8:  # one dried stain
        cx, cy = rng.randrange(n), rng.randrange(n)
        for _ in range(5):
            x, y = (cx + rng.randint(-1, 1)) % n, (cy + rng.randint(-1, 1)) % n
            px[x, y] = mix(px[x, y][:3], hexc("#5a2a20"), 0.55) + (255,)


def t_polished_floor(px, rng, n):
    t_tile(px, rng, n, "#8a8a84", "#5a5a54", 16, 0.08)
    for y in range(n):
        for x in range(n):
            if x + y in (5, 6):  # old polish shine
                px[x, y] = shade(px[x, y][:3], 1.08) + (255,)


def t_stucco(px, rng, n):
    nz = fbm(n, n, rng, (4, 2), (0.5, 0.5))
    for y in range(n):
        for x in range(n):
            c = shade(hexc("#b8b0a0"), 0.9 + 0.12 * nz[y][x] + rng.uniform(-0.04, 0.04))
            if y > n * 0.7 and rng.random() < 0.3:
                c = mix(c, hexc("#6a6448"), 0.3)  # rising damp
            px[x, y] = c + (255,)
    x = rng.randrange(n)
    for y in range(rng.randrange(n // 2), n):
        px[x, y] = shade(px[x, y][:3], 0.8) + (255,)


def t_sheet_metal(px, rng, n):
    for y in range(n):
        for x in range(n):
            c = ramp([hexc("#5a5e60"), hexc("#6e7274"), hexc("#7e8284")], 0.5 + 0.3 * math.sin(x * 0.8) + rng.uniform(-0.1, 0.1))
            if x % 4 == 0:
                c = shade(c, 0.8)  # corrugation
            if rng.random() < 0.08 + 0.2 * (y / n):
                c = ramp(RUST, rng.random())
            px[x, y] = c + (255,)
    for x in (1, 14):
        for y in (1, 14):
            px[x, y] = (40, 40, 40, 255)


def cell_door(px, rng, n, half):
    for y in range(n):
        for x in range(n):
            c = ramp([hexc("#4a4e52"), hexc("#5a5e62"), hexc("#686c70")], rng.random() * 0.5 + 0.25)
            if x in (0, n - 1) or (half == "top" and y == 0) or (half == "bottom" and y == n - 1):
                c = shade(c, 0.7)
            if rng.random() < 0.12:
                c = ramp(RUST, rng.random())
            px[x, y] = c + (255,)
    if half == "top":  # the window slot with bars
        for y in range(4, 11):
            for x in range(4, 12):
                px[x, y] = (0, 0, 0, 0) if x % 3 else metal(rng, 0.5)
        for x in range(3, 13):
            px[x, 3] = px[x, 11] = (40, 42, 44, 255)
    else:  # the food hatch and the lock
        for x in range(4, 12):
            px[x, 6] = px[x, 9] = (40, 42, 44, 255)
        for y in range(6, 10):
            px[4, y] = px[11, y] = (40, 42, 44, 255)
        px[13, 2] = px[13, 3] = (30, 30, 30, 255)
    for y in range(n):  # rivets
        if y % 5 == 2:
            px[1, y] = px[n - 2, y] = (90, 94, 98, 255)


def t_iron_trapdoor(px, rng, n):
    for y in range(n):
        for x in range(n):
            c = ramp([hexc("#4a4e52"), hexc("#5e6266")], rng.random())
            if rng.random() < 0.15:
                c = ramp(RUST, rng.random())
            px[x, y] = c + (255,)
    for k in range(2, 14, 3):  # a grate
        for j in range(2, 14):
            px[k, j] = (0, 0, 0, 0)


def house_door(px, rng, n, half):
    base = hexc("#5a4836")
    for y in range(n):
        for x in range(n):
            c = shade(base, 0.9 + rng.uniform(-0.05, 0.05))
            if x in (0, n - 1, 7, 8):
                c = shade(c, 0.75)
            px[x, y] = desat(c, 0.25) + (255,)
    if half == "top":  # a broken window
        for y in range(2, 9):
            for x in range(2, 14):
                if x in (7, 8):
                    continue
                px[x, y] = (0, 0, 0, 0) if rng.random() < 0.6 else (180, 190, 190, 140)
    else:
        for y in range(2, 13):
            for x in (2, 13):
                px[x, y] = shade(base, 0.7) + (255,)
        px[12, 1] = px[12, 2] = (150, 130, 80, 255)  # brass handle
        for k in range(6):  # a boot print near the bottom
            px[4 + k % 3, 9 + k // 3] = shade(px[4 + k % 3, 9 + k // 3][:3], 0.7) + (255,)


def t_spruce_trapdoor(px, rng, n):
    t_planks(px, rng, n, "#4e3e2e")
    for y in range(n):
        px[0, y] = px[n - 1, y] = (40, 32, 26, 255)
    for x in range(n):
        px[x, 0] = px[x, n - 1] = (40, 32, 26, 255)
    for x, y in ((5, 5), (10, 10), (10, 5)):
        px[x, y] = (0, 0, 0, 0)


def t_wool(px, rng, n, base, stains=0):
    b = hexc(base)
    for y in range(n):
        for x in range(n):
            c = shade(b, 0.92 + 0.06 * ((x + y) % 2) + rng.uniform(-0.04, 0.04))
            px[x, y] = c + (255,)
    for _ in range(stains):
        cx, cy = rng.randrange(n), rng.randrange(n)
        for _ in range(rng.randint(3, 8)):
            x, y = (cx + rng.randint(-1, 1)) % n, (cy + rng.randint(-1, 2)) % n
            px[x, y] = mix(px[x, y][:3], hexc("#6a5a40"), 0.4) + (255,)


def stove(px, rng, n, face, lit=False):
    for y in range(n):
        for x in range(n):
            c = ramp([hexc("#2e2e2e"), hexc("#3e3c3a"), hexc("#4a4744")], rng.random())
            if rng.random() < 0.1:
                c = ramp(RUST, rng.random() * 0.7)
            px[x, y] = c + (255,)
    for x in range(n):
        px[x, 0] = px[x, n - 1] = (26, 26, 26, 255)
    if face == "front":
        for y in range(7, 13):
            for x in range(4, 12):
                if lit:
                    heat = 1 - abs(x - 7.5) / 5
                    px[x, y] = mix(hexc("#6a2a10"), hexc("#e8a040"), max(0, heat) * (y - 6) / 6) + (255,)
                else:
                    px[x, y] = (18, 16, 14, 255)
        for x in range(4, 12):
            px[x, 6] = metal(rng, 0.4)
        for x in (5, 10):
            px[x, 3] = (120, 120, 110, 255)  # dials
    if face == "top":
        for (cx, cy) in ((4.5, 4.5), (11, 11)):
            for y in range(n):
                for x in range(n):
                    if 2 < math.hypot(x - cx, y - cy) < 3.2:
                        px[x, y] = (20, 20, 20, 255)


def t_clay(px, rng, n):
    nz = fbm(n, n, rng, (8, 4), (0.6, 0.4))
    for y in range(n):
        for x in range(n):
            px[x, y] = shade(hexc("#8a8c88"), 0.9 + 0.15 * nz[y][x]) + (255,)


def t_mud(px, rng, n):
    nz = fbm(n, n, rng, (4, 2), (0.5, 0.5))
    for y in range(n):
        for x in range(n):
            c = ramp([hexc("#2e2822"), hexc("#3e352c"), hexc("#4e4236")], nz[y][x])
            if nz[y][x] > 0.68:
                c = shade(c, 1.25)  # wet shine
            px[x, y] = c + (255,)


def t_packed_mud(px, rng, n):
    nz = fbm(n, n, rng, (4, 2), (0.5, 0.5))
    for y in range(n):
        for x in range(n):
            c = ramp([hexc("#6a5844"), hexc("#7a664e"), hexc("#86725a")], nz[y][x])
            if rng.random() < 0.05:
                c = hexc("#a8946a")  # straw
            px[x, y] = c + (255,)


def t_mud_bricks(px, rng, n):
    for y in range(n):
        row = y // 4
        off = 4 if row % 2 else 0
        for x in range(n):
            if y % 4 == 3 or (x + off) % 8 == 7:
                c = hexc("#4e4234")
            else:
                c = shade(hexc("#86725a"), 0.9 + rng.uniform(-0.06, 0.06))
            px[x, y] = c + (255,)


def t_moss(px, rng, n):
    nz = fbm(n, n, rng, (4, 2, 1), (0.4, 0.35, 0.25))
    for y in range(n):
        for x in range(n):
            px[x, y] = ramp([hexc("#3e4a2a"), hexc("#4e5c32"), hexc("#5e6c3a"), hexc("#707a46")], nz[y][x]) + (255,)


def t_torch(px, rng, n):
    clear(px, n)
    for y in range(8, 16):  # stick at columns 7-8, rows 6-15 (the torch model's UV)
        for x in (7, 8):
            px[x, y] = jitter(rng, hexc("#5a4632"), 0.1) + (255,)
    for x in (7, 8):  # cloth rag
        px[x, 7] = hexc("#8a7a5a") + (255,)
        px[x, 6] = hexc("#e8b050") + (255,)
    px[7, 6] = hexc("#f0d070") + (255,)


def t_ore(px, rng, n, fleck, dark):
    t_stone(px, rng, n)
    for _ in range(4):
        cx, cy = rng.randrange(2, n - 2), rng.randrange(2, n - 2)
        for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)):
            if rng.random() < 0.85:
                px[cx + dx, cy + dy] = jitter(rng, hexc(fleck if (dx + dy) % 2 == 0 else dark), 0.1) + (255,)


def t_bone_side(px, rng, n):
    for y in range(n):
        for x in range(n):
            c = shade(hexc("#cfc6aa"), 0.9 + 0.1 * math.sin(y * 0.6) + rng.uniform(-0.04, 0.04))
            if x % 4 == 0:
                c = shade(c, 0.82)
            px[x, y] = c + (255,)


def t_bone_top(px, rng, n):
    for y in range(n):
        for x in range(n):
            r = math.hypot(x - 7.5, y - 7.5)
            c = shade(hexc("#cfc6aa"), 0.92 + rng.uniform(-0.04, 0.04))
            if 2.5 < r < 4 or r > 7:
                c = shade(c, 0.8)
            px[x, y] = c + (255,)


def t_snow(px, rng, n):
    for y in range(n):
        for x in range(n):
            c = shade(hexc("#d8dad6"), 0.94 + rng.uniform(-0.04, 0.04))
            if rng.random() < 0.04:
                c = hexc("#8a8478")  # grit
            px[x, y] = c + (255,)


def t_grass_snow(px, rng, n):
    t_dirt(px, rng, n)
    for x in range(n):
        depth = rng.choice((3, 4, 4, 5, 6))
        for y in range(depth):
            px[x, y] = shade(hexc("#d4d6d2"), 0.93 + rng.uniform(-0.04, 0.04)) + (255,)


def t_pumpkin_side(px, rng, n):
    for y in range(n):
        for x in range(n):
            c = shade(hexc("#a86a2a"), 0.85 + 0.12 * math.sin(x * 0.8) + rng.uniform(-0.04, 0.04))
            if x % 4 == 0:
                c = shade(c, 0.75)
            if rng.random() < 0.06 + 0.12 * (y / n):
                c = mix(c, hexc("#4a4a2a"), 0.6)  # rot
            px[x, y] = desat(c, 0.25) + (255,)


def t_pumpkin_top(px, rng, n):
    for y in range(n):
        for x in range(n):
            c = shade(hexc("#9a6028"), 0.85 + rng.uniform(-0.05, 0.05))
            px[x, y] = desat(c, 0.25) + (255,)
    for (x, y) in ((7, 7), (8, 7), (7, 8), (8, 8)):
        px[x, y] = hexc("#4a4a2a") + (255,)


BATCH = {
    # hospital and cell block
    "quartz_block_side": (t_tile, 201),
    "quartz_block_top": (lambda p, r, n: t_tile(p, r, n, "#cdcbc2", "#908d84", 8, 0.06), 202),
    "quartz_block_bottom": (lambda p, r, n: t_tile(p, r, n, "#c0beb4", "#888579", 8, 0.18), 203),
    "polished_andesite": (t_polished_floor, 204), "white_terracotta": (t_stucco, 205),
    "iron_block": (t_sheet_metal, 206),
    "iron_door_top": (lambda p, r, n: cell_door(p, r, n, "top"), 207),
    "iron_door_bottom": (lambda p, r, n: cell_door(p, r, n, "bottom"), 208),
    "iron_trapdoor": (t_iron_trapdoor, 209),
    # houses
    "spruce_door_top": (lambda p, r, n: house_door(p, r, n, "top"), 210),
    "spruce_door_bottom": (lambda p, r, n: house_door(p, r, n, "bottom"), 211),
    "spruce_trapdoor": (t_spruce_trapdoor, 212),
    "white_wool": (lambda p, r, n: t_wool(p, r, n, "#c4c0b4", 3), 213),
    "gray_wool": (lambda p, r, n: t_wool(p, r, n, "#5e5c58", 1), 214),
    "red_wool": (lambda p, r, n: t_wool(p, r, n, "#7a2e28", 2), 215),
    "furnace_front": (lambda p, r, n: stove(p, r, n, "front"), 216),
    "furnace_front_on": (lambda p, r, n: stove(p, r, n, "front", True), 217),
    "furnace_side": (lambda p, r, n: stove(p, r, n, "side"), 218),
    "furnace_top": (lambda p, r, n: stove(p, r, n, "top"), 219),
    "birch_planks": (lambda p, r, n: t_planks(p, r, n, "#a89a7a"), 220),
    "dark_oak_planks": (lambda p, r, n: t_planks(p, r, n, "#3e3024"), 221),
    "dark_oak_log": (lambda p, r, n: t_log_side(p, r, n, "#2e2620"), 222),
    "dark_oak_log_top": (lambda p, r, n: t_log_top_generic(p, r, n, "#2e2620", "#5a4632"), 223),
    # swamps and woods
    "mud": (t_mud, 224), "packed_mud": (t_packed_mud, 225), "mud_bricks": (t_mud_bricks, 226),
    "clay": (t_clay, 227), "moss_block": (t_moss, 228),
    "dark_oak_leaves": (lambda p, r, n: t_leaves_sparse(p, r, n, 0.15, 60, 160), 229),
    # winter, farm and caves
    "snow": (t_snow, 230), "grass_block_snow": (t_grass_snow, 231),
    "pumpkin_side": (t_pumpkin_side, 232), "pumpkin_top": (t_pumpkin_top, 233),
    "coal_ore": (lambda p, r, n: t_ore(p, r, n, "#262626", "#3a3a3a"), 234),
    "iron_ore": (lambda p, r, n: t_ore(p, r, n, "#b08a6a", "#8a6a50"), 235),
    "bone_block_side": (t_bone_side, 236), "bone_block_top": (t_bone_top, 237),
    "torch": (t_torch, 238),
}
