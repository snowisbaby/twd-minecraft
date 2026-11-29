#!/usr/bin/env python3
"""Draws the pack's original textures (no vanilla or show art is used).

Writes into resourcepack/twd_resources/assets/ and skins/:
  - walker skins (zombie.png plus random variants for Entity Texture Features)
  - character skins for Easy NPC (skins/<name>.png)
  - weathered block textures and muted grass/foliage colour maps
  - title screen logo, edition line and pack icon
  - docs/preview/*.png preview sheets

Deterministic: the same seed always draws the same textures.
Run: python3 tools/textures.py   (needs Pillow)
"""
import colorsys, math, pathlib, random
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
RP = ROOT / "resourcepack" / "twd_resources" / "assets" / "minecraft"
SKINS = ROOT / "skins"
PREVIEW = ROOT / "docs" / "preview"


# ---------- colour helpers ----------

def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def clamp(v):
    return max(0, min(255, int(round(v))))


def shade(c, f):
    return tuple(clamp(x * f) for x in c[:3])


def mix(a, b, t):
    return tuple(clamp(a[i] * (1 - t) + b[i] * t) for i in range(3))


def jitter(rng, c, amt=0.08):
    return shade(c, 1 + rng.uniform(-amt, amt))


def desat(c, amount):
    h, l, s = colorsys.rgb_to_hls(*[x / 255 for x in c[:3]])
    r, g, b = colorsys.hls_to_rgb(h, l, s * (1 - amount))
    return (clamp(r * 255), clamp(g * 255), clamp(b * 255))


def value_noise(w, h, scale, rng):
    """Smooth noise in 0..1, tiling at the edges."""
    gw, gh = max(1, w // scale), max(1, h // scale)
    grid = [[rng.random() for _ in range(gw)] for _ in range(gh)]
    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            fx, fy = x / scale, y / scale
            x0, y0 = int(fx) % gw, int(fy) % gh
            x1, y1 = (x0 + 1) % gw, (y0 + 1) % gh
            tx, ty = fx - int(fx), fy - int(fy)
            tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
            a = grid[y0][x0] * (1 - tx) + grid[y0][x1] * tx
            b = grid[y1][x0] * (1 - tx) + grid[y1][x1] * tx
            out[y][x] = a * (1 - ty) + b * ty
    return out


def fbm(w, h, rng, scales=(8, 4, 2), weights=(0.5, 0.3, 0.2)):
    layers = [value_noise(w, h, s, rng) for s in scales]
    return [[sum(l[y][x] * wt for l, wt in zip(layers, weights)) for x in range(w)] for y in range(h)]


def ramp(colors, t):
    t = max(0.0, min(0.999, t))
    i = t * (len(colors) - 1)
    return mix(colors[int(i)], colors[int(i) + 1], i - int(i))


# ---------- skins ----------
# 64x64 humanoid layout (player skins and the zombie texture share it).
# Each part: origin (u, v) and size (w, h, d). Faces follow the standard cube unwrap.
PARTS = {
    "head": ((0, 0), (8, 8, 8)),
    "hat": ((32, 0), (8, 8, 8)),
    "body": ((16, 16), (8, 12, 4)),
    "jacket": ((16, 32), (8, 12, 4)),
    "rarm": ((40, 16), (4, 12, 4)),
    "rsleeve": ((40, 32), (4, 12, 4)),
    "larm": ((32, 48), (4, 12, 4)),
    "lsleeve": ((48, 48), (4, 12, 4)),
    "rleg": ((0, 16), (4, 12, 4)),
    "rpants": ((0, 32), (4, 12, 4)),
    "lleg": ((16, 48), (4, 12, 4)),
    "lpants": ((0, 48), (4, 12, 4)),
}


def faces(part):
    (u, v), (w, h, d) = PARTS[part]
    return {
        "top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d),
        "right": (u, v + d, d, h), "front": (u + d, v + d, w, h),
        "left": (u + d + w, v + d, d, h), "back": (u + d + w + d, v + d, w, h),
    }


class Skin:
    def __init__(self, seed):
        self.img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        self.px = self.img.load()
        self.rng = random.Random(seed)

    def fill(self, part, color, face=None, rows=None, noise=0.06):
        for name, (x, y, w, h) in faces(part).items():
            if face and name not in (face if isinstance(face, (list, tuple)) else [face]):
                continue
            for j in range(h):
                if rows and not (rows[0] <= j < rows[1]) and name not in ("top", "bottom"):
                    continue
                for i in range(w):
                    self.px[x + i, y + j] = jitter(self.rng, color, noise) + (255,)

    def put(self, part, face, i, j, color):
        x, y, w, h = faces(part)[face]
        if 0 <= i < w and 0 <= j < h:
            c = color if len(color) == 4 else color + (255,)
            self.px[x + i, y + j] = c

    def get(self, part, face, i, j):
        x, y, w, h = faces(part)[face]
        return self.px[x + i, y + j]

    def limb_rows(self, part, start, end, color, noise=0.06):
        for name, (x, y, w, h) in faces(part).items():
            if name in ("top", "bottom"):
                continue
            for j in range(start, min(end, h)):
                for i in range(w):
                    self.px[x + i, y + j] = jitter(self.rng, color, noise) + (255,)

    def blood(self, n, dark=(92, 18, 14), parts=("body", "rarm", "larm", "rleg", "lleg", "head")):
        for _ in range(n):
            part = self.rng.choice(parts)
            face = self.rng.choice(["front", "front", "left", "right", "back"])
            x, y, w, h = faces(part)[face]
            cx, cy = self.rng.randrange(w), self.rng.randrange(h)
            for _ in range(self.rng.randint(2, 6)):
                i, j = cx + self.rng.randint(-1, 1), cy + self.rng.randint(0, 2)
                if 0 <= i < w and 0 <= j < h:
                    self.px[x + i, y + j] = jitter(self.rng, dark, 0.15) + (255,)

    def tears(self, n, skin, parts=("body", "rarm", "larm", "rleg", "lleg")):
        """Holes in clothing that show skin underneath."""
        for _ in range(n):
            part = self.rng.choice(parts)
            face = self.rng.choice(["front", "back", "left", "right"])
            x, y, w, h = faces(part)[face]
            cx, cy = self.rng.randrange(w), self.rng.randrange(h)
            for _ in range(self.rng.randint(1, 4)):
                i, j = cx + self.rng.randint(-1, 1), cy + self.rng.randint(-1, 1)
                if 0 <= i < w and 0 <= j < h:
                    self.px[x + i, y + j] = jitter(self.rng, skin, 0.1) + (255,)

    def save(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path)


def draw_person(seed, skin, hair, style="short", beard=None, shirt="#777777", shirt_style="tee",
                pants="#3b4a63", shoes="#2b2520", hat=None, eyes="#3a2a1e", extras=(), walker=False):
    s = Skin(seed)
    skin, hair, shirt, pants, shoes, eyes = map(hexc, (skin, hair, shirt, pants, shoes, eyes))
    # head
    s.fill("head", skin)
    for f in ("top",):
        s.fill("head", hair, face=f)
    hair_rows = {"short": 2, "long": 2, "buzz": 1, "bald": 0}[style]
    for f in ("front", "left", "right", "back"):
        x, y, w, h = faces("head")[f]
        top = hair_rows if f == "front" else {"short": 3, "long": 7, "buzz": 2, "bald": 0}[style]
        for j in range(top):
            for i in range(w):
                s.put("head", f, i, j, jitter(s.rng, hair, 0.1))
    if style == "long":  # hair framing the face
        for j in range(2, 6):
            s.put("head", "front", 0, j, jitter(s.rng, hair, 0.1))
            s.put("head", "front", 7, j, jitter(s.rng, hair, 0.1))
    # face
    white = (225, 220, 205)
    if walker:
        for i in (1, 2, 5, 6):
            s.put("head", "front", i, 4, (25, 22, 20))
        s.put("head", "front", 2, 4, (190, 185, 150))
        s.put("head", "front", 5, 4, (190, 185, 150))
        for i in (1, 2, 5, 6):
            s.put("head", "front", i, 3, shade(skin, 0.7))
        # slack, open jaw: a dark gap, off-centre, with one broken tooth
        for i in (2, 3, 4):
            s.put("head", "front", i, 6, (34, 16, 14))
        s.put("head", "front", 3, 7, (48, 20, 16))
        s.put("head", "front", 4, 7, (48, 20, 16))
        s.put("head", "front", 2, 6, (165, 155, 125))
        s.put("head", "front", 5, 6, shade(skin, 0.6))
    else:
        for i, c in ((1, white), (2, eyes), (5, eyes), (6, white)):
            s.put("head", "front", i, 4, c)
        for i in (1, 2, 5, 6):
            s.put("head", "front", i, 3, shade(hair, 0.9))
        s.put("head", "front", 3, 5, shade(skin, 0.85))
        s.put("head", "front", 4, 5, shade(skin, 0.85))
        for i in range(3, 5):
            s.put("head", "front", i, 6, shade(skin, 0.65))
    if beard:
        b = hexc(beard)
        for i in range(1, 7):
            s.put("head", "front", i, 7, jitter(s.rng, b, 0.1))
        for i in (1, 2, 5, 6):
            s.put("head", "front", i, 6, jitter(s.rng, b, 0.1))
        for f in ("left", "right"):
            for j in range(5, 8):
                s.put("head", f, 7 if f == "left" else 0, j, jitter(s.rng, b, 0.1))
    # torso and arms
    sleeve_len = {"tee": 4, "button": 12, "tank": 0, "coat": 12, "plaid": 12, "vest": 4, "gown": 3}[shirt_style]
    s.fill("body", shirt)
    for arm in ("rarm", "larm"):
        s.fill(arm, skin)
        if sleeve_len:
            s.limb_rows(arm, 0, sleeve_len, shirt)
        s.fill(arm, shirt if sleeve_len else skin, face="top")
    if shirt_style == "plaid":
        dark = shade(shirt, 0.6)
        for part in ("body", "rarm", "larm"):
            for f in ("front", "back", "left", "right"):
                x, y, w, h = faces(part)[f]
                for j in range(h):
                    for i in range(w):
                        if (i % 4 == 1) or (j % 4 == 1):
                            s.px[x + i, y + j] = jitter(s.rng, dark, 0.05) + (255,)
    if shirt_style == "button":
        for j in range(12):
            s.put("body", "front", 3, j, shade(shirt, 0.8))
        s.put("body", "front", 2, 0, shade(shirt, 0.75)); s.put("body", "front", 5, 0, shade(shirt, 0.75))
    if shirt_style == "coat":
        for j in range(12):
            s.put("body", "front", 3, j, shade(shirt, 0.85))
            s.put("body", "front", 4, j, shade(shirt, 0.85))
    if shirt_style in ("tee", "tank", "vest"):
        s.put("body", "front", 3, 0, skin); s.put("body", "front", 4, 0, skin)
    if shirt_style == "vest":
        vest = shade(shirt, 0.5)
        for j in range(12):
            for i in (0, 1, 6, 7):
                s.put("body", "front", i, j, jitter(s.rng, vest, 0.06))
            for i in range(8):
                s.put("body", "back", i, j, jitter(s.rng, vest, 0.06))
    if shirt_style == "gown":
        for j in range(12):
            for i in range(8):
                if (i + j) % 3 == 0:
                    s.put("body", "front", i, j, shade(shirt, 0.88))
    # legs
    for leg in ("rleg", "lleg"):
        s.fill(leg, pants)
        s.limb_rows(leg, 10, 12, shoes)
        s.fill(leg, shoes, face="bottom")
    if shirt_style == "gown":
        for leg in ("rleg", "lleg"):
            s.limb_rows(leg, 0, 4, shirt)
            s.limb_rows(leg, 4, 10, skin)
    # belt
    if "belt" in extras or "badge" in extras:
        for f in ("front", "back", "left", "right"):
            x, y, w, h = faces("body")[f]
            for i in range(w):
                s.put("body", f, i, 11, (52, 36, 24))
        s.put("body", "front", 3, 11, (170, 150, 90))
    if "badge" in extras:
        s.put("body", "front", 5, 2, (205, 180, 90))
        s.put("body", "front", 6, 2, (180, 150, 70))
    if "holster" in extras:
        s.put("rleg", "right", 1, 0, (40, 30, 22)); s.put("rleg", "right", 1, 1, (40, 30, 22)); s.put("rleg", "right", 2, 1, (30, 30, 30))
    if "glasses" in extras:
        for i in (1, 2, 5, 6):
            s.put("head", "front", i, 4, (40, 40, 45) if i in (1, 6) else (120, 140, 150))
        s.put("head", "front", 3, 4, (40, 40, 45)); s.put("head", "front", 4, 4, (40, 40, 45))
    if "strap" in extras:  # a bag or quiver strap across the chest
        for j in range(12):
            i = 7 - (j * 7) // 11
            s.put("body", "front", i, j, (70, 50, 32))
            s.put("body", "back", 7 - i, j, (70, 50, 32))
    if "overalls" in extras:
        ov = hexc("#3d5a80")
        for j in range(4, 12):
            for i in range(1, 7):
                s.put("body", "front", i, j, jitter(s.rng, ov, 0.06))
        for j in range(0, 4):
            s.put("body", "front", 1, j, ov); s.put("body", "front", 6, j, ov)
    # hats go on the outer head layer
    if hat:
        kind, col = hat
        col = hexc(col)
        for f in ("top",):
            s.fill("hat", col, face=f)
        for f in ("front", "left", "right", "back"):
            for j in range(2):
                x, y, w, h = faces("hat")[f]
                for i in range(w):
                    s.put("hat", f, i, j, jitter(s.rng, col, 0.06))
        if kind == "cap":
            for i in range(8):
                s.put("hat", "front", i, 2, shade(col, 0.75))
        if kind == "bucket":
            for f in ("front", "left", "right", "back"):
                x, y, w, h = faces("hat")[f]
                for i in range(w):
                    s.put("hat", f, i, 2, shade(col, 0.85))
        if kind == "beanie":
            for f in ("front", "left", "right", "back"):
                x, y, w, h = faces("hat")[f]
                for i in range(w):
                    s.put("hat", f, i, 2, shade(col, 0.8))
    if "blood" in extras:
        s.blood(4)
    return s


def draw_walker(seed, clothes, skin_hue):
    """A decayed walker in what they died in."""
    rng = random.Random(seed)
    base_skin = {"grey": "#7d8577", "green": "#6f7d62", "pale": "#9a9887", "dark": "#5b5a4c"}[skin_hue]
    args = dict(clothes)
    args["skin"] = base_skin
    args.setdefault("hair", "#2c2620")
    s = draw_person(seed, walker=True, extras=(), **args)
    sk = hexc(base_skin)
    # dirt and rot on everything
    for y in range(64):
        for x in range(64):
            p = s.px[x, y]
            if p[3] == 0:
                continue
            c = desat(p[:3], 0.35)
            c = shade(c, 0.88 + rng.uniform(-0.08, 0.06))
            if rng.random() < 0.05:
                c = mix(c, (60, 50, 38), 0.5)
            s.px[x, y] = c + (255,)
    s.tears(10, shade(sk, 0.9))
    s.blood(9, dark=(78, 22, 16))
    # exposed bone on one forearm and the jaw
    s.put("rarm", "front", 1, 9, (205, 198, 170)); s.put("rarm", "front", 2, 10, (190, 182, 155))
    s.put("head", "left", 2, 6, (75, 30, 25)); s.put("head", "left", 3, 6, (200, 190, 165))
    # veins
    for _ in range(6):
        part = rng.choice(["rarm", "larm", "head"])
        x, y, w, h = faces(part)["front"]
        i, j = rng.randrange(w), rng.randrange(h)
        if s.px[x + i, y + j][:3] and rng.random() < 0.7:
            s.px[x + i, y + j] = (55, 62, 70, 255)
    return s


CHARACTERS = {
    # file name: arguments for draw_person (original characters; see data/names.csv)
    "cole_whitaker": dict(skin="#d9a982", hair="#4a3424", beard="#4a3424", shirt="#b49a6c", shirt_style="button",
                          pants="#4b3b2c", shoes="#2a1d14", extras=("badge", "belt", "holster")),
    "danny_cho": dict(skin="#e6bf95", hair="#141414", shirt="#8e2f2a", shirt_style="tee", pants="#3c4e6e",
                      hat=("cap", "#2e3a4e")),
    "jesse_tull": dict(skin="#cf9d76", hair="#5a4632", style="long", beard="#5a4632", shirt="#6b6255", shirt_style="vest",
                       pants="#4a4134", shoes="#2d241b", extras=("strap",)),
    "boone_tull": dict(skin="#d39c78", hair="#6f5a44", style="buzz", beard="#6f5a44", shirt="#3a3a38", shirt_style="tank",
                       pants="#4b4a3e", extras=("belt",)),
    "wade_barlow": dict(skin="#d8a27c", hair="#1f1a17", style="buzz", shirt="#5e6c78", shirt_style="tee", pants="#3a3a40",
                        extras=("belt",)),
    "nora_whitaker": dict(skin="#e3b796", hair="#3c2a1e", style="long", shirt="#8aa3b8", shirt_style="button",
                          pants="#3d4c66", eyes="#4a5a3a"),
    "eli_whitaker": dict(skin="#e5bb98", hair="#4a3424", shirt="#5d7a5a", shirt_style="tee", pants="#40506a",
                         hat=("cap", "#7a2626")),
    "walt_hobbs": dict(skin="#e0b394", hair="#d9d6cf", style="short", beard="#e2dfd8", shirt="#9b7b4a", shirt_style="plaid",
                       pants="#6a6455", hat=("bucket", "#8a8a6a"), extras=("glasses",)),
    "ruth_halloway": dict(skin="#e6c3a8", hair="#a8a39a", style="buzz", shirt="#9c8f7a", shirt_style="coat",
                          pants="#55524a"),
    "paige_hale": dict(skin="#e8c2a0", hair="#c8a86a", style="long", shirt="#5f6e48", shirt_style="tank", pants="#41506a",
                       eyes="#3b5d7a"),
    "tess_hale": dict(skin="#efcfb0", hair="#d8bc80", style="long", shirt="#c9b36a", shirt_style="tee", pants="#4a5d7a",
                      eyes="#3b5d7a"),
    "marcus_bell": dict(skin="#6b4630", hair="#1a1410", style="bald", shirt="#d9d4c8", shirt_style="tee", pants="#4a4840"),
    "hector_ruiz": dict(skin="#b98560", hair="#1c1612", beard="#1c1612", shirt="#4f6a8a", shirt_style="plaid",
                        pants="#3f3a34"),
    "opal_simms": dict(skin="#7a5038", hair="#1e1612", style="short", shirt="#6a5a7a", shirt_style="button", pants="#3a3a3a"),
    "earl_pruitt": dict(skin="#dba886", hair="#7a5e3e", style="short", shirt="#c2b8a0", shirt_style="tee",
                        pants="#3d5a80", extras=("overalls",)),
    "vern_halloway": dict(skin="#dfab8a", hair="#6a5a4a", style="buzz", shirt="#e6e2d6", shirt_style="tank", pants="#5a5444"),
    "lily_halloway": dict(skin="#efd0b4", hair="#9a7a52", style="long", shirt="#b98aa0", shirt_style="tee", pants="#5a6a8a"),
    "lars_halvorsen": dict(skin="#e8c6aa", hair="#7c776e", style="short", shirt="#e8e8e2", shirt_style="coat",
                           pants="#4a4a50", extras=("glasses",)),
}

WALKERS = [
    ("plaid", dict(shirt="#6a3a2c", shirt_style="plaid", pants="#3c4a5c"), "grey"),
    ("gown", dict(shirt="#9fb3b8", shirt_style="gown", pants="#9fb3b8", shoes="#7d8577", style="bald"), "pale"),
    ("officer", dict(shirt="#2f3a4c", shirt_style="button", pants="#262d3a", style="buzz"), "green"),
    ("suit", dict(shirt="#3a3a3e", shirt_style="coat", pants="#2e2e32", hair="#3a3028"), "dark"),
    ("worker", dict(shirt="#b8a24a", shirt_style="tee", pants="#4a4436", hair="#5a4a3a", style="buzz"), "grey"),
    ("farmer", dict(shirt="#c2b8a0", shirt_style="tee", pants="#3d5a80", hair="#7a6a52", style="long"), "green"),
]


# ---------- blocks ----------

def tile(name, fn, seed, size=16):
    rng = random.Random(seed)
    img = Image.new("RGBA", (size, size))
    fn(img.load(), rng, size)
    p = RP / "textures" / "block" / f"{name}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p)
    return img


def t_stone(px, rng, n, base=("#5e5e5a", "#6e6d68", "#7c7a74", "#8a8780")):
    pal = [hexc(c) for c in base]
    nz = fbm(n, n, rng, (8, 4, 2), (0.45, 0.35, 0.2))
    for y in range(n):
        for x in range(n):
            px[x, y] = ramp(pal, nz[y][x] + rng.uniform(-0.08, 0.08)) + (255,)
    x, y = rng.randrange(n), rng.randrange(n)  # one faint hairline crack
    for _ in range(3):
        px[x % n, y % n] = shade(px[x % n, y % n][:3], 0.82) + (255,)
        x += rng.choice((-1, 1)); y += 1


def t_cobble(px, rng, n, moss=False):
    pal = [hexc(c) for c in ("#4a4a46", "#62615b", "#77756e", "#8a8780")]
    cells = [(rng.uniform(0, n), rng.uniform(0, n), rng.random()) for _ in range(9)]
    for y in range(n):
        for x in range(n):
            ds = sorted((min(abs(x - cx), n - abs(x - cx)) ** 2 + min(abs(y - cy), n - abs(y - cy)) ** 2, v) for cx, cy, v in cells)
            edge = ds[1][0] - ds[0][0]
            if edge < 5:
                c = hexc("#4a4944")
            else:
                c = ramp(pal, 0.35 + ds[0][1] * 0.5 + rng.uniform(-0.1, 0.1))
            if moss and rng.random() < 0.28 + (0.3 if edge < 9 else 0):
                c = mix(c, hexc("#5a6a3a"), 0.75)
            px[x, y] = c + (255,)


def t_bricks(px, rng, n, cracked=False, stone=True):
    if stone:
        pal = [hexc(c) for c in ("#5c5b56", "#6e6c66", "#7d7b74")]
        mortar = hexc("#45443f")
    else:
        pal = [hexc(c) for c in ("#6e3e30", "#7e4a38", "#8a5640")]
        mortar = hexc("#8a857a")
    rows = 4 if not stone else 2
    rh = n // (rows * (1 if stone else 1))
    rh = 8 if stone else 4
    for y in range(n):
        row = y // rh
        off = (rh if stone else 4) if row % 2 else 0
        bw = 16 if stone else 8
        for x in range(n):
            if y % rh == rh - 1 or (x + off) % bw == bw - 1:
                c = mortar
            else:
                c = jitter(rng, ramp(pal, rng.random() * 0.6 + 0.2), 0.05)
                if (y % rh == 0 or (x + off) % bw == 0):
                    c = shade(c, 1.08)
            px[x, y] = c + (255,)
    if cracked:
        x, y = rng.randrange(4, 12), 0
        while y < n:
            px[x % n, y] = hexc("#2e2d2a") + (255,)
            if rng.random() < 0.5:
                px[(x + 1) % n, y] = hexc("#3a3935") + (255,)
            x += rng.choice((-1, 0, 1)); y += 1
    # grime streaks running down
    for _ in range(3):
        x = rng.randrange(n)
        for y in range(rng.randrange(n // 2), n):
            r, g, b, a = px[x, y]
            px[x, y] = shade((r, g, b), 0.86) + (255,)


def t_planks(px, rng, n, base="#7a6a52"):
    b = hexc(base)
    for y in range(n):
        board = y // 4
        seed_off = rng.random()
        for x in range(n):
            grain = math.sin((x * 0.9 + board * 7) + 3 * math.sin(y * 0.7 + board)) * 0.06
            c = shade(b, 0.92 + grain + rng.uniform(-0.04, 0.04) + (board % 2) * 0.05)
            c = desat(c, 0.25)
            if y % 4 == 3:
                c = shade(c, 0.62)
            px[x, y] = c + (255,)
        # nails
        if board % 2 == 0:
            px[(board * 5 + 2) % n, board * 4 + 1] = hexc("#3a302a") + (255,)
    for _ in range(4):  # weathering spots
        x, y = rng.randrange(n), rng.randrange(n)
        px[x, y] = shade(px[x, y][:3], 0.8) + (255,)


def t_log_side(px, rng, n, base="#4f4335"):
    b = hexc(base)
    for x in range(n):
        col = 0.85 + 0.15 * math.sin(x * 1.7 + rng.random()) + rng.uniform(-0.05, 0.05)
        for y in range(n):
            c = shade(b, col + rng.uniform(-0.05, 0.05))
            if (x * 3 + y) % 11 == 0:
                c = shade(c, 0.75)
            px[x, y] = desat(c, 0.2) + (255,)


def t_log_top(px, rng, n):
    bark, wood = hexc("#4f4335"), hexc("#8f7a5a")
    for y in range(n):
        for x in range(n):
            if x in (0, n - 1) or y in (0, n - 1):
                c = shade(bark, 0.9 + rng.uniform(-0.05, 0.05))
            else:
                d = max(abs(x - 7.5), abs(y - 7.5))
                c = shade(wood, 0.92 + 0.08 * math.sin(d * 2.2) + rng.uniform(-0.03, 0.03))
            px[x, y] = desat(c, 0.2) + (255,)


def t_dirt(px, rng, n):
    pal = [hexc(c) for c in ("#4a3a2c", "#5a4634", "#6a523c", "#76604a")]
    nz = fbm(n, n, rng, (4, 2, 1), (0.4, 0.35, 0.25))
    for y in range(n):
        for x in range(n):
            c = ramp(pal, nz[y][x])
            if rng.random() < 0.05:
                c = hexc("#8a8070")  # pebbles
            px[x, y] = c + (255,)


def t_gray_tint(px, rng, n, lo=110, hi=200, alpha=None):
    nz = fbm(n, n, rng, (4, 2, 1), (0.4, 0.35, 0.25))
    for y in range(n):
        for x in range(n):
            v = clamp(lo + (hi - lo) * nz[y][x] + rng.uniform(-12, 12))
            a = 255
            if alpha is not None:
                a = 255 if rng.random() > alpha else 0
            px[x, y] = (v, v, v, a)


def t_grass_top(px, rng, n):
    t_gray_tint(px, rng, n, 120, 205)
    for _ in range(14):  # dead patches stay light so the tint reads as dry
        x, y = rng.randrange(n), rng.randrange(n)
        px[x, y] = (215, 210, 200, 255)


def t_grass_side(px, rng, n):
    t_dirt(px, rng, n)


def t_grass_side_overlay(px, rng, n):
    for y in range(n):
        for x in range(n):
            px[x, y] = (0, 0, 0, 0)
    for x in range(n):
        depth = rng.choice((2, 3, 3, 4, 5))
        for y in range(depth):
            v = clamp(150 + rng.uniform(-25, 30))
            px[x, y] = (v, v, v, 255)


def t_leaves(px, rng, n):
    nz = fbm(n, n, rng, (4, 2), (0.6, 0.4))
    for y in range(n):
        for x in range(n):
            if rng.random() < 0.22:
                px[x, y] = (0, 0, 0, 0)
            else:
                v = clamp(80 + 120 * nz[y][x] + rng.uniform(-15, 15))
                px[x, y] = (v, v, v, 255)


def t_short_grass(px, rng, n):
    for y in range(n):
        for x in range(n):
            px[x, y] = (0, 0, 0, 0)
    for _ in range(9):
        x = rng.randrange(1, n - 1)
        h = rng.randint(5, 13)
        lean = rng.choice((-1, 0, 1))
        for k in range(h):
            xx = x + (lean * k) // 5
            v = clamp(130 + k * 5 + rng.uniform(-15, 15))
            if 0 <= xx < n:
                px[xx, n - 1 - k] = (v, v, v, 255)


def t_gravel(px, rng, n):
    pal = [hexc(c) for c in ("#55524c", "#6c6862", "#86827a", "#9a958c")]
    for y in range(n):
        for x in range(n):
            px[x, y] = ramp(pal, rng.random()) + (255,)


def t_glass(px, rng, n):
    for y in range(n):
        for x in range(n):
            if x in (0, n - 1) or y in (0, n - 1):
                px[x, y] = (150, 158, 160, 255)
            else:
                px[x, y] = (200, 210, 205, 0)
    for _ in range(12):  # grime
        x, y = rng.randrange(1, n - 1), rng.randrange(n // 2, n - 1)
        px[x, y] = (110, 100, 80, 110)
    x, y = rng.randrange(4, 12), 1
    for _ in range(9):  # a crack
        if 0 < x < n - 1 and 0 < y < n - 1:
            px[x, y] = (230, 235, 235, 200)
        x += rng.choice((-1, 1)); y += 1
    for k in range(3, 7):
        px[k, k - 1] = (235, 240, 240, 90)


def t_concrete(px, rng, n, base="#8a8780"):
    b = hexc(base)
    nz = fbm(n, n, rng, (8, 4), (0.6, 0.4))
    for y in range(n):
        for x in range(n):
            c = shade(b, 0.88 + 0.16 * nz[y][x] + rng.uniform(-0.03, 0.03))
            if y > n * 0.6 and rng.random() < 0.25:
                c = shade(c, 0.85)
            px[x, y] = c + (255,)
    for _ in range(2):  # faint water stains
        x = rng.randrange(n)
        for y in range(rng.randrange(n // 2, n), n):
            px[x, y] = shade(px[x, y][:3], 0.93) + (255,)


def colormap(name, lo_color, hi_color, dry_color, seed):
    """Biome tint map: x = temperature (hot on the left), y = rainfall. Muted, late-summer tones."""
    rng = random.Random(seed)
    img = Image.new("RGB", (256, 256))
    px = img.load()
    lo, hi, dry = hexc(lo_color), hexc(hi_color), hexc(dry_color)
    for y in range(256):
        for x in range(256):
            temp = 1 - x / 255
            rain = 1 - y / 255
            c = mix(lo, hi, rain)
            c = mix(c, dry, max(0.0, temp - rain) * 0.9)
            px[x, y] = jitter(rng, c, 0.01)
    p = RP / "textures" / "colormap" / f"{name}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p)
    return img


# ---------- title, icon ----------

FONT = {  # 5x7 block letters
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def draw_text(px, text, x0, y0, scale, color, rng, distress=0.0, shadow=None):
    x = x0
    for ch in text:
        g = FONT[ch]
        for gy, row in enumerate(g):
            for gx, bit in enumerate(row):
                if bit == "1":
                    for sy in range(scale):
                        for sx in range(scale):
                            if rng.random() < distress:
                                continue
                            X, Y = x + gx * scale + sx, y0 + gy * scale + sy
                            if shadow:
                                px[X + scale // 2, Y + scale // 2] = shadow
                            c = shade(color, 1 + rng.uniform(-0.12, 0.08) - 0.2 * (gy / 7))
                            px[X, Y] = c + (255,)
        x += (len(g[0]) + 1) * scale
    return x


def text_width(text, scale):
    return sum((len(FONT[c][0]) + 1) * scale for c in text) - scale


def title_logo(seed):
    rng = random.Random(seed)
    img = Image.new("RGBA", (256, 64), (0, 0, 0, 0))
    px = img.load()
    text = "AFTER THE TURN"
    sc = 3
    w = text_width(text, sc)
    x0 = (256 - w) // 2
    # shadow pass then letters
    rng2 = random.Random(seed + 1)
    draw_text(px, text, x0 + 2, 12 + 2, sc, (30, 8, 6), rng2, 0.0)
    draw_text(px, text, x0, 12, sc, hexc("#a8261c"), rng, 0.12)
    for _ in range(26):  # drips
        x = rng.randrange(x0, x0 + w)
        y = 12 + 7 * sc
        if px[x, y - 1][3]:
            for k in range(rng.randint(1, 6)):
                if y + k < 44:
                    px[x, y + k] = (120, 20, 14, 255)
    p = RP / "textures" / "gui" / "title" / "minecraft.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p)
    # edition line under the logo
    ed = Image.new("RGBA", (128, 16), (0, 0, 0, 0))
    epx = ed.load()
    sub = "A SURVIVAL STORY"
    draw_text(epx, sub.replace("Y", "Y"), (128 - text_width(sub, 1)) // 2, 4, 1, (200, 196, 186), random.Random(seed + 2))
    ed.save(p.parent / "edition.png")
    return img


def pack_icon(walker_skin):
    icon = Image.new("RGBA", (128, 128), (22, 20, 18, 255))
    face = walker_skin.img.crop((8, 8, 16, 16)).resize((96, 96), Image.NEAREST)
    icon.alpha_composite(face, (16, 10))
    d = ImageDraw.Draw(icon)
    d.rectangle((0, 108, 128, 128), fill=(22, 20, 18, 255))
    px = icon.load()
    draw_text(px, "TURN", (128 - text_width("TURN", 3)) // 2, 106, 3, hexc("#a8261c"), random.Random(5))
    icon.save(ROOT / "resourcepack" / "twd_resources" / "pack.png")
    return icon


# ---------- preview ----------

def flat_front(skin):
    """A front view of a skin: head, body, arms, legs (and hats/overlays), 16x32, scaled up later."""
    src = skin.img
    out = Image.new("RGBA", (16, 32), (0, 0, 0, 0))

    def paste(part, face, dx, dy):
        x, y, w, h = faces(part)[face]
        out.alpha_composite(src.crop((x, y, x + w, y + h)), (dx, dy))
    paste("head", "front", 4, 0); paste("hat", "front", 4, 0)
    paste("body", "front", 4, 8); paste("rarm", "front", 0, 8); paste("larm", "front", 12, 8)
    paste("rleg", "front", 4, 20); paste("lleg", "front", 8, 20)
    return out


def preview_sheet(path, items, cols, cell, label_h=0):
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell[0], rows * cell[1]), (34, 32, 30, 255))
    for k, im in enumerate(items):
        x, y = (k % cols) * cell[0], (k // cols) * cell[1]
        sheet.alpha_composite(im, (x + (cell[0] - im.width) // 2, y + (cell[1] - im.height) // 2))
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)


def main():
    # walkers
    walkers = []
    for k, (name, clothes, hue) in enumerate(WALKERS):
        s = draw_walker(1000 + k, clothes, hue)
        if k == 0:
            s.save(RP / "textures" / "entity" / "zombie" / "zombie.png")
        else:
            # OptiFine-style random textures, read by Entity Texture Features: zombie2.png, zombie3.png ...
            s.save(RP / "optifine" / "random" / "entity" / "zombie" / f"zombie{k + 1}.png")
        walkers.append(s)
    # characters
    people = []
    for k, (name, args) in enumerate(CHARACTERS.items()):
        s = draw_person(2000 + k, **args)
        s.save(SKINS / f"{name}.png")
        people.append(s)
    # blocks
    blocks = {
        "stone": (t_stone, 1), "cobblestone": (t_cobble, 2),
        "mossy_cobblestone": (lambda p, r, n: t_cobble(p, r, n, moss=True), 3),
        "stone_bricks": (t_bricks, 4), "cracked_stone_bricks": (lambda p, r, n: t_bricks(p, r, n, cracked=True), 5),
        "bricks": (lambda p, r, n: t_bricks(p, r, n, stone=False), 6),
        "oak_planks": (t_planks, 7), "spruce_planks": (lambda p, r, n: t_planks(p, r, n, "#5a4a3a"), 8),
        "oak_log": (t_log_side, 9), "oak_log_top": (t_log_top, 10),
        "dirt": (t_dirt, 11), "grass_block_top": (t_grass_top, 12), "grass_block_side": (t_grass_side, 13),
        "grass_block_side_overlay": (t_grass_side_overlay, 14), "oak_leaves": (t_leaves, 15),
        "grass": (t_short_grass, 16), "gravel": (t_gravel, 17), "glass": (t_glass, 18),
        "gray_concrete": (lambda p, r, n: t_concrete(p, r, n, "#55554f"), 19),
        "white_concrete": (lambda p, r, n: t_concrete(p, r, n, "#a8a59c"), 20),
    }
    tiles = {name: tile(name, fn, seed) for name, (fn, seed) in blocks.items()}
    import blocks2
    tiles2 = {name: tile(name, fn, seed) for name, (fn, seed) in blocks2.BATCH.items()}
    import blocks3
    tiles3 = {name: tile(name, fn, seed) for name, (fn, seed) in blocks3.BATCH.items()}
    import blocks4
    tiles4 = {name: tile(name, fn, seed) for name, (fn, seed) in blocks4.BATCH.items()}
    water = blocks4.write_water(RP)
    import items, json as _json
    item_imgs, item_names = items.draw_all(RP)
    import gui
    g = gui.draw_all(RP)
    lang = RP / "lang" / "en_us.json"
    data = _json.loads(lang.read_text())
    data.update(item_names)
    lang.write_text(_json.dumps(data, indent=2) + "\n")
    grass_map = colormap("grass", "#7c8a52", "#5f7046", "#a89a62", 30)
    foliage_map = colormap("foliage", "#6a7a40", "#4f6236", "#9a8a50", 31)
    title = title_logo(40)
    icon = pack_icon(walkers[0])

    # previews
    scale = 6
    preview_sheet(PREVIEW / "walkers.png", [flat_front(s).resize((16 * scale, 32 * scale), Image.NEAREST) for s in walkers],
                  6, (16 * scale + 24, 32 * scale + 24))
    preview_sheet(PREVIEW / "characters.png", [flat_front(s).resize((16 * scale, 32 * scale), Image.NEAREST) for s in people],
                  9, (16 * scale + 20, 32 * scale + 24))

    def tinted(name, cmap_color):
        im = tiles[name].copy()
        px = im.load()
        for y in range(16):
            for x in range(16):
                r, g, b, a = px[x, y]
                px[x, y] = (r * cmap_color[0] // 255, g * cmap_color[1] // 255, b * cmap_color[2] // 255, a)
        return im
    grass_c = grass_map.getpixel((80, 120))
    fol_c = foliage_map.getpixel((80, 120))
    shown = []
    for name in blocks:
        im = tiles[name]
        if name in ("grass_block_top", "grass"):
            im = tinted(name, grass_c)
        if name == "oak_leaves":
            im = tinted(name, fol_c)
        if name == "grass_block_side":
            im = tiles[name].copy()
            im.alpha_composite(tinted("grass_block_side_overlay", grass_c))
        if name == "grass_block_side_overlay":
            continue
        big = Image.new("RGBA", (48, 48), (120, 140, 160, 255))
        for i in range(3):
            for j in range(3):
                big.alpha_composite(im, (i * 16, j * 16))
        shown.append(big.resize((144, 144), Image.NEAREST))
    preview_sheet(PREVIEW / "blocks.png", shown, 7, (160, 160))
    fixed_tint = {"spruce_leaves": (97, 153, 97), "birch_leaves": (128, 167, 85)}
    shown2 = []
    for name in blocks2.BATCH:
        im = tiles2[name]
        if name in fixed_tint:
            tiles[name] = im; im = tinted(name, fixed_tint[name])
        elif name == "vine":
            tiles[name] = im; im = tinted(name, fol_c)
        big = Image.new("RGBA", (48, 48), (120, 140, 160, 255))
        for i in range(3):
            for j in range(3):
                big.alpha_composite(im, (i * 16, j * 16))
        shown2.append(big.resize((144, 144), Image.NEAREST))
    preview_sheet(PREVIEW / "blocks2.png", shown2, 7, (160, 160))
    shown3 = []
    for name in blocks3.BATCH:
        im = tiles3[name]
        if name == "dark_oak_leaves":
            tiles[name] = im; im = tinted(name, fol_c)
        big = Image.new("RGBA", (48, 48), (120, 140, 160, 255))
        for i in range(3):
            for j in range(3):
                big.alpha_composite(im, (i * 16, j * 16))
        shown3.append(big.resize((144, 144), Image.NEAREST))
    preview_sheet(PREVIEW / "blocks3.png", shown3, 7, (160, 160))
    shown4 = []
    tiles["water_still"] = water
    for name in list(blocks4.BATCH) + ["water_still"]:
        im = tiles4.get(name, water)
        if name == "water_still":
            im = tinted(name, (63, 118, 228))  # the default river colour
        big = Image.new("RGBA", (48, 48), (120, 140, 160, 255))
        for i in range(3):
            for j in range(3):
                big.alpha_composite(im, (i * 16, j * 16))
        shown4.append(big.resize((144, 144), Image.NEAREST))
    preview_sheet(PREVIEW / "blocks4.png", shown4, 7, (160, 160))
    g["panorama"].resize((2048 * 3 // 4, 512 * 3 // 8)).save(PREVIEW / "gui_panorama.png")
    screens = Image.new("RGBA", (176 * 4 + 50, 260), (34, 32, 30, 255))
    for k, name in enumerate(("inventory", "crafting", "furnace", "chest")):
        im = g[name].crop((0, 0, 176, 222 if name == "chest" else 166))
        screens.alpha_composite(im, (10 + k * 186, 10))
    screens = screens.resize((screens.width * 2, screens.height * 2), Image.NEAREST)
    screens.save(PREVIEW / "gui_screens.png")
    w = g["widgets"].crop((0, 0, 200, 206))
    wbg = Image.new("RGBA", w.size, (90, 110, 130, 255)); wbg.alpha_composite(w)
    wbg.resize((600, 618), Image.NEAREST).save(PREVIEW / "gui_widgets.png")
    preview_sheet(PREVIEW / "items.png", [im.resize((96, 96), Image.NEAREST) for im in item_imgs.values()], 10, (112, 112))
    t = Image.new("RGBA", (256 * 3, 64 * 3 + 40), (34, 32, 30, 255))
    t.alpha_composite(title.resize((256 * 3, 64 * 3), Image.NEAREST), (0, 10))
    t.save(PREVIEW / "title.png")
    print(f"Drew {len(walkers)} walkers, {len(people)} characters, {len(blocks) + len(blocks2.BATCH) + len(blocks3.BATCH) + len(blocks4.BATCH) + 2} block textures, 2 colour maps, logo and icon.")


if __name__ == "__main__":
    main()
