"""Builds the Season 1 map datapack and its preview sketch.

    python3 tools/mapgen/build_map.py

Writes build/datapack/twd_map/, dist/twd_map_datapack.zip and docs/maps/season1.png.
"""
import json
import shutil
import sys
import time
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from core import write_datapack, base_id  # noqa: E402
import season1 as S1  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build" / "datapack" / "twd_map"
DIST = ROOT / "dist"
DOCS = ROOT / "docs" / "maps"
NS = "twd_map"
PACK_FORMAT = 15

# ---------- preview ----------

DYE = {"white": (233, 236, 236), "light_gray": (142, 142, 134), "gray": (62, 68, 71), "black": (25, 25, 29),
       "red": (160, 39, 34), "orange": (240, 118, 19), "yellow": (248, 197, 39), "lime": (112, 185, 25),
       "green": (84, 109, 27), "cyan": (21, 137, 145), "light_blue": (58, 175, 217), "blue": (53, 57, 157),
       "brown": (114, 71, 40), "pink": (237, 141, 172), "purple": (121, 42, 172), "magenta": (189, 68, 179)}
SURF = {"grass_block": (104, 128, 66), "podzol": (92, 74, 42), "coarse_dirt": (119, 85, 59), "gravel": (131, 127, 126),
        "stone": (125, 125, 125), "andesite": (136, 136, 137), "sand": (200, 190, 140), "mud": (60, 57, 60),
        "clay": (160, 166, 179), "dirt_path": (148, 122, 65), "black_concrete": (48, 48, 52),
        "polished_andesite": (160, 160, 158), "yellow_concrete": (220, 180, 40), "white_concrete": (220, 220, 220),
        "cobblestone": (110, 110, 110), "smooth_stone": (170, 170, 170), "farmland[moisture=7]": (92, 60, 32),
        "water": (50, 90, 160)}


def block_color(b):
    b = base_id(b).replace("minecraft:", "")
    for dye, c in sorted(DYE.items(), key=lambda kv: -len(kv[0])):
        if b.startswith(dye + "_") and ("concrete" in b or "wool" in b or "carpet" in b or "terracotta" in b or "glass" in b or "bed" in b):
            return c
    table = [("glass", (150, 180, 190)), ("brick", (150, 82, 64)), ("quartz", (235, 230, 222)), ("iron", (200, 200, 200)),
             ("dark_oak", (66, 43, 20)), ("spruce", (114, 84, 48)), ("birch", (196, 179, 123)), ("oak", (162, 130, 78)),
             ("terracotta", (152, 94, 67)), ("andesite", (136, 136, 137)), ("deepslate", (70, 70, 74)),
             ("cobble", (110, 110, 110)), ("stone", (125, 125, 125)), ("mud", (140, 106, 80)), ("hay", (190, 160, 40)),
             ("coal", (30, 30, 30)), ("bone", (220, 215, 200)), ("ladder", (150, 120, 70)), ("scaffold", (200, 170, 90)),
             ("basalt", (80, 80, 85)), ("chain", (60, 60, 70)), ("water", (50, 90, 160))]
    for k, c in table:
        if k in b:
            return c
    return (120, 120, 120)


def render(m, path, scale=2):
    t = m.t
    W, D = t.w, t.d
    img = np.zeros((D, W, 3), float)
    for i, name in enumerate(t.mats):
        c = SURF.get(name, block_color(name))
        img[(t.surf == i).T] = c
    shade = 1 + 0.035 * np.clip(t.h, -9, 12)
    img *= shade.T[:, :, None]
    # hillshade from the north-west
    gx = np.gradient(t.h.astype(float), axis=0)
    gz = np.gradient(t.h.astype(float), axis=1)
    img *= np.clip(1 - 0.12 * (gx + gz), 0.7, 1.3).T[:, :, None]
    wet = (t.water > t.h)
    img[wet.T] = (52, 86, 150)
    img[(wet & (t.h <= -3)).T] = (40, 70, 130)
    # structures: top block per column
    top = np.full((W, D), -999)
    for s in m.structures:
        for (x, y, z), b in s.blocks.items():
            if 0 <= x < W and 0 <= z < D and y > top[x, z] and b != "air" and "ladder" not in b:
                top[x, z] = y
                img[z, x] = block_color(b)
    for (x, y, z), b in m.extra.items():
        if 0 <= x < W and 0 <= z < D and y > top[x, z]:
            img[z, x] = block_color(b)
    # trees
    for (x, z, kind) in m.trees:
        c = {"pine": (34, 64, 38), "spruce": (38, 70, 44), "birch": (90, 130, 60)}.get(kind, (52, 92, 40))
        r = 2 if kind != "fancy_oak" else 3
        z0, z1, x0, x1 = max(0, z - r), min(D, z + r + 1), max(0, x - r), min(W, x + r + 1)
        yy, xx = np.mgrid[z0:z1, x0:x1]
        mask = (yy - z) ** 2 + (xx - x) ** 2 <= r * r + 1
        img[z0:z1, x0:x1][mask] = c
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W * scale, D * scale), Image.NEAREST)
    # canvas with legend
    legend_w = 520
    canvas = Image.new("RGB", (W * scale + legend_w + 60, D * scale + 120), (24, 24, 26))
    canvas.paste(im, (40, 80))
    dr = ImageDraw.Draw(canvas)
    font = lambda sz, bold=False: ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""), sz)
    dr.text((40, 20), "Season 1 map (generated): Newnan, I-85, Atlanta, the quarry camp, the CDC", fill=(235, 235, 235), font=font(30, True))
    # coordinate ticks
    for x in range(0, W + 1, 128):
        dr.line([(40 + x * scale, 80 + D * scale), (40 + x * scale, 88 + D * scale)], fill=(200, 200, 200), width=2)
        dr.text((40 + x * scale - 14, 92 + D * scale), f"x {x}", fill=(200, 200, 200), font=font(16))
    for z in range(0, D + 1, 128):
        dr.line([(32, 80 + z * scale), (40, 80 + z * scale)], fill=(200, 200, 200), width=2)
        dr.text((2, 72 + z * scale), f"{z}", fill=(200, 200, 200), font=font(14))
    # labels
    def label(x, z, text, size=18, bold=True, color=(255, 255, 255)):
        px, pz = 40 + x * scale, 80 + z * scale
        f = font(size, bold)
        for dx in (-2, 0, 2):
            for dz in (-2, 0, 2):
                dr.text((px + dx, pz + dz), text, fill=(0, 0, 0), font=f, anchor="mm")
        dr.text((px, pz), text, fill=color, font=f, anchor="mm")
    for name, (x, z, text) in S1.PLACES.items():
        px, pz = 40 + x * scale, 80 + z * scale
        dr.ellipse([px - 7, pz - 7, px + 7, pz + 7], fill=(230, 60, 50), outline=(0, 0, 0), width=2)
    for i, (name, (x, z, text)) in enumerate(S1.PLACES.items()):
        off = -20 if name not in ("jones", "camp", "tank", "store", "gas", "bofa") else 22
        label(x, z + off / scale, f"{i + 1}. {text}" if False else text, 15)
    for (x, z, text) in [(205, 770, "KING COUNTY (NEWNAN)"), (610, 355, "DOWNTOWN ATLANTA"), (620, 885, "FARM"),
                         (900, 450, "THE WOODS"), (120, 420, "THE WOODS"), (210, 60, "CHATTAHOOCHEE"), (430, 800, "I-85"),
                         (880, 900, "THE WOODS"), (520, 110, "INTERSTATE")]:
        label(x, z, text, 24, True, (255, 236, 160))
    # compass and scale
    cx = 40 + W * scale - 60
    dr.polygon([(cx, 100), (cx - 12, 130), (cx + 12, 130)], fill=(240, 240, 240))
    dr.text((cx, 140), "N", fill=(240, 240, 240), font=font(18, True), anchor="mm")
    sx, sy = 60, 60 + D * scale
    dr.rectangle([sx, sy, sx + 100 * scale, sy + 6], fill=(240, 240, 240))
    dr.text((sx + 100 * scale + 10, sy - 6), "100 blocks", fill=(240, 240, 240), font=font(16))
    # legend
    lx, ly = 40 + W * scale + 30, 90
    dr.text((lx, ly), "Legend", fill=(235, 235, 235), font=font(24, True))
    ly += 40
    items = [((104, 128, 66), "Grass, fields of weeds"), ((52, 92, 40), "Trees: oak, pine, birch, spruce"),
             ((92, 74, 42), "Forest floor (podzol, coarse dirt)"), ((48, 48, 52), "Asphalt road / street"),
             ((160, 160, 158), "Sidewalk, highway median"), ((148, 122, 65), "Dirt track"),
             ((52, 86, 150), "River, lake, quarry pond"), ((92, 60, 32), "Fields with dry wheat"),
             ((125, 125, 125), "Quarry rock terraces"), ((150, 82, 64), "Buildings (roof colour)"),
             ((160, 39, 34), "Cars (paint colour; brown = rusted)"), ((84, 109, 27), "Army trucks, tank, tents"),
             ((230, 60, 50), "Named location (teleport point)")]
    for c, text in items:
        dr.rectangle([lx, ly, lx + 26, ly + 20], fill=c, outline=(0, 0, 0))
        dr.text((lx + 38, ly), text, fill=(220, 220, 220), font=font(17))
        ly += 30
    ly += 16
    dr.text((lx, ly), "Locations (x, z)", fill=(235, 235, 235), font=font(22, True))
    ly += 34
    for name, (x, z, text) in S1.PLACES.items():
        dr.text((lx, ly), f"{text}", fill=(220, 220, 220), font=font(15))
        dr.text((lx + 380, ly), f"{x}, {z}", fill=(170, 170, 170), font=font(15))
        ly += 22
    ly += 14
    for line in ["Ground level y = -52. Superflat world,", "structures off. Build with", f"/function {NS}:s1/build"]:
        dr.text((lx, ly), line, fill=(170, 170, 170), font=font(15))
        ly += 20
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)


# ---------- datapack ----------

def extra_files(m):
    G = S1.G
    files = {}
    files["functions/load.mcfunction"] = f"scoreboard objectives add {NS} dummy\n"
    files["functions/tick.mcfunction"] = f"execute if score #s1.run {NS} matches 1 run function {NS}:s1/run\n"
    def ground(x, z):
        return G + int(m.t.h[x, z]) + 1
    for name, (x, z, text) in S1.PLACES.items():
        files[f"functions/s1/tp/{name}.mcfunction"] = (
            f"tp @s {x} {max(ground(x, z), G + 1)} {z}\n"
            f"tellraw @s {json.dumps({'text': text, 'color': 'gray'})}\n")
    sx, sz, _ = S1.PLACES["start"]
    camp = S1.PLACES["camp"]
    cdc = (860, 210)
    files["functions/s1/site/camp.mcfunction"] = "\n".join([
        f"execute if score #s1.done {NS} matches 1 run scoreboard players set @s twd.camp.x {camp[0]}",
        f"execute if score #s1.done {NS} matches 1 run scoreboard players set @s twd.camp.z {camp[1]}"]) + "\n"
    files["functions/s1/site/cdc.mcfunction"] = "\n".join([
        f"execute if score #s1.done {NS} matches 1 run scoreboard players set @s twd.cdc.x {cdc[0]}",
        f"execute if score #s1.done {NS} matches 1 run scoreboard players set @s twd.cdc.z {cdc[1]}"]) + "\n"
    files["functions/s1/start.mcfunction"] = (
        f"execute if score #s1.done {NS} matches 1 run tp @s {sx} {G + 1} {sz} 180 0\n"
        f"execute if score #s1.done {NS} matches 1 run spawnpoint @s {sx} {G + 1} {sz}\n")
    files["functions/s1/animals.mcfunction"] = (
        f"summon horse 600 {G + 1} 755 {{Tame:0b,Variant:1}}\n"
        f"summon horse 620 {G + 1} 770 {{Tame:0b,Variant:3}}\n")
    files["functions/s1/help.mcfunction"] = "\n".join(
        [f"tellraw @s {json.dumps({'text': 'Season 1 map: teleport points', 'color': 'yellow'})}"] +
        [f"tellraw @s {json.dumps({'text': f'  {text}', 'color': 'gray', 'clickEvent': {'action': 'run_command', 'value': f'/function {NS}:s1/tp/{name}'}, 'hoverEvent': {'action': 'show_text', 'contents': f'/function {NS}:s1/tp/{name}'}})}"
         for name, (x, z, text) in S1.PLACES.items()]) + "\n"
    return files


def main():
    t0 = time.time()
    m = S1.Season1().plan()
    steps = m.steps()
    from core import Step
    steps.append(Step("animals", [f"function {NS}:s1/animals"], (590, 745, 630, 780)))
    files = write_datapack(OUT, NS, "s1", steps, extra_files(m), "the Season 1 map")
    if OUT.exists():
        shutil.rmtree(OUT)
    for p, text in files.items():
        dst = OUT / "data" / NS / p
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text, encoding="utf-8")
    tags = OUT / "data" / "minecraft" / "tags" / "functions"
    tags.mkdir(parents=True, exist_ok=True)
    (tags / "load.json").write_text(json.dumps({"values": [f"{NS}:load"]}) + "\n")
    (tags / "tick.json").write_text(json.dumps({"values": [f"{NS}:tick"]}) + "\n")
    # hooks into the story datapack: the quest sites and the start point move onto the map once it's built
    st = OUT / "data" / "twd" / "tags" / "functions"
    (st / "map_site").mkdir(parents=True, exist_ok=True)
    for site in ("camp", "cdc"):
        (st / "map_site" / f"{site}.json").write_text(json.dumps({"replace": False, "values": [f"{NS}:s1/site/{site}"]}) + "\n")
    (st / "map_start.json").write_text(json.dumps({"replace": False, "values": [f"{NS}:s1/start"]}) + "\n")
    (OUT / "pack.mcmeta").write_text(json.dumps({"pack": {"pack_format": PACK_FORMAT,
        "description": "After the Turn: Season 1 map generator (run /function twd_map:s1/build in a superflat world)"}}, indent=2) + "\n")
    DIST.mkdir(exist_ok=True)
    with zipfile.ZipFile(DIST / "twd_map_datapack.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob("*")):
            if p.is_file():
                z.write(p, str(p.relative_to(OUT)))
    render(m, DOCS / "season1.png")
    ncmd = sum(len(s.cmds) for s in steps)
    print(f"Season 1 map: {len(steps)} steps, {ncmd} commands, {len(m.structures)} structures, {len(m.trees)} trees, "
          f"{len(m.plants)} plants; {time.time() - t0:.0f}s")
    return m, steps


if __name__ == "__main__":
    main()
