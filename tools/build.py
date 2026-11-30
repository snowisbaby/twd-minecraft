#!/usr/bin/env python3
"""Builds the story content for the modpack from the TWD data model.

Reads:
  data/model/            Emma's data model (events, characters, choice points, options, effects, scenes)
  data/names.csv         show character -> original character (nothing with a show name ships)
  data/terms.csv         show places and groups -> original names
  data/chapters/*.json   how each chapter plays in Minecraft: beats, triggers, quests, rewards

Writes (all generated, do not edit by hand):
  build/datapack/twd_story/                     the story datapack (also zipped into dist/)
  pack/overrides/kubejs/data/                   the same datapack, loaded globally through KubeJS
  pack/overrides/config/ftbquests/quests/       the FTB Quests chapters
  pack/overrides/resourcepacks/twd_resources/   copy of resourcepack/twd_resources
  dist/                                         zips: datapack, resource pack, CurseForge import

Then checks that no show character name or show-specific term appears anywhere in what it wrote.

Run: python3 tools/build.py   (Python 3.8+, no extra packages)
"""
import csv, hashlib, itertools, json, pathlib, re, shutil, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = ROOT / "data" / "model"
OUT_DP = ROOT / "build" / "datapack" / "twd_story"
OUT_PACK = ROOT / "pack" / "overrides"
DIST = ROOT / "dist"
NS = "twd"
PACK_FORMAT_DATA = 15      # Minecraft 1.20.1
PACK_FORMAT_RES = 15

GENERIC_LINES = [
    "Keep your voice down. They hear everything.",
    "Check your water. Check it again.",
    "Don't wander off alone. That's how it happens.",
    "We're still here. That has to count for something.",
    "If you hear a groan, you're already too close.",
    "Save your bullets. Use a blade if you can.",
    "I used to think the worst thing was being alone.",
    "Get some sleep while it's quiet.",
]


# ---------- loading ----------

def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def game(name):
    return rows(MODEL / "content" / "game" / name)


NAMES = {r["show"]: r for r in rows(ROOT / "data" / "names.csv")}
TERMS = rows(ROOT / "data" / "terms.csv")


def build_renamer():
    """One regex over every show name and term, longest first, so 'Rick Grimes' wins over 'Rick'."""
    table = {}
    for r in NAMES.values():
        full_new = r["display"]
        first_new = r["first"]
        table[r["show"]] = r.get("text") or (first_new if r["last"] else full_new)
        if r["show_full"] and r["show_full"] != r["show"]:
            table[r["show_full"]] = full_new
            parts = r["show_full"].split()
            if len(parts) == 2 and parts[0] == r["show"] and r["last"]:
                table.setdefault(parts[1], r["last"])  # surname alone
    for t in TERMS:
        table[t["show_term"]] = t["replacement"]
    keys = sorted(table, key=len, reverse=True)
    pat = re.compile(r"(?P<art>\b[Tt]he )?(?<![\w-])(?P<k>" + "|".join(re.escape(k) for k in keys) + r")(?![\w-])")

    def sub(m):
        art, rep = m.group("art") or "", table[m.group("k")]
        if rep.lower().startswith("the "):
            lead = art[:-1] if art else rep[:3]
            return lead + rep[3:]
        return art + rep
    return lambda s: pat.sub(sub, s), table


RENAME, RENAME_TABLE = build_renamer()


def display(show_name):
    return NAMES[show_name]["display"]


def npc_id(show_name):
    """Internal id from the ORIGINAL first name, so no show name appears in file paths."""
    first = NAMES[show_name]["first"].split()[-1]
    return re.sub(r"[^a-z0-9]", "", first.lower())


def hexid(*parts):
    return hashlib.sha1("/".join(parts).encode()).hexdigest()[:16].upper()


# ---------- model pieces ----------

def load_model():
    m = {}
    m["choice_points"] = {r["choice_point"]: r for r in game("choice_points.csv") if not r["play_as"]}
    m["options"] = {}
    for r in game("options.csv"):
        m["options"].setdefault(r["choice_point"], []).append(r)
    m["effects"] = {}
    for r in game("effects.csv"):
        m["effects"].setdefault((r["choice_point"], r["option"]), []).append(r)
    m["scenes"] = {}
    for r in game("scenes.csv"):
        m["scenes"].setdefault(r["event"], []).append(r)
    m["arrivals"] = {(r["join_point"], r["arrival"]): r for r in game("arrivals.csv")}
    m["outcomes"] = {r["scene_type"]: r for r in game("outcomes.csv")}
    m["stand_ins"] = game("stand_ins.csv")
    return m


# ---------- text ----------

def tellraw_json(parts):
    return json.dumps(parts, ensure_ascii=False)


def narration(text):
    return f'tellraw @s {tellraw_json(["", {"text": text, "color": "gray", "italic": True}])}'


def speech(show_name, text):
    return f'tellraw @s {tellraw_json(["", {"text": display(show_name) + ": ", "color": "gold"}, {"text": text, "color": "white"}])}'


class Ctx:
    """Static facts for one combination of choices, used to resolve scene conditions."""
    def __init__(self, arrival, chose, flags):
        self.arrival, self.chose, self.flags = arrival, chose, flags

    def missing(self, ev):
        return f"missing:{ev}" in self.flags

    def cond(self, s, event):
        """True if a scenes.csv 'when' holds. Unknown conditions are False, so the show text is used."""
        parts = [p.strip() for p in s.split("+") if p.strip()]
        has_missing = "missing" in parts
        if has_missing != self.missing(event):
            return False
        for p in parts:
            w = p.split()
            if p == "missing":
                continue
            if w[0] == "chose":
                cp, opt = w[1].split(".")
                if self.chose.get(cp) != opt:
                    return False
            elif w[0] == "arrived":
                if w[1] != self.arrival:
                    return False
            elif w[0] == "didnt":
                if not self.missing(w[1]):
                    return False
            elif w[0] == "lives":
                if f"lives:{w[1]}" not in self.flags:
                    return False
            elif w[0] in ("dies", "dead"):
                if f"dies:{w[1]}" not in self.flags:
                    return False
            elif w[0] == "side":
                if w[1] != "group":
                    return False
            else:  # as <name>, happened, alive ... not used in Minecraft yet
                return False
        return True


def fill(text, leader="Rick"):
    text = text.replace("{leader}", leader)
    # {if:cond|yes|no}: no runtime state for these yet, so take the 'yes' branch
    text = re.sub(r"\{if:[^|}]*\|([^|}]*)\|[^}]*\}", r"\1", text)
    return RENAME(text)


# ---------- chapter compiler ----------

class Chapter:
    def __init__(self, spec, model):
        self.s, self.m = spec, model
        self.id = spec["id"]
        self.num = spec["number"]
        self.files = {}          # path under data/twd/ -> text
        self.adv = {}            # advancement path -> json
        self.choice_ids = {cp: i + 1 for i, cp in enumerate(spec["choices"])}
        self.choice_beat = {b["trigger"]["choice"]: i for i, b in enumerate(spec["beats"]) if b["trigger"]["type"] == "choice"}
        self.npcs = self._collect_npcs()
        self.sites = sorted({a.split(":")[1] for b in spec["beats"] for a in b["do"] if a.startswith("site:")})

    # --- helpers
    def f(self, path, lines):
        self.files[f"functions/{self.id}/{path}.mcfunction"] = "\n".join(lines) + "\n"

    def fn(self, path):
        return f"{NS}:{self.id}/{path}"

    def _collect_npcs(self):
        seen = []
        for b in self.s["beats"]:
            for a in b["do"]:
                p = a.split(":")
                if p[0] in ("spawn", "despawn", "say"):
                    seen.append(p[1])
                elif p[0] in ("spawn_if", "despawn_unless"):
                    seen.append(p[-1])
            t = b["trigger"]
            if t.get("npc"):
                seen.append(t["npc"])
        for c in self.s["choices"].values():
            seen.append(c["giver"])
        out = []
        for n in seen:
            if n not in out:
                out.append(n)
        for n in out:
            if n not in NAMES:
                sys.exit(f"{self.id}: no original name for '{n}' in data/names.csv")
        return out

    def obj(self, cp):
        """Scoreboard for a choice, by number, so no show names end up in objective names."""
        return f"twd.{self.id}c{self.choice_ids[cp]}"

    def opath(self, cp, opt):
        return f"choice/c{self.choice_ids[cp]}/o{self.opt_index(cp, opt)}"

    def ppath(self, cp):
        return f"choice/c{self.choice_ids[cp]}/present"

    def options(self, cp):
        spec = self.s["choices"][cp]["options"]
        return [o for o in self.m["options"][cp] if not spec.get(o["option"], {}).get("skip")]

    def opt_index(self, cp, opt):
        return [o["option"] for o in self.m["options"][cp]].index(opt) + 1

    def opt_flags(self, cp, opt):
        return self.s["choices"][cp]["options"].get(opt, {}).get("flags", [])

    # --- NPCs
    def build_npcs(self):
        n = max(len(self.npcs), 8)
        for i, show in enumerate(self.npcs):
            nid = npc_id(show)
            ang = i * 6.2831853 / n
            import math
            dx, dz = round(4 * math.cos(ang)), round(4 * math.sin(ang))
            name = json.dumps(json.dumps({"text": display(show)}))
            villager = ("{CustomName:%s,CustomNameVisible:1b,NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,"
                        "Tags:[\"twd.npc\",\"twd.npc.%s\"],VillagerData:{profession:\"minecraft:nitwit\",level:1,type:\"minecraft:plains\"}}") % (name, nid)
            inter = "{width:0.9f,height:2.0f,response:1b,Tags:[\"twd.npc\",\"twd.npc.%s\",\"twd.talk.%s\"]}" % (nid, nid)
            pos = f"execute at @s positioned ~{dx} ~ ~{dz} positioned over motion_blocking_no_leaves run"
            self.f(f"npc/spawn/{nid}", [
                f"# {display(show)} ({RENAME(NAMES[show]['echoes'])})",
                f"kill @e[tag=twd.npc.{nid}]",
                f"{pos} summon minecraft:villager ~ ~ ~ {villager}",
                f"{pos} summon minecraft:interaction ~ ~ ~ {inter}",
            ])
            self.f(f"npc/despawn/{nid}", [f"kill @e[tag=twd.npc.{nid}]"])
        self.f("npc/despawn_all", ["kill @e[tag=twd.npc]"])

    # --- actions
    def action(self, a, beat_index):
        p = a.split(":")
        k = p[0]
        if k == "title":
            return [f'title @s title {tellraw_json({"text": self.s["title"].split(": ", 1)[-1], "color": "dark_red"})}',
                    f'title @s subtitle {tellraw_json({"text": self.s["subtitle"], "color": "gray"})}']
        if k == "intro":
            arr = self.m["arrivals"][(self.s["join_point"], self.s["arrival"])]
            return [narration(fill(arr["intro"]))]
        if k == "spawn":
            return [f"function {self.fn('npc/spawn/' + npc_id(p[1]))}"]
        if k == "despawn":
            return [f"function {self.fn('npc/despawn/' + npc_id(p[1]))}"]
        if k == "despawn_all":
            return [f"function {self.fn('npc/despawn_all')}"]
        if k in ("spawn_if", "despawn_unless"):
            flag, who = ":".join(p[1:-1]), p[-1]
            test = self.flag_test(flag)
            if test is None:
                return []
            verb = "spawn" if k == "spawn_if" else "despawn"
            mode = "if" if k == "spawn_if" else "unless"
            # flag_test returns a list of alternative conditions (any of them means the flag holds)
            if mode == "if":
                return [f"execute {t} run function {self.fn(f'npc/{verb}/' + npc_id(who))}" for t in test]
            return ([f"scoreboard players set #flag twd.tmp 0"] +
                    [f"execute {t} run scoreboard players set #flag twd.tmp 1" for t in test] +
                    [f"execute if score #flag twd.tmp matches 0 run function {self.fn(f'npc/{verb}/' + npc_id(who))}"])
        if k == "say":
            return [speech(p[1], ":".join(p[2:]))]
        if k == "scene":
            return [f"function {self.fn('scene/' + self.s['beats'][beat_index]['id'])}"]
        if k == "site":
            return [f"function {self.fn(f'site/{p[1]}/set_{p[2]}_{p[3]}'.replace('-', 'm'))}"]
        if k == "countdown":
            site, ticks, radius = p[1], int(p[2]), int(p[3])
            return [f"scoreboard players set @s twd.timer {ticks}",
                    f"bossbar set {NS}:countdown max {ticks}",
                    f"bossbar set {NS}:countdown players @s",
                    f"bossbar set {NS}:countdown visible true"]
        if k == "chapter_complete":
            return [f"advancement grant @s only {NS}:{self.id}/complete",
                    f'title @s title {tellraw_json({"text": "Chapter " + str(self.num) + " complete", "color": "dark_red"})}',
                    f'tellraw @s {tellraw_json({"text": "The next chapter arrives in a later update.", "color": "dark_gray", "italic": True})}',
                    f"scoreboard players set @s twd.ch {self.num + 1}",
                    "scoreboard players set @s twd.stage 0"]
        sys.exit(f"{self.id}: unknown action {a}")

    def flag_test(self, flag):
        """Execute conditions under which a flag holds, from the choices that set it."""
        tests = []
        for cp in self.s["choices"]:
            for o in self.options(cp):
                if flag in self.opt_flags(cp, o["option"]):
                    tests.append(f"if score @s {self.obj(cp)} matches {self.opt_index(cp, o['option'])}")
        return tests

    # --- sites
    def build_sites(self):
        for b in self.s["beats"]:
            for a in b["do"]:
                if a.startswith("site:"):
                    _, site, dx, dz = a.split(":")
                    label = {"camp": "the quarry camp", "cdc": "the disease center"}.get(site, site)
                    path = f"site/{site}/set_{dx}_{dz}".replace("-", "m")
                    self.f(path, [
                        f"execute store result score @s twd.{site}.x run data get entity @s Pos[0]",
                        f"execute store result score @s twd.{site}.z run data get entity @s Pos[2]",
                        f"scoreboard players add @s twd.{site}.x {dx}",
                        f"scoreboard players add @s twd.{site}.z {dz}",
                        f"function #{NS}:map_site/{site}",   # a built map moves the site onto its fixed spot
                        f"function {self.fn(f'site/{site}/compass')}",
                    ])
            # compass and message, one per site
        for site in self.sites:
            label = {"camp": "the quarry camp", "cdc": "the disease center"}.get(site, site)
            name = json.dumps(json.dumps({"text": "Compass: " + label, "italic": False}))
            self.f(f"site/{site}/compass", [
                "summon minecraft:item ~ ~1 ~ {PickupDelay:0s,Tags:[\"twd.newitem\"],Item:{id:\"minecraft:compass\",Count:1b,"
                "tag:{LodestoneTracked:0b,LodestoneDimension:\"minecraft:overworld\",LodestonePos:{X:0,Y:64,Z:0},display:{Name:%s}}}}" % name,
                f"execute store result entity @e[type=item,tag=twd.newitem,limit=1,sort=nearest] Item.tag.LodestonePos.X int 1 run scoreboard players get @s twd.{site}.x",
                f"execute store result entity @e[type=item,tag=twd.newitem,limit=1,sort=nearest] Item.tag.LodestonePos.Z int 1 run scoreboard players get @s twd.{site}.z",
                f"execute store result entity @e[type=item,tag=twd.newitem,limit=1,sort=nearest] Item.tag.LodestonePos.Y int 1 run data get entity @s Pos[1]",
                "tag @e[type=item,tag=twd.newitem] remove twd.newitem",
                "tellraw @s " + tellraw_json(["", {"text": "Head for " + label + " at X ", "color": "yellow"},
                                               {"score": {"name": "@s", "objective": f"twd.{site}.x"}, "color": "yellow"},
                                               {"text": ", Z ", "color": "yellow"},
                                               {"score": {"name": "@s", "objective": f"twd.{site}.z"}, "color": "yellow"},
                                               {"text": ". You've been given a compass that points there.", "color": "gray"}]),
            ])
            self.f(f"site/{site}/here", [
                f"execute store result score @s twd.{site}.x run data get entity @s Pos[0]",
                f"execute store result score @s twd.{site}.z run data get entity @s Pos[2]",
                f'tellraw @s {tellraw_json({"text": "Story site " + site + " set to where you are standing.", "color": "green"})}',
            ])

    # --- scenes
    def build_scenes(self):
        beats = self.s["beats"]
        for bi, b in enumerate(beats):
            for a in b["do"]:
                if not a.startswith("scene:"):
                    continue
                event = a.split(":")[1]
                prior = [cp for cp, ci in self.choice_beat.items() if ci <= bi]
                variants = [r for r in self.m["scenes"].get(event, []) if not r["when"].startswith("as ")]
                show = next((r["text"] for r in variants if not r["when"].strip()), None)
                combos = list(itertools.product(*[[o["option"] for o in self.options(cp)] for cp in prior])) or [()]
                result = {}
                for combo in combos:
                    chose = dict(zip(prior, combo))
                    flags = [fl for cp, o in chose.items() for fl in self.opt_flags(cp, o)]
                    ctx = Ctx(self.s["arrival"], chose, flags)
                    text = next((r["text"] for r in variants if r["when"].strip() and ctx.cond(r["when"], event)), None)
                    if text is None and not ctx.missing(event):
                        text = show
                    result[combo] = text
                # keep only the choices that change the text
                relevant = [i for i, cp in enumerate(prior)
                            if len({result[c] for c in combos}) > 1 and
                            any(result[c] != result[c[:i] + (o,) + c[i + 1:]] for c in combos for o in [x["option"] for x in self.options(cp)])]
                lines = [f"# scene text from data/model/content/game/scenes.csv (beat {b['id']})"]
                done = set()
                for combo in combos:
                    key = tuple(combo[i] for i in relevant)
                    if key in done or result[combo] is None:
                        continue
                    done.add(key)
                    conds = " ".join(f"if score @s {self.obj(prior[i])} matches {self.opt_index(prior[i], combo[i])}" for i in relevant)
                    cmd = narration(fill(result[combo]))
                    lines.append(f"execute {conds} run {cmd}" if conds else cmd)
                self.f(f"scene/{b['id']}", lines)

    # --- choices
    def build_choices(self):
        dispatch = []
        for cp, ci in self.choice_ids.items():
            row = self.m["choice_points"][cp]
            giver = self.s["choices"][cp]["giver"]
            lines = [narration(fill(row["setup"])),
                     f'tellraw @s {tellraw_json({"text": "What do you do?", "color": "yellow"})}']
            for o in self.options(cp):
                oi = self.opt_index(cp, o["option"])
                code = ci * 10 + oi
                hover = fill(o["why"]) if o["why"] else "Click to choose"
                lines.append("tellraw @s " + tellraw_json(["", {"text": f"  [{oi}] ", "color": "gold"},
                    {"text": fill(o["text"]), "color": "white", "underlined": True,
                     "clickEvent": {"action": "run_command", "value": f"/trigger twd.pick set {code}"},
                     "hoverEvent": {"action": "show_text", "contents": hover}}]))
                dispatch.append(f"execute if score @s twd.pick matches {code} if score @s twd.pending matches {ci} if score @s twd.ch matches {self.num} run function {self.fn(self.opath(cp, o['option']))}")
                # the option itself
                ol = ["scoreboard players set @s twd.pending 0",
                      f"scoreboard players set @s {self.obj(cp)} {oi}",
                      f'tellraw @s {tellraw_json({"text": "> " + fill(o["text"]), "color": "dark_gray", "italic": True})}']
                for e in self.m["effects"].get((cp, o["option"]), []):
                    if e["kind"] == "trust" and e["character"] in NAMES:
                        v = round(float(e["value"]) * 100)
                        ol.append(f"scoreboard players add @s twd.t.{npc_id(e['character'])} {v}")
                        if abs(v) >= 10 and e["character"] in self.npcs:
                            word = "will remember that." if v > 0 else "won't forget that."
                            ol.append(f'tellraw @s {tellraw_json({"text": display(e["character"]) + " " + word, "color": "dark_aqua", "italic": True})}')
                for a in self.s["choices"][cp]["options"].get(o["option"], {}).get("after", []):
                    ol += self.action(a, None)
                ol.append(f"function {self.fn('beat/b' + str(self.choice_beat[cp]))}")
                self.f(self.opath(cp, o['option']), ol)
            lines += [f"scoreboard players set @s twd.pending {ci}", "scoreboard players enable @s twd.pick"]
            self.f(self.ppath(cp), lines)
        self.f("choice/dispatch", dispatch)

    # --- beats
    def build_beats(self):
        talk = {}
        ticks = []
        for i, b in enumerate(self.s["beats"]):
            t = b["trigger"]
            lines = [f"# beat {i}: {b['quest']}",
                     f"scoreboard players set @s twd.stage {i + 1}",
                     "scoreboard players set @s twd.sub 0",
                     "scoreboard players set #done twd.tmp 1",
                     f"advancement grant @s only {NS}:{self.id}/b{i}"]
            if t["type"] == "wave":
                lines += [f"bossbar set {NS}:wave visible false", f"bossbar set {NS}:wave players"]
            if t["type"] == "escape":
                lines += [f"bossbar set {NS}:countdown visible false", f"bossbar set {NS}:countdown players"]
            for a in b["do"]:
                lines += self.action(a, i)
            lines.append(f'tellraw @s {tellraw_json({"text": "Quest updated. Open your quest book to see what is next.", "color": "dark_green"})}'
                         if i + 1 < len(self.s["beats"]) else "")
            self.f(f"beat/b{i}", [l for l in lines if l])
            self.adv[f"{self.id}/b{i}"] = {"criteria": {"done": {"trigger": "minecraft:impossible"}}}
            st = f"scores={{twd.ch={self.num},twd.stage={i}}}"
            if t["type"] == "start":
                # wait 3 seconds after joining so the chat is on screen
                ticks.append(f"scoreboard players add @a[{st}] twd.timer 1")
                ticks.append(f"execute as @a[scores={{twd.ch={self.num},twd.stage={i},twd.timer=60..}}] at @s run function {self.fn(f'beat/b{i}')}")
            elif t["type"] == "talk":
                talk.setdefault(t["npc"], []).append(f"execute if score #done twd.tmp matches 0 if score @s twd.stage matches {i} run function {self.fn(f'beat/b{i}')}")
            elif t["type"] == "choice":
                cp = t["choice"]
                g = self.s["choices"][cp]["giver"]
                talk.setdefault(g, []).append(f"execute if score #done twd.tmp matches 0 if score @s twd.stage matches {i} run function {self.fn(self.ppath(cp))}")
                talk[g].append(f"execute if score @s twd.stage matches {i} run scoreboard players set #done twd.tmp 1")
            elif t["type"] == "ftb":
                self.f(f"ftb/b{i}", [f"execute if score @s twd.ch matches {self.num} if score @s twd.stage matches {i} run function {self.fn(f'beat/b{i}')}"])
            elif t["type"] == "reach":
                site, r = t["site"], t["radius"]
                ticks.append(f"execute as @a[{st}] at @s run function {self.fn(f'check/b{i}')}")
                self.f(f"check/b{i}", self.dist_lines(site) + [
                    f"execute if score @s twd.dx matches ..{r} if score @s twd.dz matches ..{r} run function {self.fn(f'beat/b{i}')}"])
            elif t["type"] == "wave":
                n, r = t["count"], t["radius"]
                ticks.append(f"execute if score #night twd.tmp matches 1 as @a[scores={{twd.ch={self.num},twd.stage={i},twd.sub=0}}] at @s run function {self.fn(f'wave/start_b{i}')}")
                ticks.append(f"execute as @a[scores={{twd.ch={self.num},twd.stage={i},twd.sub=1}}] at @s run function {self.fn(f'wave/tick_b{i}')}")
                import math
                summon = []
                for k in range(n):
                    ang = k * 6.2831853 / n
                    dx, dz = round(r * math.cos(ang)), round(r * math.sin(ang))
                    summon.append(f"execute positioned ~{dx} ~ ~{dz} positioned over motion_blocking_no_leaves run summon minecraft:zombie ~ ~ ~ {{PersistenceRequired:1b,Tags:[\"twd.wave\"]}}")
                self.f(f"wave/start_b{i}", [
                    f'tellraw @s {tellraw_json({"text": "Something is moving in the trees.", "color": "red", "italic": True})}',
                    "playsound minecraft:entity.zombie.ambient hostile @s ~ ~ ~ 1 0.6",
                    *summon,
                    "scoreboard players set @s twd.sub 1",
                    f"bossbar set {NS}:wave max {n}",
                    f"bossbar set {NS}:wave players @s",
                    f"bossbar set {NS}:wave visible true"])
                self.f(f"wave/tick_b{i}", [
                    f"execute store result bossbar {NS}:wave value if entity @e[type=minecraft:zombie,tag=twd.wave]",
                    "scoreboard players set #done twd.tmp 0",
                    f"execute unless entity @e[type=minecraft:zombie,tag=twd.wave] run function {self.fn(f'beat/b{i}')}",
                    f"execute if score #done twd.tmp matches 0 if score #night twd.tmp matches 0 run function {self.fn(f'beat/b{i}')}"])
            elif t["type"] == "escape":
                site, r = t["site"], t["radius"]
                hurt = self.m["outcomes"][t["scene_type"]]["hurt"]
                ticks.append(f"execute as @a[{st}] at @s run function {self.fn(f'check/b{i}')}")
                self.f(f"check/b{i}", self.dist_lines(site) + [
                    "scoreboard players remove @s twd.timer 1",
                    f"execute store result bossbar {NS}:countdown value run scoreboard players get @s twd.timer",
                    "scoreboard players set #done twd.tmp 0",
                    f"execute if score @s twd.dx matches {r + 1}.. run function {self.fn(f'beat/b{i}')}",
                    f"execute if score #done twd.tmp matches 0 if score @s twd.dz matches {r + 1}.. run function {self.fn(f'beat/b{i}')}",
                    f"execute if score #done twd.tmp matches 0 if score @s twd.timer matches ..0 run function {self.fn(f'check/b{i}_blast')}"])
                self.f(f"check/b{i}_blast", [
                    "particle minecraft:explosion_emitter ~ ~ ~ 2 1 2 0 6",
                    "playsound minecraft:entity.generic.explode master @s ~ ~ ~ 1 0.7",
                    "effect give @s minecraft:blindness 4 0 true",
                    "effect give @s minecraft:slowness 30 1 true",
                    "damage @s 1 minecraft:explosion",
                    narration(fill(hurt)),
                    f"function {self.fn(f'beat/b{i}')}"])
        # talk dispatchers, one per NPC
        for k, show in enumerate(self.npcs):
            nid = npc_id(show)
            idle = GENERIC_LINES[k % len(GENERIC_LINES)]
            self.f(f"talk/{nid}", ["scoreboard players set #done twd.tmp 0"] + talk.get(show, []) +
                   [f"execute if score #done twd.tmp matches 0 run {speech(show, idle)}"])
        self.f("tick", ticks)

    def dist_lines(self, site):
        return [
            "execute store result score @s twd.dx run data get entity @s Pos[0]",
            "execute store result score @s twd.dz run data get entity @s Pos[2]",
            f"scoreboard players operation @s twd.dx -= @s twd.{site}.x",
            f"scoreboard players operation @s twd.dz -= @s twd.{site}.z",
            "execute if score @s twd.dx matches ..-1 run scoreboard players operation @s twd.dx *= #-1 twd.tmp",
            "execute if score @s twd.dz matches ..-1 run scoreboard players operation @s twd.dz *= #-1 twd.tmp",
        ]

    def build_init(self):
        arr = self.m["arrivals"][(self.s["join_point"], self.s["arrival"])]
        close = [n.strip() for n in arr["close_to"].split(",") if n.strip()]
        lines = []
        for show in self.npcs:
            v = self.s["trust"]["close"] if show in close else self.s["trust"]["others"]
            lines.append(f"scoreboard players set @s twd.t.{npc_id(show)} {v}")
        for cp in self.s["choices"]:
            lines.append(f"scoreboard players set @s {self.obj(cp)} 0")
        self.f("init", lines)
        self.adv[f"{self.id}/complete"] = {"criteria": {"done": {"trigger": "minecraft:impossible"}}}

    def objectives(self):
        obj = [self.obj(cp) for cp in self.s["choices"]]
        obj += [f"twd.t.{npc_id(n)}" for n in self.npcs]
        obj += [f"twd.{s}.{a}" for s in self.sites for a in "xz"]
        return obj

    def build(self):
        self.build_npcs()
        self.build_sites()
        self.build_scenes()
        self.build_choices()
        self.build_beats()
        self.build_init()
        return self

    # --- FTB Quests
    def ftb_snbt(self):
        quests = []
        prev = None
        for i, b in enumerate(self.s["beats"]):
            qid = hexid(self.id, "quest", b["id"])
            t = b["trigger"]
            if t["type"] == "ftb":
                tasks = [{"id": hexid(self.id, b["id"], "task", str(k)), "type": "item", "item": tk["item"],
                          "count": tk["count"], "title": tk.get("title", "")} for k, tk in enumerate(t["tasks"])]
            else:
                tasks = [{"id": hexid(self.id, b["id"], "task"), "type": "advancement",
                          "advancement": f"{NS}:{self.id}/b{i}", "criterion": ""}]
            rewards = [{"id": hexid(self.id, b["id"], "reward", str(k)), "type": "item", "item": r["item"],
                        "count": r["count"], "nbt": r.get("nbt")} for k, r in enumerate(b.get("rewards", []))]
            if t["type"] == "ftb":
                rewards.append({"id": hexid(self.id, b["id"], "cmd"), "type": "command",
                                "command": f"/execute as {{p}} at {{p}} run function {self.fn(f'ftb/b{i}')}"})
            x = (i % 6) * 2.0 if (i // 6) % 2 == 0 else (5 - i % 6) * 2.0
            y = (i // 6) * 2.0
            quests.append({"id": qid, "title": b["quest"], "description": b["description"], "x": x, "y": y,
                           "deps": [prev] if prev else [], "tasks": tasks, "rewards": rewards})
            prev = qid
        return render_chapter(self.id, self.num, self.s["title"], self.s["subtitle"], self.s["icon"], quests)


def snbt_str(s):
    return json.dumps(s, ensure_ascii=False)


def snbt_item(item, nbt=None):
    if item.startswith("#"):
        return snbt_str(item)
    tag = f", tag: {nbt}" if nbt else ""
    return "{ Count: 1b, id: %s%s }" % (snbt_str(item), tag)


def render_chapter(cid, num, title, subtitle, icon, quests):
    out = ["{", f"\tdefault_hide_dependency_lines: false", f"\tdefault_quest_shape: \"\"",
           f"\tfilename: \"{cid}\"", "\tgroup: \"\"", f"\ticon: {snbt_str(icon)}",
           f"\tid: \"{hexid(cid, 'chapter')}\"", f"\torder_index: {num - 1}", "\tquest_links: [ ]", "\tquests: ["]
    for q in quests:
        out.append("\t\t{")
        out.append(f"\t\t\tdependencies: [{', '.join(snbt_str(d) for d in q['deps'])}]")
        out.append(f"\t\t\tdescription: [{snbt_str(q['description'])}]")
        out.append(f"\t\t\tid: \"{q['id']}\"")
        out.append("\t\t\trewards: [")
        for r in q["rewards"]:
            if r["type"] == "item":
                out.append(f"\t\t\t\t{{ count: {r['count']}, id: \"{r['id']}\", item: {snbt_item(r['item'], r.get('nbt'))}, type: \"item\" }}")
            else:
                out.append(f"\t\t\t\t{{ command: {snbt_str(r['command'])}, id: \"{r['id']}\", player_command: false, silent: true, type: \"command\", auto: \"enabled\" }}")
        out.append("\t\t\t]")
        out.append("\t\t\ttasks: [")
        for t in q["tasks"]:
            if t["type"] == "item":
                out.append(f"\t\t\t\t{{ count: {t['count']}L, id: \"{t['id']}\", item: {snbt_item(t['item'])}, title: {snbt_str(t['title'])}, type: \"item\" }}")
            else:
                out.append(f"\t\t\t\t{{ advancement: \"{t['advancement']}\", criterion: \"\", id: \"{t['id']}\", type: \"advancement\" }}")
        out.append("\t\t\t]")
        out.append(f"\t\t\ttitle: {snbt_str(q['title'])}")
        out.append(f"\t\t\tx: {q['x']}d")
        out.append(f"\t\t\ty: {q['y']}d")
        out.append("\t\t}")
    out += ["\t]", f"\tsubtitle: [{snbt_str(subtitle)}]", f"\ttitle: {snbt_str(title)}", "}"]
    return "\n".join(out) + "\n"


# ---------- whole datapack ----------

def build_all():
    model = load_model()
    chapters = [Chapter(json.loads(p.read_text()), model).build()
                for p in sorted((ROOT / "data" / "chapters").glob("ch*.json"))]

    files = {}
    adv = {}
    objectives = ["twd.ch", "twd.stage", "twd.sub", "twd.pending", "twd.timer", "twd.dx", "twd.dz", "twd.tmp"]
    for ch in chapters:
        files.update(ch.files)
        adv.update(ch.adv)
        objectives += [o for o in ch.objectives() if o not in objectives]

    # NPC talk advancements and global dispatch (an NPC can appear in several chapters)
    npc_chapters = {}
    for ch in chapters:
        for n in ch.npcs:
            npc_chapters.setdefault(npc_id(n), []).append(ch)
    for nid, chs in npc_chapters.items():
        adv[f"talk/{nid}"] = {
            "criteria": {"talk": {"trigger": "minecraft:player_interacted_with_entity", "conditions": {"entity": [
                {"condition": "minecraft:entity_properties", "entity": "this",
                 "predicate": {"type": "minecraft:interaction", "nbt": "{Tags:[\"twd.talk.%s\"]}" % nid}}]}}},
            "rewards": {"function": f"{NS}:talk/{nid}"}}
        files[f"functions/talk/{nid}.mcfunction"] = "\n".join(
            [f"advancement revoke @s only {NS}:talk/{nid}"] +
            [f"execute if score @s twd.ch matches {c.num} run function {NS}:{c.id}/talk/{nid}" for c in chs]) + "\n"

    load = [f"scoreboard objectives add {o} dummy" for o in objectives if o != "twd.pick"]
    load += ["scoreboard objectives add twd.pick trigger",
             "scoreboard players set #-1 twd.tmp -1",
             f"bossbar add {NS}:wave {json.dumps({'text': 'Walkers', 'color': 'red'})}",
             f"bossbar set {NS}:wave color red",
             f"bossbar add {NS}:countdown {json.dumps({'text': 'Time until the building burns', 'color': 'yellow'})}",
             f"bossbar set {NS}:countdown color yellow"]
    files["functions/load.mcfunction"] = "\n".join(load) + "\n"
    tick = ["execute store result score #time twd.tmp run time query daytime",
            "scoreboard players set #night twd.tmp 0",
            "execute if score #time twd.tmp matches 13000..22999 run scoreboard players set #night twd.tmp 1",
            "execute as @a unless score @s twd.ch matches 1.. run function twd:player/init",
            "execute as @a[scores={twd.pick=1..}] run function twd:player/pick"]
    tick += [f"function {NS}:{c.id}/tick" for c in chapters]
    files["functions/tick.mcfunction"] = "\n".join(tick) + "\n"
    files["functions/player/init.mcfunction"] = "\n".join(
        ["scoreboard players set @s twd.ch 1", "scoreboard players set @s twd.stage 0", "scoreboard players set @s twd.sub 0",
         "scoreboard players set @s twd.pending 0", "scoreboard players set @s twd.timer 0", "scoreboard players enable @s twd.pick"] +
        [f"function {NS}:{c.id}/init" for c in chapters] + [f"function #{NS}:map_start"]) + "\n"
    files["functions/player/pick.mcfunction"] = "\n".join(
        [f"function {NS}:{c.id}/choice/dispatch" for c in chapters] +
        ["scoreboard players set @s twd.pick 0", "scoreboard players enable @s twd.pick"]) + "\n"
    # admin helpers
    files["functions/admin/reset_me.mcfunction"] = "\n".join([
        "kill @e[tag=twd.npc]", "kill @e[tag=twd.wave]", f"bossbar set {NS}:wave visible false", f"bossbar set {NS}:countdown visible false",
        "scoreboard players reset @s twd.ch",
        *[f"advancement revoke @s only {NS}:{k}" for k in adv if not k.startswith("talk/")],
        'tellraw @s {"text":"Story progress reset. The story starts again next tick.","color":"green"}']) + "\n"
    for c in chapters:
        for s in c.sites:
            files[f"functions/admin/site_{s}_here.mcfunction"] = f"function {NS}:{c.id}/site/{s}/here\n"
    files["functions/admin/skip_beat.mcfunction"] = "\n".join(
        [f"execute if score @s twd.ch matches {c.num} if score @s twd.stage matches {i} run function {NS}:{c.id}/beat/b{i}"
         for c in chapters for i in reversed(range(len(c.s["beats"])))]) + "\n"
    # the skip runs every matching line in reverse order so one call only advances one beat
    for p, j in adv.items():
        files[f"advancements/{p}.json"] = json.dumps(j, indent=2) + "\n"

    # write datapack
    if OUT_DP.exists():
        shutil.rmtree(OUT_DP)
    for p, text in files.items():
        dst = OUT_DP / "data" / NS / p
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text, encoding="utf-8")
    tags = OUT_DP / "data" / "minecraft" / "tags" / "functions"
    tags.mkdir(parents=True, exist_ok=True)
    (tags / "load.json").write_text(json.dumps({"values": [f"{NS}:load"]}) + "\n")
    (tags / "tick.json").write_text(json.dumps({"values": [f"{NS}:tick"]}) + "\n")
    # empty hooks the map datapacks (tools/mapgen) add to: story sites and the start point on a built map
    mt = OUT_DP / "data" / NS / "tags" / "functions"
    (mt / "map_site").mkdir(parents=True, exist_ok=True)
    for c in chapters:
        for s in c.sites:
            (mt / "map_site" / f"{s}.json").write_text(json.dumps({"values": []}) + "\n")
    (mt / "map_start.json").write_text(json.dumps({"values": []}) + "\n")
    (OUT_DP / "pack.mcmeta").write_text(json.dumps({"pack": {"pack_format": PACK_FORMAT_DATA,
        "description": "After the Turn: story, NPCs and quests (generated)"}}, indent=2) + "\n")

    # pack overrides: KubeJS loads kubejs/data/ as a global datapack
    kj = OUT_PACK / "kubejs" / "data"
    if kj.exists():
        shutil.rmtree(kj)
    shutil.copytree(OUT_DP / "data", kj)
    q = OUT_PACK / "config" / "ftbquests" / "quests" / "chapters"
    if q.exists():
        shutil.rmtree(q)
    q.mkdir(parents=True)
    for c in chapters:
        (q / f"{c.id}.snbt").write_text(c.ftb_snbt(), encoding="utf-8")
    rp_src, rp_dst = ROOT / "resourcepack" / "twd_resources", OUT_PACK / "resourcepacks" / "twd_resources"
    if rp_dst.exists():
        shutil.rmtree(rp_dst)
    shutil.copytree(rp_src, rp_dst)
    return chapters


# ---------- checks ----------

def leak_check():
    """No show character name or show-specific term may appear in anything that ships."""
    words = set()
    for r in NAMES.values():
        words.add(r["show"])
        words.update(r["show_full"].split())
    words.update(t["show_term"] for t in TERMS)
    words -= {"the", "The"}
    pat = re.compile(r"(?<![\w-])(" + "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True)) + r")(?![\w-])")
    pat_ci = re.compile(r"(?<![a-z])(" + "|".join(re.escape(w.lower()) for w in sorted(words, key=len, reverse=True) if len(w) > 3) + r")(?![a-z])")
    problems = []
    for base in (OUT_DP, OUT_PACK, ROOT / "resourcepack"):
        for p in base.rglob("*"):
            if p.is_file() and p.suffix in (".mcfunction", ".json", ".snbt", ".txt", ".mcmeta", ".properties", ".lang"):
                rel = str(p.relative_to(base))
                for m in pat_ci.finditer(rel):
                    problems.append(f"{p.relative_to(ROOT)}: file path contains '{m.group(1)}'")
                for ln, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                    for m in pat.finditer(line):
                        problems.append(f"{p.relative_to(ROOT)}:{ln}: '{m.group(1)}'")
    return problems


def zip_dir(src, dst, prefix=""):
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(src.rglob("*")):
            if p.is_file():
                z.write(p, prefix + str(p.relative_to(src)))


def package():
    DIST.mkdir(exist_ok=True)
    zip_dir(OUT_DP, DIST / "twd_story_datapack.zip")
    zip_dir(ROOT / "resourcepack" / "twd_resources", DIST / "twd_resources.zip")
    manifest = json.loads((ROOT / "pack" / "manifest.json").read_text())
    with zipfile.ZipFile(DIST / f"after-the-turn-{manifest['version']}-curseforge.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.write(ROOT / "pack" / "manifest.json", "manifest.json")
        z.write(ROOT / "pack" / "modlist.html", "modlist.html")
        for p in sorted(OUT_PACK.rglob("*")):
            if p.is_file():
                z.write(p, "overrides/" + str(p.relative_to(OUT_PACK)))


if __name__ == "__main__":
    chs = build_all()
    leaks = leak_check()
    if leaks:
        print("Show names found in generated files:")
        print("\n".join(leaks[:50]))
        sys.exit(1)
    package()
    n = sum(len(c.files) for c in chs)
    print(f"Built {len(chs)} chapter(s), {n} functions; no show names in the output. Zips are in dist/.")
