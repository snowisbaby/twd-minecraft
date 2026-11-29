"""GUI textures for Minecraft 1.20.1 (the last version that uses widgets.png and whole-screen container textures).

- title panorama (6 cube faces) and the menu background tile
- widgets.png: hotbar, selected slot, buttons, language and lock buttons
- inventory, chest (generic_54), crafting table and furnace screens, drawn around the game's own slot positions
  (from the 1.20.1 menu classes) so every slot lines up

The game draws screen titles in dark grey, so the screens stay light: stained cardboard with recessed slots.
Called from tools/textures.py."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
from textures import hexc, shade, mix, jitter, clamp, fbm

GUI = "textures/gui"


# ---------- panorama ----------

def sky_color(v):
    """v: 0 at the zenith, 1 at the horizon."""
    stops = [(0.0, hexc("#2a2e34")), (0.55, hexc("#4e5258")), (0.85, hexc("#8a7c66")), (1.0, hexc("#a88e6a"))]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if v <= b:
            return mix(ca, cb, (v - a) / (b - a))
    return stops[-1][1]


def treeline(width, rng, base, amp, roughness):
    """Periodic heights across the full 360 degrees, so the panorama wraps without a seam."""
    harmonics = [(k, rng.uniform(0, 2 * math.pi), amp / (k ** 0.7)) for k in range(3, 40, 2)]
    out = []
    for x in range(width):
        t = 2 * math.pi * x / width
        h = base + sum(a * math.sin(k * t + p) for k, p, a in harmonics) * 0.25
        h += rng.uniform(0, roughness)  # spiky pine tops
        out.append(h)
    return out


def panorama(rp_root, seed=900, size=512):
    rng = random.Random(seed)
    W = size * 4
    strip = Image.new("RGB", (W, size))
    px = strip.load()
    horizon = size // 2
    for y in range(size):
        c = sky_color(min(1.0, y / horizon)) if y < horizon else mix(hexc("#2e2e26"), hexc("#121210"), min(1, (y - horizon) / 160))
        for x in range(W):
            px[x, y] = c
    d = ImageDraw.Draw(strip)
    # clouds: soft bands
    cl = Image.new("L", (W, size), 0)
    cpx = cl.load()
    nz_rng = random.Random(seed + 1)
    for y in range(0, horizon - 30):
        for x in range(0, W, 2):
            v = 0.5 + 0.5 * math.sin(x * 0.006 + math.sin(y * 0.03) * 2 + nz_rng.random() * 0.3)
            cpx[x, y] = cpx[min(W - 1, x + 1), y] = int(70 * v * (y / horizon))
    cl = cl.filter(ImageFilter.GaussianBlur(6))
    strip = Image.composite(Image.new("RGB", (W, size), hexc("#6a6660")), strip, cl)
    d = ImageDraw.Draw(strip)
    # far ridge, then a ruined skyline on one side, then the near treeline
    far = treeline(W, rng, 34, 40, 4)
    for x in range(W):
        d.line([(x, horizon - far[x]), (x, horizon + 4)], fill=mix(sky_color(0.95), hexc("#3a3a3a"), 0.35))
    city_x0 = int(W * 0.58)
    bx = city_x0
    while bx < city_x0 + int(W * 0.16):
        bw = rng.randint(14, 34)
        bh = rng.randint(40, 120)
        col = mix(sky_color(0.9), hexc("#262626"), 0.74)
        d.rectangle([bx, horizon - bh, bx + bw, horizon + 4], fill=col)
        if rng.random() < 0.5:  # broken tops
            d.polygon([(bx, horizon - bh), (bx + bw // 2, horizon - bh - rng.randint(4, 14)), (bx + bw, horizon - bh)],
                      fill=col)
        for wy in range(horizon - bh + 6, horizon - 4, 8):  # dark windows, one lit
            for wx in range(bx + 3, bx + bw - 3, 6):
                if rng.random() < 0.7:
                    d.rectangle([wx, wy, wx + 2, wy + 3], fill=shade(col, 0.7))
                elif rng.random() < 0.03:
                    d.rectangle([wx, wy, wx + 2, wy + 3], fill=hexc("#c89a4a"))
        bx += bw + rng.randint(1, 6)
    # a water tower
    tx = city_x0 - 40
    tcol = mix(sky_color(0.9), hexc("#262626"), 0.78)
    d.ellipse([tx - 14, horizon - 92, tx + 14, horizon - 68], fill=tcol)
    for lx in (-10, 10):
        d.line([(tx + lx, horizon - 70), (tx + lx * 1.4, horizon)], fill=tcol, width=2)
    near = treeline(W, rng, 30, 40, 22)
    for x in range(W):
        if city_x0 - 60 < x < city_x0 + int(W * 0.16) + 20:
            near[x] = min(near[x], 8 + rng.uniform(0, 6))  # a clearing in front of the town
        d.line([(x, horizon - near[x]), (x, horizon + 6)], fill=hexc("#1a1a18"))
    # fog over the horizon
    fog = Image.new("L", (W, size), 0)
    fd = ImageDraw.Draw(fog)
    for k in range(40):
        y = horizon - 30 + k
        fd.line([(0, y), (W, y)], fill=int(60 * math.sin(math.pi * k / 40)))
    strip = Image.composite(Image.new("RGB", (W, size), hexc("#7a7468")), strip, fog.filter(ImageFilter.GaussianBlur(3)))
    # crows
    d = ImageDraw.Draw(strip)
    for _ in range(9):
        cx, cy = rng.randrange(W), rng.randrange(horizon // 3, horizon - 60)
        d.line([(cx - 3, cy - 2), (cx, cy), (cx + 3, cy - 2)], fill=hexc("#1a1a1a"), width=1)
    out = rp_root / GUI / "title" / "background"
    out.mkdir(parents=True, exist_ok=True)
    for i in range(4):
        strip.crop((i * size, 0, (i + 1) * size, size)).save(out / f"panorama_{i}.png")
    top = Image.new("RGB", (size, size))
    tp = top.load()
    for y in range(size):
        for x in range(size):
            r = math.hypot(x - size / 2, y - size / 2) / (size / 2)
            tp[x, y] = sky_color(min(1.0, r * 0.55))
    top.save(out / "panorama_4.png")
    Image.new("RGB", (size, size), hexc("#1a1a18")).save(out / "panorama_5.png")
    return strip


def menu_background(rp_root, seed=901):
    rng = random.Random(seed)
    img = Image.new("RGB", (16, 16))
    px = img.load()
    nz = fbm(16, 16, rng, (4, 2), (0.6, 0.4))
    for y in range(16):
        for x in range(16):
            c = shade(hexc("#5a5246"), 0.8 + 0.3 * nz[y][x] + rng.uniform(-0.05, 0.05))
            if y % 8 == 7:
                c = shade(c, 0.7)  # floorboards
            px[x, y] = c
    img.save(rp_root / GUI / "options_background.png")
    return img


# ---------- shared drawing ----------

CARD = hexc("#b4a688")


def card(img, box, rng, stains=6):
    """A stained cardboard panel with a dark edge."""
    x0, y0, x1, y1 = box
    px = img.load()
    nz = fbm(64, 64, rng, (16, 8, 4), (0.5, 0.3, 0.2))
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = nz[(y - y0) % 64][(x - x0) % 64]
            c = shade(CARD, 0.9 + 0.14 * v + rng.uniform(-0.02, 0.02))
            if (y - y0) % 3 == 0 and rng.random() < 0.3:
                c = shade(c, 0.96)  # corrugation lines
            px[x, y] = c + (255,)
    for _ in range(stains):  # water rings and coffee stains
        cx, cy, r = rng.randrange(x0 + 10, x1 - 10), rng.randrange(y0 + 10, y1 - 10), rng.randint(5, 12)
        for a in range(0, 360, 4):
            for dr in (0, 1):
                x = int(cx + (r + dr) * math.cos(math.radians(a)))
                y = int(cy + (r + dr) * math.sin(math.radians(a)))
                if x0 < x < x1 - 1 and y0 < y < y1 - 1 and rng.random() < 0.7:
                    px[x, y] = shade(px[x, y][:3], 0.88) + (255,)
    for x in range(x0, x1):  # edges: dark outline, light inner bevel
        px[x, y0] = px[x, y1 - 1] = (40, 34, 26, 255)
        px[x, y0 + 1] = shade(CARD, 1.12) + (255,)
        px[x, y1 - 2] = shade(CARD, 0.7) + (255,)
    for y in range(y0, y1):
        px[x0, y] = px[x1 - 1, y] = (40, 34, 26, 255)
        px[x0 + 1, y] = shade(CARD, 1.12) + (255,)
        px[x1 - 2, y] = shade(CARD, 0.7) + (255,)
    # tape on two corners
    for (tx, ty) in ((x0 + 2, y0 + 2), (x1 - 14, y1 - 8)):
        for y in range(ty, ty + 5):
            for x in range(tx, tx + 12):
                if x0 < x < x1 - 1 and y0 < y < y1 - 1:
                    px[x, y] = mix(px[x, y][:3], hexc("#d8ccaa"), 0.6) + (255,)


def slot(img, x, y, big=False):
    """x, y: where the game draws the item (16x16); the slot frame is 18x18 around it (26x26 for big)."""
    px = img.load()
    p = 5 if big else 1
    x0, y0, s = x - p, y - p, 16 + 2 * p
    for j in range(s):
        for i in range(s):
            if i == 0 or j == 0:
                c = (58, 50, 40)
            elif i == s - 1 or j == s - 1:
                c = (214, 204, 182)
            else:
                c = (110, 100, 84)
            px[x0 + i, y0 + j] = c + (255,)


def save(img, rp_root, name):
    p = rp_root / GUI / name
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p)


def player_slots(img, top):
    for r in range(3):
        for c in range(9):
            slot(img, 8 + c * 18, top + r * 18)
    for c in range(9):
        slot(img, 8 + c * 18, top + 58)


# ---------- screens ----------

def inventory(rp_root, rng):
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    card(img, (0, 0, 176, 166), rng)
    for i in range(4):
        slot(img, 8, 8 + i * 18)  # armour
    slot(img, 77, 62)  # offhand
    for r in range(2):
        for c in range(2):
            slot(img, 98 + c * 18, 18 + r * 18)
    slot(img, 154, 28)
    arrow(img, 135, 29)
    px = img.load()
    for y in range(7, 79):  # the player preview window
        for x in range(25, 77):
            edge = x in (25, 76) or y in (7, 78)
            px[x, y] = ((30, 28, 24) if edge else (16, 16, 14)) + (255,)
    player_slots(img, 84)
    # status effect backgrounds used by the inventory screen (120x32 and 32x32 at the bottom of the texture)
    card(img, (0, 166, 120, 198), random.Random(5), 0)
    card(img, (141, 166, 165, 190), random.Random(6), 0)
    save(img, rp_root, "container/inventory.png")
    return img


def arrow(img, x, y, length=16, color=(70, 62, 50)):
    px = img.load()
    for i in range(length - 4):
        for j in (-1, 0, 1):
            px[x + i, y + 8 + j] = color + (255,)
    for k in range(5):
        for j in range(-k, k + 1):
            px[x + length - 5 + (4 - k), y + 8 + j] = color + (255,)


def chest(rp_root, rng, rows=6):
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    top_h = rows * 18 + 17
    card(img, (0, 0, 176, top_h), rng)
    for r in range(rows):
        for c in range(9):
            slot(img, 8 + c * 18, 18 + r * 18)
    # the bottom half (player inventory) lives at v=126 in the texture, 96 tall
    bottom = Image.new("RGBA", (176, 96), (0, 0, 0, 0))
    card(bottom, (0, 0, 176, 96), random.Random(7), 3)
    player_slots(bottom, 14)
    # the game draws these two parts touching, so drop the bottom card's top edge
    bpx = bottom.load()
    for x in range(1, 175):
        bpx[x, 0] = bpx[x, 2]
        bpx[x, 1] = bpx[x, 3]
    img.alpha_composite(bottom, (0, 126))
    px = img.load()
    for x in range(1, 175):  # likewise the top part's bottom edge
        for y in (top_h - 1, top_h - 2):
            px[x, y] = px[x, y - 3]
    save(img, rp_root, "container/generic_54.png")
    return img


def crafting(rp_root, rng):
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    card(img, (0, 0, 176, 166), rng)
    for r in range(3):
        for c in range(3):
            slot(img, 30 + c * 18, 17 + r * 18)
    slot(img, 124, 35, big=True)
    arrow(img, 90, 35, 22)
    player_slots(img, 84)
    save(img, rp_root, "container/crafting_table.png")
    return img


def furnace(rp_root, rng):
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    card(img, (0, 0, 176, 166), rng)
    slot(img, 56, 17)
    slot(img, 56, 53)
    slot(img, 116, 35, big=True)
    arrow(img, 79, 34, 24)
    px = img.load()
    # empty flame outline where the burn indicator goes (14x14 at 56,36)
    flame = [(6, 0), (7, 1), (5, 2), (8, 3), (4, 5), (9, 6), (3, 8), (10, 9), (3, 11), (10, 12), (4, 13), (9, 13)]
    for (fx, fy) in flame:
        px[57 + fx, 36 + fy] = (90, 80, 64, 255)
    # the lit flame and the filled arrow, which the game copies over the background
    for y in range(14):
        for x in range(14):
            w = (y + 1) * 0.45
            if abs(x - 6.5) <= w and y > 1:
                px[176 + x, y] = mix(hexc("#e8a040"), hexc("#a83a1a"), y / 14) + (255,)
    for y in range(17):
        for x in range(24):
            if (x < 19 and 6 <= y <= 10) or (x >= 19 and abs(y - 8) <= 23 - x):
                px[176 + x, 14 + y] = hexc("#d8cca8") + (255,)
    player_slots(img, 84)
    save(img, rp_root, "container/furnace.png")
    return img


# ---------- widgets ----------

def button(img, x, y, w, h, state, rng):
    px = img.load()
    base = {"disabled": hexc("#3a3632"), "normal": hexc("#6a5e4c"), "hover": hexc("#8a7656")}[state]
    for j in range(h):
        for i in range(w):
            c = shade(base, 0.95 + rng.uniform(-0.05, 0.05) + (0.05 if j < h // 2 else -0.03))
            if i % 40 == 39:
                c = shade(c, 0.8)  # plank joints
            if j == 0 or i == 0:
                c = shade(base, 1.3 if state != "disabled" else 1.1)
            if j == h - 1 or i == w - 1:
                c = (20, 18, 16)
            if j == h - 2 and 0 < i < w - 1:
                c = shade(base, 0.6)
            px[x + i, y + j] = c + (255,)
    for (nx, ny) in ((x + 3, y + 3), (x + w - 4, y + 3), (x + 3, y + h - 4), (x + w - 4, y + h - 4)):
        px[nx, ny] = (40, 38, 36, 255)  # nails
    if state == "hover":
        for i in range(w):
            px[x + i, y] = px[x + i, y + h - 1] = hexc("#c8a86a") + (255,)
        for j in range(h):
            px[x, y + j] = px[x + w - 1, y + j] = hexc("#c8a86a") + (255,)


def globe(img, x, y, rng, hover=False):
    button(img, x, y, 20, 20, "hover" if hover else "normal", rng)
    d = ImageDraw.Draw(img)
    c = (214, 204, 182, 255)
    d.ellipse([x + 4, y + 4, x + 15, y + 15], outline=c)
    d.line([(x + 4, y + 9), (x + 15, y + 9)], fill=c)
    d.line([(x + 9, y + 4), (x + 9, y + 15)], fill=c)


def padlock(img, x, y, rng, locked, hover=False, disabled=False):
    button(img, x, y, 20, 20, "disabled" if disabled else ("hover" if hover else "normal"), rng)
    d = ImageDraw.Draw(img)
    c = (214, 204, 182, 255)
    d.rectangle([x + 6, y + 9, x + 13, y + 15], fill=c)
    if locked:
        d.arc([x + 6, y + 3, x + 13, y + 12], 180, 360, fill=c)
    else:
        d.arc([x + 9, y + 2, x + 16, y + 11], 180, 360, fill=c)


def widgets(rp_root, rng):
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    px = img.load()
    # hotbar 182x22: nine 20px cells with a 1px border
    for y in range(22):
        for x in range(182):
            inner = 1 <= x <= 180 and 1 <= y <= 20
            cell = (x - 1) % 20 in (0, 19) or y in (1, 20)
            if not inner:
                c = (24, 22, 20)
            elif cell:
                c = (78, 70, 58)
            else:
                c = shade((44, 40, 34), 1 + rng.uniform(-0.05, 0.05))
            px[x, y] = c + (180,) if inner and not cell else c + (230,)
    # selected slot 24x24
    for y in range(24):
        for x in range(24):
            if x in (0, 23) or y in (0, 23):
                px[x, 22 + y] = (20, 18, 16, 255)
            elif x in (1, 22) or y in (1, 22):
                px[x, 22 + y] = hexc("#d8b868") + (255,)
    # offhand slot frames (29x24 at 24,22 and 53,22)
    for ox in (24, 53):
        for y in range(24):
            for x in range(22 if ox == 24 else 29):
                xx = x + (7 if ox == 53 else 0)
                if xx >= 29:
                    continue
                edge = x in (0, 21) or y in (1, 22)
                if 1 <= y <= 22:
                    px[ox + xx, 22 + y] = ((24, 22, 20) if edge else (44, 40, 34)) + (230 if edge else 180,)
    button(img, 0, 46, 200, 20, "disabled", rng)
    button(img, 0, 66, 200, 20, "normal", rng)
    button(img, 0, 86, 200, 20, "hover", rng)
    globe(img, 0, 106, rng)
    globe(img, 0, 126, rng, True)
    for k, locked in enumerate((True, False)):  # lock buttons: normal, hover, disabled
        padlock(img, k * 20, 146, rng, locked)
        padlock(img, k * 20, 166, rng, locked, hover=True)
        padlock(img, k * 20, 186, rng, locked, disabled=True)
    save(img, rp_root, "widgets.png")
    return img


def draw_all(rp_root):
    rng = random.Random(950)
    out = {
        "panorama": panorama(rp_root),
        "menu_background": menu_background(rp_root),
        "widgets": widgets(rp_root, rng),
        "inventory": inventory(rp_root, random.Random(951)),
        "chest": chest(rp_root, random.Random(952)),
        "crafting": crafting(rp_root, random.Random(953)),
        "furnace": furnace(rp_root, random.Random(954)),
    }
    return out
