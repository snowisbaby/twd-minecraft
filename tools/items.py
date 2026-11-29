"""Item textures (16x16): makeshift weapons and tools, scavenged food, supplies.
Called from tools/textures.py. Each entry also gets an in-game name (see NAMES)."""
import math, random
from PIL import Image
from textures import hexc, shade, mix, jitter, desat, clamp

STEEL = ("#4a4e52", "#6a6e72", "#8e9296", "#b4b8ba")
RUSTC = ("#4a2e1e", "#6a3e24", "#8a5230")
WOOD = ("#5a4030", "#7a5a40", "#9a7a56")


class Canvas:
    def __init__(self, seed):
        self.img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        self.px = self.img.load()
        self.rng = random.Random(seed)

    def dot(self, x, y, c, noise=0.06):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < 16 and 0 <= y < 16:
            col = hexc(c) if isinstance(c, str) else c
            self.px[x, y] = jitter(self.rng, col, noise) + (255,)

    def line(self, x0, y0, x1, y1, c, w=1, noise=0.06):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for k in range(n + 1):
            t = k / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for dx in range(w):
                for dy in range(w):
                    self.dot(x + dx - (w - 1) / 2, y + dy - (w - 1) / 2, c, noise)

    def rect(self, x0, y0, x1, y1, c, noise=0.06):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.dot(x, y, c, noise)

    def ellipse(self, cx, cy, rx, ry, c, noise=0.06):
        for y in range(16):
            for x in range(16):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.dot(x, y, c, noise)

    def spots(self, n, c, where=None):
        filled = [(x, y) for y in range(16) for x in range(16) if self.px[x, y][3]]
        for _ in range(n):
            if filled:
                x, y = self.rng.choice(filled)
                self.dot(x, y, c, 0.1)

    def outline(self, f=0.62):
        """Darken edge pixels, the way item sprites read at a glance."""
        src = self.img.copy().load()
        for y in range(16):
            for x in range(16):
                if not src[x, y][3]:
                    continue
                edge = any(not (0 <= x + dx < 16 and 0 <= y + dy < 16) or not src[x + dx, y + dy][3]
                           for dx, dy in ((1, 0), (0, 1)))  # shadow on the lower-right edge only
                if edge:
                    self.px[x, y] = shade(src[x, y][:3], f) + (255,)


def blade(cv, x0, y0, x1, y1, w, steel=STEEL, rust=0.15):
    cv.line(x0, y0, x1, y1, steel[1], w)
    cv.line(x0 - 0.5, y0 - 0.5, x1 - 0.5, y1 - 0.5, steel[3], 1)  # the edge catches the light
    filled = [(x, y) for y in range(16) for x in range(16) if cv.px[x, y][3]]
    for (x, y) in filled:
        if cv.rng.random() < rust:
            cv.dot(x, y, cv.rng.choice(RUSTC), 0.1)


# ---------- weapons and tools ----------

def bat(cv):
    cv.line(2, 13, 6, 9, "#2a2624", 1)  # taped handle
    cv.line(6, 9, 9, 6, "#a8845a", 2)
    cv.line(9, 6, 13, 2, "#b8905e", 3)
    cv.line(9.5, 5.5, 12.5, 2.5, "#d0aa76", 1)  # highlight along the barrel
    cv.dot(1, 14, "#5a4030"); cv.dot(2, 14, "#5a4030")  # knob
    cv.spots(4, "#5a2a20")


def pipe(cv):
    cv.line(2, 13, 12, 3, "#6a6a66", 2)
    cv.line(11, 2, 14, 5, "#5a5a56", 2)  # an elbow fitting at the end
    cv.line(2.5, 12.5, 11.5, 3.5, "#9a9a94", 1)
    cv.spots(6, RUSTC[1])


def machete(cv):
    cv.line(2, 13, 5, 10, "#3a2a20", 2)
    cv.dot(5, 11, "#8a8a80"); cv.dot(6, 10, "#8a8a80")
    blade(cv, 6, 9, 13, 2, 2)
    cv.line(7, 10, 14, 3, STEEL[1], 1)  # broad back of the blade
    cv.dot(14, 1, STEEL[2])


def knife(cv):
    cv.line(3, 12, 6, 9, "#2a2a2a", 2)
    cv.dot(4, 12, "#8a8a80")
    blade(cv, 7, 8, 11, 4, 2, rust=0.05)
    cv.dot(12, 3, STEEL[3])


def spear(cv):
    cv.line(1, 14, 12, 3, RUSTC[2], 1)
    cv.line(1.5, 14, 12.5, 3, "#6a5a4a", 1)
    cv.line(2, 13, 5, 10, "#4a5a3a", 2)  # tape grip
    cv.line(12, 3, 14, 1, STEEL[2], 2)
    cv.dot(15, 0, STEEL[3])
    cv.dot(11, 4, "#b8b0a0"); cv.dot(12, 4, "#b8b0a0")  # wire lashing


def axe(cv, head, kind):
    cv.line(3, 14, 11, 4, WOOD[1], 2)
    if kind == "fire":
        cv.rect(9, 1, 12, 5, head)
        cv.line(12, 2, 15, 1, head, 1)
        cv.line(8, 1, 8, 5, STEEL[3], 1)  # the edge
        cv.line(13, 4, 15, 6, STEEL[1], 1)  # the pick
    elif kind == "hatchet":
        cv.rect(9, 2, 12, 5, head)
        cv.line(8, 2, 8, 6, STEEL[3], 1)
    else:  # a rock lashed to a stick
        cv.ellipse(10.5, 4, 2.6, 2.2, head)
        cv.line(9, 6, 12, 3, "#a89a7a", 1)


def pickaxe(cv):
    cv.line(3, 14, 11, 5, WOOD[1], 2)
    pts = [(3, 4), (5, 3), (8, 2), (11, 2), (13, 3), (14, 5), (14, 8)]
    for (a, b) in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], STEEL[1], 2)
    cv.spots(4, RUSTC[1])


def shovel(cv):
    cv.line(2, 14, 9, 7, WOOD[1], 2)
    cv.line(1, 14, 3, 15, "#3a3a3a", 1)  # D-grip
    for k in range(5):
        cv.line(9 + k * 0.5, 5 - k * 0.2, 13 - k * 0.2, 9 - k * 0.5, STEEL[1], 2)
    cv.line(10, 3, 14, 7, STEEL[0], 1)
    cv.spots(5, RUSTC[1])


def bow(cv, pull):
    """Limbs from top-left to bottom-right, string pulled toward bottom-left as it draws."""
    pts = [(1 + 12 * math.sin(math.radians(a)), 14 - 12 * math.cos(math.radians(a))) for a in range(0, 91, 10)]
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        cv.line(a[0], a[1], b[0], b[1], WOOD[2] if 2 < k < 6 else WOOD[1], 2)
    cv.line(pts[4][0], pts[4][1], pts[5][0], pts[5][1], "#2a2624", 2)  # grip
    mid = (7 - pull * 1.6, 8 + pull * 1.6)
    cv.line(1, 2, mid[0], mid[1], "#c8c2b0", 1, 0.02)
    cv.line(mid[0], mid[1], 13, 14, "#c8c2b0", 1, 0.02)
    if pull:
        bolt(cv, mid[0], mid[1], 4 - pull * 0.2)


def bolt(cv, sx=2, sy=13, length=11):
    ex, ey = sx + length * 0.72, sy - length * 0.72
    cv.line(sx, sy, ex, ey, "#2a2a2a", 1)
    cv.dot(ex + 0.7, ey - 0.7, STEEL[3]); cv.dot(ex, ey - 1, STEEL[2]); cv.dot(ex + 1, ey, STEEL[2])
    cv.dot(sx, sy - 1, "#7a8a5a"); cv.dot(sx + 1, sy, "#7a8a5a"); cv.dot(sx + 1, sy - 1, "#6a7a4a")


def crossbow(cv, state):
    cv.line(2, 13, 10, 5, WOOD[1], 2)  # stock
    cv.line(1, 14, 4, 11, "#2a2826", 3)
    cv.dot(5, 11, "#8a8a80")  # trigger
    # prod across the front end
    cv.line(7, 1, 14, 8, "#3e4a34", 2)
    cv.line(7, 1, 14, 8, "#5a6a46", 1)
    draw = {"standby": 0, "p0": 1.5, "p1": 3, "p2": 4.5, "arrow": 4.5}[state]
    hx, hy = 10.5 - draw * 0.7, 4.5 + draw * 0.7
    cv.line(7, 1, hx, hy, "#c8c2b0", 1, 0.02)
    cv.line(14, 8, hx, hy, "#c8c2b0", 1, 0.02)
    if state == "arrow":
        cv.line(hx, hy, 12, 3, "#1e1e1e", 1)
        cv.dot(13, 2, STEEL[3])


# ---------- food ----------

def bread(cv):
    cv.ellipse(8, 9, 6, 3.5, "#9a7a4a")
    cv.line(4, 7, 12, 7, "#b8955a", 1)
    for x in (5, 8, 11):
        cv.dot(x, 8, "#7a5a36")
    cv.spots(5, "#6a7a5a")  # mould


def apple(cv):
    cv.ellipse(8, 9.5, 5, 4.6, "#8a3a2c")
    cv.dot(6, 7, "#b8705a"); cv.dot(6, 8, "#a8604a")
    cv.ellipse(10.5, 11, 1.6, 1.4, "#5a3a2a")  # bruise
    cv.line(8, 5, 9, 3, "#4a3a2a", 1)
    cv.dot(10, 4, "#5a6a3a")


def jerky(cv):
    for k, y in enumerate((4, 8, 12)):
        cv.line(3 + k, y, 13 - k, y - 2, "#5a2e22", 2)
        cv.dot(6 + k, y - 1, "#7a4a36")


def raw_meat(cv):
    cv.ellipse(8, 8.5, 5.5, 4.5, "#8a3a36")
    cv.line(5, 7, 11, 10, "#c8a8a0", 1)
    cv.spots(4, "#6a2a26")


def can(cv, label, lid=True):
    cv.rect(4, 3, 11, 13, "#8a8e90")
    cv.rect(4, 6, 11, 10, label)
    cv.line(4, 6, 11, 6, shade(hexc(label), 1.2), 1)
    if lid:
        cv.line(4, 3, 11, 3, "#b4b8ba", 1)
    else:
        cv.line(5, 2, 10, 2, "#b4b8ba", 1)  # the lid peeled back
        cv.dot(11, 1, "#b4b8ba")
    cv.dot(9, 12, "#5a5e60")  # a dent
    cv.spots(3, RUSTC[1])


def crackers(cv):
    cv.rect(3, 4, 12, 12, "#c8a86a")
    for y in (6, 9):
        for x in (5, 8, 11):
            cv.dot(x, y, "#9a7a46")
    cv.line(9, 4, 12, 7, (0, 0, 0), 1)  # a broken corner
    for y in range(16):
        for x in range(16):
            if cv.px[x, y][:3] == (0, 0, 0):
                cv.px[x, y] = (0, 0, 0, 0)


def carrot(cv):
    cv.line(4, 12, 11, 5, "#a8642a", 2)
    cv.line(5, 13, 6, 12, "#a8642a", 1)
    cv.line(11, 5, 14, 2, "#5a6a3a", 1); cv.line(11, 4, 12, 1, "#4a5a2e", 1)
    cv.spots(3, "#6a4a2a")


def potato(cv, baked=False):
    cv.ellipse(8, 9, 5, 4, "#9a7a4a" if not baked else "#8a6034")
    cv.spots(5, "#6a5030")
    if baked:
        cv.line(6, 8, 10, 8, "#d8c08a", 1)


def flesh(cv):
    for k in range(4):
        cv.line(4 + k, 4 + k * 2, 12 - k, 6 + k * 2, "#6a5a3a" if k % 2 else "#7a4a3a", 2)
    cv.spots(6, "#4a5a3a")
    cv.spots(3, "#c8b898")


def bone(cv):
    cv.line(4, 12, 12, 4, "#d0c8b0", 2)
    for (x, y) in ((3, 12), (4, 13), (12, 3), (13, 4)):
        cv.ellipse(x, y, 1.3, 1.3, "#e0d8c0")


def tin_bowl(cv):
    can(cv, "#8a8e90", lid=False)


# ---------- supplies ----------

def first_aid(cv, trauma=False):
    cv.rect(2, 5, 13, 13, "#c8c2b4" if not trauma else "#3a3e3a")
    cv.rect(6, 3, 9, 4, "#5a5a56")  # handle
    cv.rect(7, 6, 8, 12, "#a82a22")
    cv.rect(5, 8, 10, 9, "#a82a22")
    cv.spots(4, "#7a6a50")


def journal(cv):
    cv.rect(3, 2, 12, 14, "#5a3e2a")
    cv.line(3, 2, 3, 14, "#3a281a", 1)
    cv.line(12, 3, 13, 3, "#d8d0b8", 1); cv.line(12, 13, 13, 13, "#d8d0b8", 1)
    cv.line(4, 8, 12, 8, "#2a2018", 1)  # strap
    cv.dot(9, 5, "#a89a6a")


def lighter(cv):
    cv.rect(5, 6, 10, 13, "#9a9a92")
    cv.rect(5, 3, 10, 5, "#b4b4ac")
    cv.line(5, 6, 10, 6, "#5a5a56", 1)
    cv.dot(8, 2, "#e8a040"); cv.dot(8, 1, "#f0d070"); cv.dot(9, 2, "#c87030")


def moonshine(cv):
    cv.rect(5, 6, 10, 13, "#a88a4a")
    cv.rect(6, 3, 9, 5, "#8a9a8a")
    cv.rect(6, 2, 9, 2, "#5a3a2a")
    cv.rect(5, 8, 10, 10, "#d8d0b8")  # paper label
    cv.dot(7, 9, "#3a3a3a"); cv.dot(8, 9, "#3a3a3a")


def bottle(cv):
    cv.rect(5, 7, 10, 13, "#7a8a86")
    cv.rect(6, 3, 9, 6, "#7a8a86")
    cv.line(6, 8, 6, 12, "#b4c4c0", 1)
    cv.spots(4, "#5a5040")
    for y in range(16):  # glass is see-through
        for x in range(16):
            r, g, b, a = cv.px[x, y]
            if a:
                cv.px[x, y] = (r, g, b, 190)


def scrap_metal(cv):
    for k in range(4):
        cv.line(3, 5 + k * 2, 13, 3 + k * 2 + (k % 2), STEEL[1 + k % 2], 1)
    cv.line(3, 5, 3, 11, STEEL[0], 1)
    cv.spots(6, RUSTC[1])


def nuts_bolts(cv):
    for (x, y) in ((5, 6), (10, 5), (7, 10), (11, 11)):
        cv.ellipse(x, y, 1.6, 1.6, STEEL[2])
        cv.dot(x, y, STEEL[0])
    cv.line(3, 12, 6, 13, STEEL[1], 1)


def twine(cv):
    cv.ellipse(8, 8, 5, 5, "#a8946a")
    cv.ellipse(8, 8, 2, 2, "#6a5a3e")
    for k in range(4):
        cv.line(4, 5 + k * 2, 12, 6 + k * 2, "#8a7a56", 1)
    cv.line(12, 11, 15, 14, "#a8946a", 1)


def leather(cv):
    cv.ellipse(7, 8, 5, 4, "#6a4a32")
    cv.ellipse(11, 11, 3, 2, "#5a3e2a")
    cv.spots(4, "#4a3222")


def bucket(cv, water=False):
    for y in range(5, 14):
        w = 5 - (y - 5) // 4
        cv.line(8 - w, y, 7 + w, y, STEEL[1] if y % 3 else STEEL[2], 1)
    cv.line(3, 5, 12, 5, STEEL[3], 1)
    for a in range(0, 181, 15):  # handle
        r = math.radians(a)
        cv.dot(7.5 + 4.5 * math.cos(r), 5 - 3.5 * math.sin(r), STEEL[0], 0)
    if water:
        cv.line(4, 6, 11, 6, "#3a4a4a", 1)
    cv.spots(5, RUSTC[1])


def stick(cv):
    cv.line(4, 13, 12, 3, WOOD[1], 1)
    cv.line(4.5, 13, 12.5, 3, WOOD[0], 1)
    cv.dot(9, 6, WOOD[2]); cv.dot(10, 7, WOOD[0])


ITEMS = {
    # name: (draw, seed, in-game name)
    "wooden_sword": (bat, 1, "Baseball Bat"),
    "stone_sword": (pipe, 2, "Lead Pipe"),
    "iron_sword": (machete, 3, "Machete"),
    "golden_sword": (knife, 4, "Kitchen Knife"),
    "diamond_sword": (spear, 5, "Rebar Spear"),
    "wooden_axe": (lambda c: axe(c, "#6a6a62", "rock"), 6, "Stone Axe"),
    "stone_axe": (lambda c: axe(c, STEEL[1], "hatchet"), 7, "Hatchet"),
    "iron_axe": (lambda c: axe(c, "#8a2a22", "fire"), 8, "Fire Axe"),
    "iron_pickaxe": (pickaxe, 9, "Pickaxe"),
    "iron_shovel": (shovel, 10, "Entrenching Shovel"),
    "bow": (lambda c: bow(c, 0), 11, "Hunting Bow"),
    "bow_pulling_0": (lambda c: bow(c, 1), 11, None),
    "bow_pulling_1": (lambda c: bow(c, 2), 11, None),
    "bow_pulling_2": (lambda c: bow(c, 3), 11, None),
    "arrow": (bolt, 12, "Bolt"),
    "crossbow_standby": (lambda c: crossbow(c, "standby"), 13, None),
    "crossbow_pulling_0": (lambda c: crossbow(c, "p0"), 13, None),
    "crossbow_pulling_1": (lambda c: crossbow(c, "p1"), 13, None),
    "crossbow_pulling_2": (lambda c: crossbow(c, "p2"), 13, None),
    "crossbow_arrow": (lambda c: crossbow(c, "arrow"), 13, None),
    "bread": (bread, 20, "Stale Bread"),
    "apple": (apple, 21, "Bruised Apple"),
    "cooked_beef": (jerky, 22, "Jerky"),
    "beef": (raw_meat, 23, "Raw Meat"),
    "mushroom_stew": (lambda c: can(c, "#8a3a2a"), 24, "Canned Soup"),
    "beetroot_soup": (lambda c: can(c, "#4a5a7a"), 25, "Canned Beans"),
    "rabbit_stew": (lambda c: can(c, "#5a6a3a"), 26, "Canned Stew"),
    "bowl": (tin_bowl, 27, "Empty Tin"),
    "cookie": (crackers, 28, "Crackers"),
    "carrot": (carrot, 29, "Carrot"),
    "potato": (potato, 30, "Potato"),
    "baked_potato": (lambda c: potato(c, True), 31, "Baked Potato"),
    "rotten_flesh": (flesh, 32, "Walker Flesh"),
    "bone": (bone, 33, "Bone"),
    "golden_apple": (first_aid, 40, "First Aid Kit"),
    "book": (journal, 41, "Journal"),
    "flint_and_steel": (lighter, 42, "Lighter"),
    "experience_bottle": (moonshine, 43, "Moonshine"),
    "glass_bottle": (bottle, 44, "Empty Bottle"),
    "iron_ingot": (scrap_metal, 45, "Scrap Metal"),
    "iron_nugget": (nuts_bolts, 46, "Nuts and Bolts"),
    "string": (twine, 47, "Twine"),
    "leather": (leather, 48, "Leather Scraps"),
    "bucket": (bucket, 49, "Bucket"),
    "water_bucket": (lambda c: bucket(c, True), 50, "Bucket of Water"),
    "stick": (stick, 51, "Stick"),
}

EXTRA_NAMES = {
    "item.minecraft.enchanted_golden_apple": "Trauma Kit",
    "item.minecraft.crossbow": "Crossbow",
}


def draw_all(rp_root):
    out = rp_root / "textures" / "item"
    out.mkdir(parents=True, exist_ok=True)
    images, names = {}, dict(EXTRA_NAMES)
    for name, (fn, seed, label) in ITEMS.items():
        cv = Canvas(500 + seed)
        fn(cv)
        cv.outline()
        cv.img.save(out / f"{name}.png")
        images[name] = cv.img
        if label:
            names[f"item.minecraft.{name}"] = label
    return images, names
