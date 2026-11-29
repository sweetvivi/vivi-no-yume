"""只给 Boss 战开 canLose（其他战斗保持 false）。"""

import io
import json
from pathlib import Path

BOSS = {
    ("Map004.json", "祝祝修女"),
    ("Map006.json", "科学家"),
    ("Map007.json", "超级AI"),
    ("Map008.json", "小冰"),
    ("Map009.json", "观者"),
}

total = 0
for p in sorted(Path("data").glob("Map[0-9][0-9][0-9].json")):
    data = json.load(io.open(p, encoding="utf-8"))
    changed = False
    for ev in data["events"]:
        if not ev:
            continue
        is_boss = (p.name, ev["name"]) in BOSS
        for pg in ev["pages"]:
            for c in pg["list"]:
                if c["code"] != 301 or len(c["parameters"]) < 4:
                    continue
                want = is_boss
                if c["parameters"][3] != want:
                    c["parameters"][3] = want
                    print(f"  {p.name} {ev['name']}: canLose -> {want}")
                    total += 1
                    changed = True
    if changed:
        io.open(p, "w", encoding="utf-8", newline="\n").write(
            json.dumps(data, ensure_ascii=False, separators=(",", ":")))

print(f"共改 {total}")
