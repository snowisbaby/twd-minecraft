#!/usr/bin/env python3
"""Static checks on the generated datapack and quest files (no Minecraft needed).

- every `function twd:...` call and advancement reward points at a function that exists
- every tellraw/title text component is valid JSON
- every advancement file is valid JSON and every `advancement grant/revoke` names one that exists
- brackets and quotes balance in summon NBT and in the FTB Quests SNBT
- every scoreboard objective used is created in load.mcfunction
- every quest's advancement task names an advancement that exists

Run after tools/build.py:  python3 tools/check.py
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DP = ROOT / "build" / "datapack" / "twd_story" / "data"
problems = []

funcs = {f"twd:{p.relative_to(DP / 'twd' / 'functions').with_suffix('').as_posix()}"
         for p in (DP / "twd" / "functions").rglob("*.mcfunction")}
advs = {f"twd:{p.relative_to(DP / 'twd' / 'advancements').with_suffix('').as_posix()}"
        for p in (DP / "twd" / "advancements").rglob("*.json")}
load = (DP / "twd" / "functions" / "load.mcfunction").read_text()
objectives = set(re.findall(r"scoreboard objectives add (\S+)", load))


def balanced(s):
    stack, q, esc = [], None, False
    pairs = {"}": "{", "]": "["}
    for ch in s:
        if q:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == q:
                q = None
            continue
        if ch in "\"'":
            q = ch
        elif ch in "{[":
            stack.append(ch)
        elif ch in "}]":
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack and q is None


for p in (DP / "twd" / "functions").rglob("*.mcfunction"):
    for ln, line in enumerate(p.read_text().splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        where = f"{p.relative_to(ROOT)}:{ln}"
        for f in re.findall(r"function (twd:[\w/]+)", line):
            if f not in funcs:
                problems.append(f"{where}: missing function {f}")
        for a in re.findall(r"advancement (?:grant|revoke) @s only (twd:[\w/]+)", line):
            if a not in advs:
                problems.append(f"{where}: missing advancement {a}")
        for o in re.findall(r"(?:score @s|players (?:set|add|remove|reset|enable|operation) \S+) (twd\.[\w.]+)", line):
            if o not in objectives:
                problems.append(f"{where}: objective {o} is never created")
        for o in re.findall(r"scores=\{([^}]*)\}", line):
            for kv in o.split(","):
                if kv.split("=")[0] not in objectives:
                    problems.append(f"{where}: objective {kv.split('=')[0]} is never created")
        m = re.search(r"(?:tellraw @s|title @s (?:title|subtitle)) (.*)$", line)
        if m:
            try:
                json.loads(m.group(1))
            except json.JSONDecodeError as e:
                problems.append(f"{where}: bad JSON text: {e}")
        if not balanced(line):
            problems.append(f"{where}: unbalanced brackets or quotes")
        if "return run" in line:
            problems.append(f"{where}: 'return run' needs 1.20.2+")

for p in (DP / "twd" / "advancements").rglob("*.json"):
    try:
        j = json.loads(p.read_text())
        r = j.get("rewards", {}).get("function")
        if r and r not in funcs:
            problems.append(f"{p.relative_to(ROOT)}: reward function {r} missing")
    except json.JSONDecodeError as e:
        problems.append(f"{p.relative_to(ROOT)}: {e}")

for p in (ROOT / "pack" / "overrides" / "config" / "ftbquests").rglob("*.snbt"):
    s = p.read_text()
    if not balanced(s):
        problems.append(f"{p.relative_to(ROOT)}: unbalanced SNBT")
    for a in re.findall(r'advancement: "([^"]+)"', s):
        if a not in advs:
            problems.append(f"{p.relative_to(ROOT)}: quest task names missing advancement {a}")
    for f in re.findall(r"run function (twd:[\w/]+)", s):
        if f not in funcs:
            problems.append(f"{p.relative_to(ROOT)}: command reward calls missing function {f}")
    ids = re.findall(r'\bid: "([0-9A-F]{16})"', s)
    if len(ids) != len(set(ids)):
        problems.append(f"{p.relative_to(ROOT)}: duplicate quest ids")

if problems:
    print("\n".join(problems))
    sys.exit(1)
print(f"OK: {len(funcs)} functions, {len(advs)} advancements, {len(objectives)} objectives checked.")
