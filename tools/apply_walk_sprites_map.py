"""把地图事件里写死的旧行走图（AE86_C1..C6）换成新的 Q 版。

只换 AE86_C*，不动 DF_* / !Chest / !Door 等系统素材。
"""

import io
import json
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

total = 0
for p in sorted(Path("data").glob("Map[0-9][0-9][0-9].json")):
    data = json.load(io.open(p, encoding="utf-8"))
    changed = False

    for ev in data.get("events") or []:
        if not ev:
            continue
        for pg in ev["pages"]:
            img = pg.get("image") or {}
            name = img.get("characterName", "")
            if name.startswith("AE86_C") and name[-1].isdigit():
                idx = name[-1]
                new_name = f"AE86_Q{idx}"
                img["characterName"] = new_name
                changed = True
                total += 1
                print(f"  {p.name} {ev['name']}: {name}:{img.get('characterIndex')} -> {new_name}")

    if changed:
        io.open(p, "w", encoding="utf-8", newline="\n").write(
            json.dumps(data, ensure_ascii=False, separators=(",", ":")))

print(f"\n共替换 {total} 处")