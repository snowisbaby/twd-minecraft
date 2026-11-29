"""Second batch of block textures: the prison, the farm, the town and the woods.
Called from tools/textures.py. Uses its helpers."""
import math
from textures import hexc, shade, mix, jitter, desat, ramp, fbm, clamp, t_planks, t_bricks, t_dirt, t_log_side, t_concrete

RUST = [hexc(c) for c in ("#3e2a1e", "#5a3a24", "#7a4a2a", "#8f5a34")]
STEEL = [hexc(c) for c in ("#3a3c3e", "#505356", "#676a6c")]


def clear(px, n):
    for y in range(n):
        for x in range(n):
            px[x, y] = (0, 0, 0, 0)


def metal(rng, rusty=0.45):
    c = ramp(STEEL, rng.random())
    if rng.random() < rusty:
        c = ramp(RUST, rng.random())
    return c + (255,)


def t_iron_bars(px, rng, n):
    clear(px, n)
    for x in (0, 1, 7, 8, 14, 15):  # columns 7-8 are the post the pane model uses
        for y in range(n):
            px[x, y] = metal(rng)
    for y in (2, 13):
        for x in range(n):
            px[x, y] = metal(rng, 0.6)
    for _ in range(5):  # rust drips under the cross bars
        x = rng.choice((0, 1, 7, 8, 14, 15))
        y = rng.choice((3, 14))
        px[x, y] = ramp(RUST, 0.8) + (255,)


def t_glass_pane_top(px, rng, n):
    for y in range(n):
        for x in range(n):
            px[x, y] = jitter(rng, hexc("#8a9496"), 0.06) + (255,)


def boarded_door(px, rng, n, half):
    base = hexc("#6a5a44")
    for y in range(n):
        for x in range(n):
            board = x // 4
            c = shade(base, 0.9 + 0.08 * math.sin(y * 0.8 + board * 2) + rng.uniform(-0.05, 0.05) + (board % 2) * 0.04)
            if x % 4 == 3:
                c = shade(c, 0.65)
            px[x, y] = desat(c, 0.3) + (255,)
    # nailed planks across the door
    for k, y0 in enumerate((3, 10) if half == "top" else (5, 12)):
        tilt = 1 if (k + (half == "top")) % 2 else -1
        for x in range(n):
            y = y0 + (tilt * x) // 8
            for dy in (0, 1):
                if 0 <= y + dy < n:
                    px[x, y + dy] = jitter(rng, hexc("#8a7656"), 0.08) + (255,)
        px[1, y0] = (40, 36, 34, 255)
        px[14, min(n - 1, y0 + tilt)] = (40, 36, 34, 255)
    if half == "top":  # a gap at eye level
        for x in range(5, 11):
            px[x, 7] = (30, 26, 22, 255)
    else:
        px[12, 4] = hexc("#7a4a2a") + (255,)  # rusty handle
        px[12, 5] = hexc("#5a3a24") + (255,)


def t_door_top(px, rng, n):
    boarded_door(px, rng, n, "top")


def t_door_bottom(px, rng, n):
    boarded_door(px, rng, n, "bottom")


def t_trapdoor(px, rng, n):
    t_planks(px, rng, n, "#6a5a44")
    for x in range(n):
        px[x, 0] = px[x, n - 1] = (52, 44, 36, 255)
    for y in range(n):
        px[0, y] = px[n - 1, y] = (52, 44, 36, 255)
    for x in range(2, 14):  # an iron strap
        px[x, 7] = metal(rng, 0.7)
    px[3, 3] = px[12, 12] = (0, 0, 0, 0)  # knot holes see through


def t_asphalt(px, rng, n):
    nz = fbm(n, n, rng, (4, 2), (0.5, 0.5))
    for y in range(n):
        for x in range(n):
            v = 0.85 + 0.25 * nz[y][x] + rng.uniform(-0.08, 0.08)
            c = shade(hexc("#3a3a38"), v)
            if rng.random() < 0.06:
                c = hexc("#6a6a64")  # gravel in the tar
            px[x, y] = c + (255,)
    x, y = rng.randrange(n), rng.randrange(n // 2)
    for _ in range(rng.randint(4, 7)):  # a short crack, with grass coming through
        px[x % n, y] = (22, 22, 20, 255)
        if rng.random() < 0.2:
            px[(x + 1) % n, y] = hexc("#5a6a3a") + (255,)
        x += rng.choice((-1, 0, 1)); y = min(n - 1, y + 1)


def t_red_clay(px, rng, n):
    nz = fbm(n, n, rng, (8, 4, 2), (0.4, 0.35, 0.25))
    pal = [hexc(c) for c in ("#7a3e2a", "#8e4a30", "#9a5636", "#a8663e")]
    for y in range(n):
        for x in range(n):
            c = ramp(pal, nz[y][x] + 0.15 * math.sin(y * 0.9))
            px[x, y] = desat(c, 0.15) + (255,)


def t_coarse_dirt(px, rng, n):
    t_dirt(px, rng, n)
    for _ in range(30):
        x, y = rng.randrange(n), rng.randrange(n)
        px[x, y] = jitter(rng, hexc("#7a7466"), 0.1) + (255,)


def t_hay_side(px, rng, n):
    for y in range(n):
        for x in range(n):
            c = shade(hexc("#a8955a"), 0.85 + 0.2 * rng.random())
            if y in (3, 12):
                c = hexc("#5a4a32")  # twine
            px[x, y] = desat(c, 0.25) + (255,)
    for _ in range(10):  # rot and mildew
        x, y = rng.randrange(n), rng.randrange(n)
        px[x, y] = jitter(rng, hexc("#6a6a48"), 0.1) + (255,)


def t_hay_top(px, rng, n):
    for y in range(n):
        for x in range(n):
            d = max(abs(x - 7.5), abs(y - 7.5))
            c = shade(hexc("#9a884e"), 0.8 + 0.25 * rng.random() - 0.02 * d)
            if x in (3, 12) or y in (3, 12):
                c = hexc("#5a4a32")
            px[x, y] = desat(c, 0.25) + (255,)


def t_barrel_side(px, rng, n):
    for y in range(n):
        for x in range(n):
            c = shade(hexc("#6a5038"), 0.85 + 0.12 * math.sin(x * 1.2) + rng.uniform(-0.05, 0.05))
            if x % 4 == 0:
                c = shade(c, 0.7)
            px[x, y] = desat(c, 0.2) + (255,)
    for y in (2, 13):
        for x in range(n):
            px[x, y] = metal(rng, 0.65)


def t_barrel_top(px, rng, n, open_=False):
    for y in range(n):
        for x in range(n):
            r = math.hypot(x - 7.5, y - 7.5)
            if r > 7:
                c = ramp(RUST, rng.random())
            else:
                c = shade(hexc("#7a5e42"), 0.85 + (0.1 if (x // 3) % 2 else 0) + rng.uniform(-0.05, 0.05))
                if open_ and r < 5.5:
                    c = (24, 18, 14)
            px[x, y] = desat(c, 0.2) + (255,)


def t_farmland(px, rng, n, moist=False):
    t_dirt(px, rng, n)
    for y in range(n):
        for x in range(n):
            c = px[x, y][:3]
            if y % 4 in (0, 1):
                c = shade(c, 0.78)
            if moist:
                c = shade(c, 0.7)
            px[x, y] = c + (255,)


def t_path_top(px, rng, n):
    nz = fbm(n, n, rng, (4, 2), (0.6, 0.4))
    for y in range(n):
        for x in range(n):
            c = ramp([hexc("#6a5a42"), hexc("#7e6a4e"), hexc("#8e7a5a")], nz[y][x])
            if rng.random() < 0.04:
                c = hexc("#9a9282")
            px[x, y] = c + (255,)


def t_log_top_generic(px, rng, n, bark, wood):
    bark, wood = hexc(bark), hexc(wood)
    for y in range(n):
        for x in range(n):
            if x in (0, n - 1) or y in (0, n - 1):
                c = shade(bark, 0.9 + rng.uniform(-0.05, 0.05))
            else:
                d = max(abs(x - 7.5), abs(y - 7.5))
                c = shade(wood, 0.92 + 0.08 * math.sin(d * 2.2) + rng.uniform(-0.03, 0.03))
            px[x, y] = desat(c, 0.2) + (255,)


def t_birch_log(px, rng, n):
    for y in range(n):
        for x in range(n):
            c = shade(hexc("#c8c2b2"), 0.92 + rng.uniform(-0.05, 0.05))
            px[x, y] = c + (255,)
    for _ in range(7):  # dark marks
        x, y = rng.randrange(n), rng.randrange(n)
        for k in range(rng.randint(2, 4)):
            px[(x + k) % n, y] = jitter(rng, hexc("#2e2a26"), 0.1) + (255,)
    for _ in range(4):
        x, y = rng.randrange(n), rng.randrange(n)
        px[x, y] = hexc("#5a5a3a") + (255,)  # lichen


def t_leaves_sparse(px, rng, n, hole=0.3, lo=70, hi=180):
    nz = fbm(n, n, rng, (4, 2), (0.6, 0.4))
    for y in range(n):
        for x in range(n):
            if rng.random() < hole:
                px[x, y] = (0, 0, 0, 0)
            else:
                v = clamp(lo + (hi - lo) * nz[y][x] + rng.uniform(-15, 15))
                px[x, y] = (v, v, v, 255)


def t_vine(px, rng, n):
    clear(px, n)
    for _ in range(4):
        x, y = rng.randrange(n), 0
        while y < n:
            v = clamp(120 + rng.uniform(-30, 40))
            px[x % n, y] = (v, v, v, 255)
            if rng.random() < 0.35:
                px[(x + 1) % n, y] = (v - 20, v - 20, v - 20, 255)
            x += rng.choice((-1, 0, 0, 1)); y += 1


def t_dead_bush(px, rng, n):
    clear(px, n)
    def branch(x, y, dx, length):
        for _ in range(length):
            if 0 <= x < n and 0 <= y < n:
                px[int(x), int(y)] = jitter(rng, hexc("#6a5236"), 0.12) + (255,)
            x += dx + rng.uniform(-0.3, 0.3); y -= 1
    for dx in (-0.6, -0.2, 0.25, 0.7):
        branch(7.5, 15, dx, rng.randint(7, 12))


def t_cobweb(px, rng, n):
    clear(px, n)
    c = (220, 220, 214)
    for k in range(n):
        for (x, y) in ((k, k), (n - 1 - k, k), (7, k), (k, 7)):
            if rng.random() < 0.85:
                px[x, y] = c + (rng.randint(150, 230),)
    for r in (3, 6):
        for a in range(0, 360, 15):
            x = int(7.5 + r * math.cos(math.radians(a)))
            y = int(7.5 + r * math.sin(math.radians(a)))
            if 0 <= x < n and 0 <= y < n and rng.random() < 0.8:
                px[x, y] = c + (rng.randint(110, 200),)


def t_ladder(px, rng, n):
    clear(px, n)
    for y in range(n):
        for x in (1, 2, 13, 14):
            px[x, y] = jitter(rng, hexc("#5a4a36"), 0.1) + (255,)
    for y in (1, 5, 9, 13):
        if rng.random() < 0.9:  # one rung is missing
            for x in range(3, 13):
                px[x, y] = jitter(rng, hexc("#6e5a42"), 0.1) + (255,)
                px[x, y + 1] = jitter(rng, hexc("#56463a"), 0.1) + (255,)


def t_crafting_top(px, rng, n):
    t_planks(px, rng, n, "#7a6a52")
    for x in range(n):
        px[x, 0] = px[x, n - 1] = (58, 48, 38, 255)
    for y in range(n):
        px[0, y] = px[n - 1, y] = (58, 48, 38, 255)
    for i in range(4, 12):  # scratched grid and a knife mark
        px[i, 5] = px[i, 10] = shade(px[i, 5][:3], 0.8) + (255,)
        px[5, i] = px[10, i] = shade(px[5, i][:3], 0.8) + (255,)
    for k in range(5):
        px[3 + k, 12 - k] = (60, 56, 52, 255)


def t_crafting_side(px, rng, n, front=False):
    t_planks(px, rng, n, "#6a5a44")
    for x in range(n):
        px[x, 0] = px[x, 1] = (58, 48, 38, 255)
    if front:  # tools hanging on the front: a saw and a hammer
        for x in range(3, 9):
            px[x, 5] = metal(rng, 0.3)
            px[x, 6] = metal(rng, 0.3) if x % 2 else (0, 0, 0, 255)
        px[9, 5] = px[10, 5] = (90, 60, 40, 255)
        for y in range(8, 14):
            px[12, y] = (90, 60, 40, 255)
        px[11, 8] = px[13, 8] = metal(rng, 0.2)


def t_bookshelf(px, rng, n):
    t_planks(px, rng, n, "#6a5a44")
    colors = [hexc(c) for c in ("#5a2e2a", "#2e4a3a", "#3a3e5a", "#6a5a3a", "#4a3a2e", "#7a6a5a")]
    for shelf_y in (1, 9):
        x = 1
        while x < 15:
            if rng.random() < 0.25:  # gaps where books were taken
                x += rng.randint(1, 2)
                continue
            c = desat(rng.choice(colors), 0.3)
            h = rng.randint(4, 6)
            for y in range(shelf_y + 6 - h, shelf_y + 6):
                px[x, y] = jitter(rng, c, 0.08) + (255,)
            x += 1
        for x in range(n):
            px[x, shelf_y + 6] = (58, 48, 38, 255)


def t_smooth_stone(px, rng, n):
    for y in range(n):
        for x in range(n):
            c = shade(hexc("#77766f"), 0.94 + rng.uniform(-0.04, 0.04))
            if x in (0, n - 1) or y in (0, n - 1):
                c = shade(c, 0.85)
            px[x, y] = c + (255,)


def t_andesite(px, rng, n):
    pal = [hexc(c) for c in ("#62625c", "#757470", "#88877f")]
    for y in range(n):
        for x in range(n):
            px[x, y] = ramp(pal, rng.random() * 0.6 + 0.2 * math.sin(x + y)) + (255,)


def t_mossy_bricks(px, rng, n):
    t_bricks(px, rng, n)
    for y in range(n):
        for x in range(n):
            if rng.random() < 0.18 + 0.25 * (y / n):
                px[x, y] = mix(px[x, y][:3], hexc("#55663a"), 0.75) + (255,)


def t_light_concrete(px, rng, n):
    t_concrete(px, rng, n, "#7e7c76")
    for _ in range(6):  # chips in the surface
        x, y = rng.randrange(n), rng.randrange(n)
        px[x, y] = shade(px[x, y][:3], 1.12) + (255,)


BATCH = {
    # prison and town
    "iron_bars": (t_iron_bars, 101), "glass_pane_top": (t_glass_pane_top, 102),
    "oak_door_top": (t_door_top, 103), "oak_door_bottom": (t_door_bottom, 104),
    "oak_trapdoor": (t_trapdoor, 105), "black_concrete": (t_asphalt, 106),
    "light_gray_concrete": (t_light_concrete, 107), "smooth_stone": (t_smooth_stone, 108),
    "andesite": (t_andesite, 109), "mossy_stone_bricks": (t_mossy_bricks, 110), "cobweb": (t_cobweb, 111),
    # farm
    "hay_block_side": (t_hay_side, 112), "hay_block_top": (t_hay_top, 113),
    "barrel_side": (t_barrel_side, 114), "barrel_top": (t_barrel_top, 115),
    "barrel_top_open": (lambda p, r, n: t_barrel_top(p, r, n, True), 116), "barrel_bottom": (t_barrel_top, 117),
    "farmland": (t_farmland, 118), "farmland_moist": (lambda p, r, n: t_farmland(p, r, n, True), 119),
    "dirt_path_top": (t_path_top, 120), "terracotta": (t_red_clay, 121), "coarse_dirt": (t_coarse_dirt, 122),
    # woods
    "spruce_log": (lambda p, r, n: t_log_side(p, r, n, "#3e3428"), 123),
    "spruce_log_top": (lambda p, r, n: t_log_top_generic(p, r, n, "#3e3428", "#7a6448"), 124),
    "birch_log": (t_birch_log, 125),
    "birch_log_top": (lambda p, r, n: t_log_top_generic(p, r, n, "#c8c2b2", "#b8a888"), 126),
    "spruce_leaves": (lambda p, r, n: t_leaves_sparse(p, r, n, 0.2, 60, 150), 127),
    "birch_leaves": (lambda p, r, n: t_leaves_sparse(p, r, n, 0.35, 90, 200), 128),
    "vine": (t_vine, 129), "dead_bush": (t_dead_bush, 130),
    # interiors
    "crafting_table_top": (t_crafting_top, 131), "crafting_table_side": (t_crafting_side, 132),
    "crafting_table_front": (lambda p, r, n: t_crafting_side(p, r, n, True), 133),
    "bookshelf": (t_bookshelf, 134), "ladder": (t_ladder, 135),
}
