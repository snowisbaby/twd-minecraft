"""Fourth batch of block textures: the railroad and roads, rusting metal, riverbanks, fields and fences.
Called from tools/textures.py. Uses its helpers. Water is animated, so it's written by write_water()."""
import json, math, random
from PIL import Image
from textures import hexc, shade, mix, jitter, desat, ramp, fbm, clamp, t_stone, t_concrete
from blocks2 import metal, clear, RUST, STEEL, t_log_top_generic


def t_stripped(px, rng, n, base):
    b = hexc(base)
    for x in range(n):
        col = 0.9 + 0.08 * math.sin(x * 1.3) + rng.uniform(-0.03, 0.03)
        for y in range(n):
            c = shade(b, col + rng.uniform(-0.04, 0.04))
            if rng.random() < 0.03:
                c = shade(c, 0.7)  # nail holes and splits
            px[x, y] = desat(c, 0.3) + (255,)
    for _ in range(3):  # grey weathering streaks
        x = rng.randrange(n)
        for y in range(n):
            px[x, y] = mix(px[x, y][:3], (120, 118, 112), 0.35) + (255,)


def t_speckled(px, rng, n, pal):
    pal = [hexc(c) for c in pal]
    nz = fbm(n, n, rng, (4, 2), (0.5, 0.5))
    for y in range(n):
        for x in range(n):
            c = ramp(pal, nz[y][x] * 0.6 + rng.random() * 0.4)
            px[x, y] = desat(c, 0.3) + (255,)


def t_sand(px, rng, n):
    for y in range(n):
        for x in range(n):
            c = shade(hexc("#b4a482"), 0.9 + rng.uniform(-0.07, 0.07))
            if rng.random() < 0.04:
                c = hexc("#7a7262")
            px[x, y] = c + (255,)


def t_sandstone(px, rng, n, face):
    for y in range(n):
        for x in range(n):
            c = shade(hexc("#aa9a76"), 0.9 + rng.uniform(-0.05, 0.05))
            if face == "side" and y % 5 == 4:
                c = shade(c, 0.85)
            if face == "side" and y > 11:
                c = shade(c, 0.92)
            px[x, y] = c + (255,)
    if face == "top":
        for i in range(n):
            px[i, 0] = px[i, n - 1] = px[0, i] = px[n - 1, i] = shade(hexc("#aa9a76"), 0.8) + (255,)


def t_chiseled(px, rng, n):
    for y in range(n):
        for x in range(n):
            c = shade(hexc("#6e6c66"), 0.92 + rng.uniform(-0.05, 0.05))
            if x in (0, n - 1) or y in (0, n - 1):
                c = shade(c, 0.7)
            if 3 <= x <= 12 and 3 <= y <= 12 and (x in (3, 12) or y in (3, 12)):
                c = shade(c, 0.8)
            px[x, y] = c + (255,)
    for x in (5, 7, 9, 11):  # a tally of days someone scratched in
        for y in range(5, 11):
            px[x, y] = (62, 60, 56, 255)
    for k in range(8):
        px[4 + k, 10 - (k * 5) // 7] = (62, 60, 56, 255)


def t_rust_stage(px, rng, n, stage):
    """stage 0..3: bare steel plate to rusted through."""
    for y in range(n):
        for x in range(n):
            c = ramp(STEEL, 0.4 + 0.3 * rng.random())
            if x % 8 == 0 or y % 8 == 0:
                c = shade(c, 0.8)  # plate seams
            p = [0.05, 0.3, 0.6, 0.92][stage] + 0.15 * (y / n)
            if rng.random() < p:
                c = ramp(RUST, rng.random() * (0.5 + 0.5 * stage / 3))
            px[x, y] = c + (255,)
    for (x, y) in ((2, 2), (13, 2), (2, 13), (13, 13), (6, 2), (10, 13)):
        px[x, y] = (40, 40, 40, 255)  # rivets
    if stage == 3:
        for _ in range(3):  # holes
            x, y = rng.randrange(2, 14), rng.randrange(2, 14)
            px[x, y] = (18, 12, 8, 255)


def t_rail(px, rng, n):
    clear(px, n)
    for y in range(0, n, 4):  # rotten ties
        for x in range(1, 15):
            if rng.random() < 0.92:
                px[x, y] = jitter(rng, hexc("#4a3a2c"), 0.12) + (255,)
                px[x, y + 1] = jitter(rng, hexc("#3a2e24"), 0.12) + (255,)
    for x in (3, 12):
        for y in range(n):
            px[x, y] = ramp(RUST, 0.4 + 0.5 * rng.random()) + (255,)
            px[x + 1 if x == 3 else x - 1, y] = ramp(STEEL, 0.3 + 0.4 * rng.random()) + (255,)
    for _ in range(4):
        x, y = rng.randrange(n), rng.randrange(n)
        if px[x, y][3] == 0:
            px[x, y] = jitter(rng, hexc("#5a6a3a"), 0.1) + (255,)  # weeds through the ties


def t_rail_corner(px, rng, n):
    clear(px, n)
    for k in range(0, 16, 4):  # ties fanning around the bend
        a = math.radians(90 * k / 15)
        for r in range(4, 15):
            x, y = int(15.5 - r * math.cos(a)), int(15.5 - r * math.sin(a))
            if 0 <= x < n and 0 <= y < n and rng.random() < 0.9:
                px[x, y] = jitter(rng, hexc("#4a3a2c"), 0.12) + (255,)
    for R in (4.5, 12.5):
        for t in range(0, 200):
            a = math.radians(90 * t / 199)
            x, y = int(15.5 - R * math.cos(a)), int(15.5 - R * math.sin(a))
            if 0 <= x < n and 0 <= y < n:
                px[x, y] = ramp(RUST, 0.4 + 0.5 * rng.random()) + (255,)


def t_road_paint(px, rng, n):
    t_concrete(px, rng, n, "#a8964a")
    for _ in range(40):  # paint worn through to asphalt
        x, y = rng.randrange(n), rng.randrange(n)
        px[x, y] = shade(hexc("#3a3a38"), 0.9 + rng.uniform(-0.1, 0.1)) + (255,)


def t_lamp(px, rng, n, on):
    for y in range(n):
        for x in range(n):
            if x in (0, 1, n - 2, n - 1) or y in (0, 1, n - 2, n - 1) or x in (7, 8) or y in (7, 8):
                c = ramp(STEEL, rng.random())
                if rng.random() < 0.3:
                    c = ramp(RUST, rng.random())
            else:
                d = math.hypot(x - 7.5, y - 7.5)
                if on:
                    c = mix(hexc("#e8c878"), hexc("#8a6a3a"), min(1, d / 8))
                else:
                    c = mix(hexc("#4a4a44"), hexc("#2a2a28"), min(1, d / 8))
                if rng.random() < 0.1:
                    c = shade(c, 0.7)  # dirt on the glass
            px[x, y] = c + (255,)


def t_wheat(px, rng, n, stage):
    clear(px, n)
    h = 3 + stage * 12 // 7
    green, gold = hexc("#6a7a3a"), hexc("#b49a5a")
    col = mix(green, gold, stage / 7)
    for k in range(6):
        x = 1 + k * 3 % 15
        lean = rng.choice((-1, 0, 1))
        top = h - rng.randint(0, 2)
        for j in range(max(1, top)):
            xx = x + (lean * j) // 6
            if 0 <= xx < n:
                px[xx, n - 1 - j] = jitter(rng, desat(col, 0.25), 0.1) + (255,)
        if stage >= 5:  # heads of grain
            for j in range(top - 3, top):
                xx = x + (lean * j) // 6
                for dx in (-1, 1):
                    if 0 <= xx + dx < n and 0 <= n - 1 - j < n and rng.random() < 0.7:
                        px[xx + dx, n - 1 - j] = jitter(rng, desat(shade(gold, 0.9), 0.2), 0.1) + (255,)
    if stage == 7:  # some of the crop has gone over
        for _ in range(8):
            x, y = rng.randrange(n), rng.randrange(n // 2, n)
            if px[x, y][3]:
                px[x, y] = jitter(rng, hexc("#6a5a3a"), 0.1) + (255,)


BATCH = {
    # railroad and roads
    "rail": (t_rail, 301), "rail_corner": (t_rail_corner, 302),
    "yellow_concrete": (t_road_paint, 303),
    "redstone_lamp": (lambda p, r, n: t_lamp(p, r, n, False), 304),
    "redstone_lamp_on": (lambda p, r, n: t_lamp(p, r, n, True), 305),
    # rusting metal (copper stages)
    "copper_block": (lambda p, r, n: t_rust_stage(p, r, n, 0), 306),
    "exposed_copper": (lambda p, r, n: t_rust_stage(p, r, n, 1), 307),
    "weathered_copper": (lambda p, r, n: t_rust_stage(p, r, n, 2), 308),
    "oxidized_copper": (lambda p, r, n: t_rust_stage(p, r, n, 3), 309),
    # riverbanks
    "sand": (t_sand, 310),
    "sandstone": (lambda p, r, n: t_sandstone(p, r, n, "side"), 311),
    "sandstone_top": (lambda p, r, n: t_sandstone(p, r, n, "top"), 312),
    "sandstone_bottom": (lambda p, r, n: t_sandstone(p, r, n, "bottom"), 313),
    "granite": (lambda p, r, n: t_speckled(p, r, n, ("#6a5048", "#7a5e52", "#8a6e60", "#5a4a44")), 314),
    "diorite": (lambda p, r, n: t_speckled(p, r, n, ("#8a8882", "#a6a49c", "#bcb9b0", "#6e6c66")), 315),
    "chiseled_stone_bricks": (t_chiseled, 316),
    # fields and fences
    "stripped_oak_log": (lambda p, r, n: t_stripped(p, r, n, "#9a8460"), 317),
    "stripped_oak_log_top": (lambda p, r, n: t_log_top_generic(p, r, n, "#9a8460", "#a8946e"), 318),
    "stripped_spruce_log": (lambda p, r, n: t_stripped(p, r, n, "#7a6446"), 319),
    "stripped_spruce_log_top": (lambda p, r, n: t_log_top_generic(p, r, n, "#7a6446", "#8a7454"), 320),
    **{f"wheat_stage{k}": ((lambda k: lambda p, r, n: t_wheat(p, r, n, k))(k), 330 + k) for k in range(8)},
}


def write_water(rp_root, seed=400):
    """Murky, slow water: greyscale frames (the game tints them by biome), darker and less clear than usual."""
    rng = random.Random(seed)
    out = rp_root / "textures" / "block"
    frames_still, size = 32, 16
    base = fbm(size, size, rng, (4, 2), (0.6, 0.4))
    img = Image.new("RGBA", (size, size * frames_still))
    px = img.load()
    for f in range(frames_still):
        t = f / frames_still * 2 * math.pi
        for y in range(size):
            for x in range(size):
                v = base[(y + f // 4) % size][(x + f // 8) % size]
                v = 0.6 * v + 0.4 * (0.5 + 0.5 * math.sin(t + x * 0.4 + y * 0.3))
                g = clamp(95 + 55 * v)
                px[x, f * size + y] = (g, g, g, 215)
    img.save(out / "water_still.png")
    (out / "water_still.png.mcmeta").write_text(json.dumps({"animation": {"frametime": 3}}) + "\n")
    frames_flow, size = 32, 32
    base = fbm(size, size, rng, (8, 4, 2), (0.5, 0.3, 0.2))
    img = Image.new("RGBA", (size, size * frames_flow))
    px = img.load()
    for f in range(frames_flow):
        for y in range(size):
            for x in range(size):
                v = base[(y - f) % size][x]
                g = clamp(90 + 65 * v)
                px[x, f * size + y] = (g, g, g, 215)
    img.save(out / "water_flow.png")
    (out / "water_flow.png.mcmeta").write_text(json.dumps({"animation": {"frametime": 2}}) + "\n")
    still = Image.open(out / "water_still.png").crop((0, 0, 16, 16))
    return still
