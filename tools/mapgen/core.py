"""Map generator core: terrain, roads, voxel structures, foliage, and the datapack writer.

A season map is planned in Python (deterministic, seeded), then written out as mcfunction "steps".
In game, one step runs per tick: each step forceloads the next area, builds its part and moves on,
so no single tick runs a huge chain and no fill goes over the 32768 block limit.
"""
import json
import math
import random
import numpy as np

FILL_MAX = 32768
TILE = 64

# ---------- noise and grid helpers ----------

def value_noise(w, d, scale, rng):
    gw, gd = w // scale + 3, d // scale + 3
    grid = rng.random((gw, gd))
    xs = np.arange(w) / scale
    zs = np.arange(d) / scale
    xi, zi = xs.astype(int), zs.astype(int)
    xf, zf = xs - xi, zs - zi
    xf = xf * xf * (3 - 2 * xf)
    zf = zf * zf * (3 - 2 * zf)
    a = grid[np.ix_(xi, zi)]
    b = grid[np.ix_(xi + 1, zi)]
    c = grid[np.ix_(xi, zi + 1)]
    e = grid[np.ix_(xi + 1, zi + 1)]
    X, Z = xf[:, None], zf[None, :]
    return (a * (1 - X) + b * X) * (1 - Z) + (c * (1 - X) + e * X) * Z


def box_blur(a, r):
    if r <= 0:
        return a.astype(float)
    a = a.astype(float)
    for axis in (0, 1):
        p = np.pad(a, [(r + 1, r) if i == axis else (0, 0) for i in range(2)], mode="edge")
        c = np.cumsum(p, axis=axis)
        hi = np.take(c, range(2 * r + 1, c.shape[axis]), axis=axis)
        lo = np.take(c, range(0, c.shape[axis] - 2 * r - 1), axis=axis)
        a = (hi - lo) / (2 * r + 1)
    return a


def rects_2d(lab):
    """Greedy rectangles over a 2D label array (-1 = empty). Returns (x0, z0, x1, z1, label)."""
    w, d = lab.shape
    out = []
    open_runs = {}  # (x0, x1, label) -> z0, for runs continuing from the previous row
    for z in range(d + 1):
        runs = set()
        if z < d:
            col = lab[:, z]
            x = 0
            while x < w:
                v = col[x]
                if v < 0:
                    x += 1
                    continue
                x0 = x
                while x + 1 < w and col[x + 1] == v:
                    x += 1
                runs.add((x0, x, int(v)))
                x += 1
        nxt = {}
        for key, z0 in open_runs.items():
            if key in runs:
                nxt[key] = z0
            else:
                out.append((key[0], z0, key[1], z - 1, key[2]))
        for key in runs:
            if key not in nxt:
                nxt[key] = z
        open_runs = nxt
    return out


def split_box(x0, y0, z0, x1, y1, z1):
    vol = (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1)
    if vol <= FILL_MAX:
        return [(x0, y0, z0, x1, y1, z1)]
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    if dy >= dx and dy >= dz:
        m = (y0 + y1) // 2
        return split_box(x0, y0, z0, x1, m, z1) + split_box(x0, m + 1, z0, x1, y1, z1)
    if dx >= dz:
        m = (x0 + x1) // 2
        return split_box(x0, y0, z0, m, y1, z1) + split_box(m + 1, y0, z0, x1, y1, z1)
    m = (z0 + z1) // 2
    return split_box(x0, y0, z0, x1, y1, m) + split_box(x0, y0, m + 1, x1, y1, z1)


def fill_cmd(x0, y0, z0, x1, y1, z1, block):
    if (x0, y0, z0) == (x1, y1, z1):
        return [f"setblock {x0} {y0} {z0} {block}"]
    return [f"fill {a} {b} {c} {d} {e} {f} {block}" for a, b, c, d, e, f in split_box(x0, y0, z0, x1, y1, z1)]


# ---------- block state helpers ----------

FACING_CW = {"north": "east", "east": "south", "south": "west", "west": "north"}
CONNECT = ("_fence", "iron_bars", "_pane", "_wall")
NOT_SOLID = ("air", "slab", "stairs", "carpet", "door", "trapdoor", "torch", "lantern", "ladder", "grass", "fern",
             "flower", "poppy", "dandelion", "bush", "cobweb", "chain", "button", "plate", "rail", "campfire", "bed",
             "candle", "rod", "water", "lava", "leaves", "sign", "banner", "head", "skull", "chest", "barrel", "cauldron")


def base_id(block):
    return block.split("[")[0].split("{")[0]


def rotate_state(block, r):
    if r % 4 == 0 or "[" not in block:
        return block
    head, rest = block.split("[", 1)
    states, tail = rest.split("]", 1)
    parts = []
    for kv in states.split(","):
        k, v = kv.split("=")
        if k == "facing" and v in FACING_CW:
            for _ in range(r % 4):
                v = FACING_CW[v]
        elif k == "axis" and r % 2 == 1 and v in ("x", "z"):
            v = "z" if v == "x" else "x"
        parts.append(f"{k}={v}")
    return f"{head}[{','.join(parts)}]{tail}"


def is_connectable(block):
    b = base_id(block)
    return any(b.endswith(c) or c in b for c in CONNECT)


def is_solid(block):
    b = base_id(block)
    return not any(n in b for n in NOT_SOLID) and not is_connectable(block)


class Structure:
    """Blocks in world coordinates, written by local coordinates with a rotation and origin."""

    def __init__(self, name, ox=0, oy=0, oz=0, r=0, w=0, d=0):
        self.name = name
        self.ox, self.oy, self.oz, self.r = ox, oy, oz, r % 4
        self.w, self.d = w, d          # local footprint, used to rotate in place
        self.blocks = {}

    def world(self, x, z):
        w, d = self.w - 1, self.d - 1
        if self.r == 0:
            return self.ox + x, self.oz + z
        if self.r == 1:
            return self.ox + (d - z), self.oz + x
        if self.r == 2:
            return self.ox + (w - x), self.oz + (d - z)
        return self.ox + z, self.oz + (w - x)

    def set(self, x, y, z, block):
        wx, wz = self.world(x, z)
        self.blocks[(wx, self.oy + y, wz)] = rotate_state(block, self.r)

    def fill(self, x0, y0, z0, x1, y1, z1, block):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.set(x, y, z, block)

    def get(self, x, y, z):
        wx, wz = self.world(x, z)
        return self.blocks.get((wx, self.oy + y, wz))

    def erase(self, x, y, z):
        wx, wz = self.world(x, z)
        self.blocks.pop((wx, self.oy + y, wz), None)

    def bbox(self):
        xs = [p[0] for p in self.blocks]
        zs = [p[2] for p in self.blocks]
        return min(xs), min(zs), max(xs), max(zs)

    def connect(self):
        """Give fences, bars, panes and walls the connections a player would have made."""
        for (x, y, z), b in list(self.blocks.items()):
            if not is_connectable(b) or "[" in b:
                continue
            st = {}
            for k, (dx, dz) in {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}.items():
                n = self.blocks.get((x + dx, y, z + dz))
                on = n is not None and (is_connectable(n) or is_solid(n))
                if base_id(b).endswith("_wall"):
                    st[k] = "low" if on else "none"
                else:
                    st[k] = "true" if on else "false"
            if base_id(b).endswith("_wall"):
                st["up"] = "true"
            self.blocks[(x, y, z)] = b + "[" + ",".join(f"{k}={v}" for k, v in st.items()) + "]"

    def commands(self):
        """Compress blocks into fills: runs along x, merged across z, then across y."""
        self.connect()
        layers = {}
        for (x, y, z), b in self.blocks.items():
            layers.setdefault(y, {}).setdefault(z, {})[x] = b
        boxes = {}  # (x0, x1, z0, z1, block) -> [y0, y1]
        done = []
        for y in sorted(layers):
            rects = []
            open_runs = {}
            rows = layers[y]
            zs = sorted(rows)
            prevz = None
            for z in zs + [None]:
                runs = set()
                if z is not None:
                    row = rows[z]
                    xs = sorted(row)
                    i = 0
                    while i < len(xs):
                        x0 = xs[i]
                        b = row[x0]
                        j = i
                        while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1 and row[xs[j + 1]] == b:
                            j += 1
                        runs.add((x0, xs[j], b))
                        i = j + 1
                contiguous = z is not None and prevz is not None and z == prevz + 1
                nxt = {}
                for key, z0 in open_runs.items():
                    if contiguous and key in runs:
                        nxt[key] = z0
                    else:
                        rects.append((key[0], key[1], z0, prevz, key[2]))
                for key in runs:
                    if key not in nxt:
                        nxt[key] = z
                open_runs = nxt
                prevz = z
            nb = {}
            for (x0, x1, z0, z1, b) in rects:
                k = (x0, x1, z0, z1, b)
                if k in boxes and boxes[k][1] == y - 1:
                    nb[k] = [boxes[k][0], y]
                else:
                    nb[k] = [y, y]
            for k, v in boxes.items():
                if k not in nb or nb[k][0] != v[0]:
                    done.append((k, v))
            boxes = nb
        done += list(boxes.items())
        cmds = []
        # air (carving) first so it never erases what the structure itself places
        done.sort(key=lambda kv: (kv[0][4] != "air", kv[1][0]))
        for (x0, x1, z0, z1, b), (y0, y1) in done:
            cmds += fill_cmd(x0, y0, z0, x1, y1, z1, b)
        return cmds


# ---------- terrain ----------

class Terrain:
    """Height offsets h[x, z] above the ground level G, surface material, water level and occupancy."""

    def __init__(self, w, d, ground, seed):
        self.w, self.d, self.G = w, d, ground
        self.rng = np.random.default_rng(seed)
        self.h = np.zeros((w, d), int)
        self.mats = ["grass_block"]
        self.surf = np.zeros((w, d), int)
        self.water = np.full((w, d), -99, int)   # water fills k in (h, water]
        self.occ = np.zeros((w, d), bool)       # covered by a structure or road
        self.road = np.zeros((w, d), int)       # 0 none, else road kind id
        self.zone = np.zeros((w, d), int)       # zone id for foliage rules
        self.sub = {}                           # material under the surface, per surface material

    def mat(self, name):
        if name not in self.mats:
            self.mats.append(name)
        return self.mats.index(name)

    def ellipse(self, cx, cz, rx, rz):
        X, Z = np.mgrid[0:self.w, 0:self.d]
        return ((X - cx) / rx) ** 2 + ((Z - cz) / rz) ** 2

    def rect_mask(self, x0, z0, x1, z1, feather=0):
        X, Z = np.mgrid[0:self.w, 0:self.d]
        dx = np.maximum(np.maximum(x0 - X, X - x1), 0)
        dz = np.maximum(np.maximum(z0 - Z, Z - z1), 0)
        dist = np.hypot(dx, dz)
        if feather <= 0:
            return (dist == 0).astype(float)
        return np.clip(1 - dist / feather, 0, 1)

    def flatten(self, mask, target=0):
        hf = self.h.astype(float)
        self.h = np.rint(hf * (1 - mask) + target * mask).astype(int)

    def surface_y(self, x, z):
        return self.G + int(self.h[x, z])

    # --- terrain steps
    def tile_commands(self, tx, tz):
        G = self.G
        x0, z0 = tx * TILE, tz * TILE
        x1, z1 = min(x0 + TILE, self.w) - 1, min(z0 + TILE, self.d) - 1
        cmds = []
        cmds += fill_cmd(x0, G - 10, z0, x1, G - 4, z1, "stone")
        cmds += fill_cmd(x0, G - 3, z0, x1, G - 1, z1, "dirt")
        cmds += fill_cmd(x0, G, z0, x1, G, z1, "grass_block")
        h = self.h[x0:x1 + 1, z0:z1 + 1]
        s = self.surf[x0:x1 + 1, z0:z1 + 1]
        wl = self.water[x0:x1 + 1, z0:z1 + 1]
        lo, hi = int(h.min()), int(h.max())
        codes = list(self.mats)
        extra = {"dirt": len(codes), "stone": len(codes) + 1, "air": len(codes) + 2, "water": len(codes) + 3,
                 "coarse_dirt": len(codes) + 4}
        codes += list(extra)
        sub = np.vectorize(lambda c: extra.get(self.sub.get(self.mats[c], "dirt"), extra["dirt"]))(s) if len(s) else s
        for k in range(min(lo, 0), max(hi, 0) + 1):
            lab = np.full(h.shape, -1, int)
            if k > 0:
                lab[(h > k) & (h - k <= 3)] = sub[(h > k) & (h - k <= 3)]
                lab[h - k > 3] = extra["stone"]
            elif k < 0:
                lab[(h > k) & (h - k <= 3) & (k >= -3)] = -1   # base dirt already there
            lab[h == k] = s[h == k]
            if k == 0:
                lab[(h == 0) & (s == 0)] = -1                  # base grass already there
            if k <= 0:
                carve = h < k
                lab[carve] = np.where(wl[carve] >= k, extra["water"], extra["air"])
            for (a, b, c, d, v) in rects_2d(lab):
                cmds += fill_cmd(x0 + a, G + k, z0 + b, x0 + c, G + k, z0 + d, codes[v])
        return cmds


# ---------- roads ----------

def polyline_field(terrain, pts, width):
    """For each cell near the polyline: distance, signed offset and distance along the line."""
    w, d = terrain.w, terrain.d
    best = np.full((w, d), 1e9)
    side = np.zeros((w, d))
    along = np.zeros((w, d))
    seg_dir = np.zeros((w, d), int)   # 0 = mostly along x, 1 = mostly along z
    acc = 0.0
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, bz - az)
        xa, xb = int(max(0, min(ax, bx) - width - 2)), int(min(w - 1, max(ax, bx) + width + 2))
        za, zb = int(max(0, min(az, bz) - width - 2)), int(min(d - 1, max(az, bz) + width + 2))
        X, Z = np.mgrid[xa:xb + 1, za:zb + 1]
        ux, uz = (bx - ax) / L, (bz - az) / L
        t = np.clip((X - ax) * ux + (Z - az) * uz, 0, L)
        px, pz = ax + t * ux, az + t * uz
        dist = np.hypot(X - px, Z - pz)
        sgn = np.sign((X - ax) * uz - (Z - az) * ux)
        sub = best[xa:xb + 1, za:zb + 1]
        m = dist < sub
        sub[m] = dist[m]
        side[xa:xb + 1, za:zb + 1][m] = (dist * sgn)[m]
        along[xa:xb + 1, za:zb + 1][m] = (acc + t)[m]
        seg_dir[xa:xb + 1, za:zb + 1][m] = 0 if abs(ux) >= abs(uz) else 1
        acc += L
    return best, side, along, seg_dir


def point_along(pts, t):
    acc = 0.0
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, bz - az)
        if acc + L >= t:
            f = (t - acc) / L
            return ax + (bx - ax) * f, az + (bz - az) * f, (bx - ax) / L, (bz - az) / L
        acc += L
    (ax, az), (bx, bz) = pts[-2], pts[-1]
    L = math.hypot(bx - ax, bz - az)
    return bx, bz, (bx - ax) / L, (bz - az) / L


def polyline_length(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


# ---------- datapack writer ----------

class Step:
    def __init__(self, name, cmds, bbox):
        self.name, self.cmds, self.bbox = name, cmds, bbox

    def region(self, margin=2):
        x0, z0, x1, z1 = self.bbox
        return (x0 - margin, z0 - margin, x1 + margin, z1 + margin)


def chunk_count(r):
    x0, z0, x1, z1 = r
    return ((x1 >> 4) - (x0 >> 4) + 1) * ((z1 >> 4) - (z0 >> 4) + 1)


def write_datapack(out, ns, season, steps, extra_files, title):
    """Writes the steps and the tick driver. Returns the file dict (path -> text)."""
    files = {}
    S = season
    obj = f"{ns}"
    n = len(steps)
    group = 64
    for i, st in enumerate(steps):
        r = st.region()
        assert chunk_count(r) <= 256, (st.name, r)
        body = list(st.cmds)
        body.append(f"forceload remove {r[0]} {r[1]} {r[2]} {r[3]}")
        body.append(f"scoreboard players set #{S} {obj} {i + 1}")
        if i + 1 < n:
            q = steps[i + 1].region()
            body.append(f"forceload add {q[0]} {q[1]} {q[2]} {q[3]}")
        else:
            body.append(f"function {ns}:{S}/done")
        files[f"functions/{S}/step/{i}.mcfunction"] = f"# {st.name}\n" + "\n".join(body) + "\n"
    run = [f"scoreboard players add #{S}.wait {obj} 1",
           f"execute store result bossbar {ns}:{S} value run scoreboard players get #{S} {obj}"]
    for g in range(0, n, group):
        run.append(f"execute if score #{S} {obj} matches {g}..{min(g + group, n) - 1} run function {ns}:{S}/run/g{g // group}")
        lines = []
        for i in range(g, min(g + group, n)):
            r = steps[i].region()
            corners = " ".join(f"if loaded {x} 0 {z}" for x in (r[0], r[2]) for z in (r[1], r[3]))
            lines.append(f"execute if score #{S} {obj} matches {i} {corners} run function {ns}:{S}/step/{i}")
        files[f"functions/{S}/run/g{g // group}.mcfunction"] = "\n".join(lines) + "\n"
    run.append(f"execute if score #{S}.wait {obj} matches 200.. run function {ns}:{S}/reload")
    files[f"functions/{S}/run.mcfunction"] = "\n".join(run) + "\n"
    # stuck for 10 s (a chunk didn't load): ask for the current step's area again
    rl = [f"scoreboard players set #{S}.wait {obj} 0"]
    for i, st in enumerate(steps):
        r = st.region()
        rl.append(f"execute if score #{S} {obj} matches {i} run forceload add {r[0]} {r[1]} {r[2]} {r[3]}")
    files[f"functions/{S}/reload.mcfunction"] = "\n".join(rl) + "\n"
    r0 = steps[0].region()
    files[f"functions/{S}/build.mcfunction"] = "\n".join([
        f"scoreboard players set #{S} {obj} 0",
        f"scoreboard players set #{S}.run {obj} 1",
        f"scoreboard players set #{S}.done {obj} 0",
        f"bossbar add {ns}:{S} {json.dumps({'text': 'Building ' + title})}",
        f"bossbar set {ns}:{S} max {n}",
        f"bossbar set {ns}:{S} color green",
        f"bossbar set {ns}:{S} players @a",
        f"bossbar set {ns}:{S} visible true",
        "gamerule doMobSpawning false",
        "gamerule doTileDrops false",
        f"forceload add {r0[0]} {r0[1]} {r0[2]} {r0[3]}",
        f"tellraw @a {json.dumps({'text': f'Building {title}: {n} steps, one per tick (about {n // 20 + 1} seconds). Stay in the world until it says done.', 'color': 'yellow'})}",
    ]) + "\n"
    files[f"functions/{S}/resume.mcfunction"] = "\n".join([
        f"scoreboard players set #{S}.run {obj} 1",
        f"function {ns}:{S}/reload",
        f"bossbar set {ns}:{S} visible true",
        f"tellraw @a {json.dumps({'text': f'Resuming the {title} build.', 'color': 'yellow'})}"]) + "\n"
    files[f"functions/{S}/stop.mcfunction"] = "\n".join([
        f"scoreboard players set #{S}.run {obj} 0",
        f"bossbar set {ns}:{S} visible false",
        f"tellraw @a {json.dumps({'text': f'{title} build paused. /function {ns}:{S}/resume carries on from the same step.', 'color': 'yellow'})}"]) + "\n"
    files[f"functions/{S}/done.mcfunction"] = "\n".join([
        f"scoreboard players set #{S}.run {obj} 0",
        f"scoreboard players set #{S}.done {obj} 1",
        f"bossbar set {ns}:{S} visible false",
        "gamerule doMobSpawning true",
        "gamerule doTileDrops true",
        f"tellraw @a {json.dumps({'text': f'{title} is built.', 'color': 'green'})}",
    ]) + "\n"
    files.update(extra_files)
    return files
