"""把生成的 Q 版行走图接进游戏。

映射：
- AE86_Q1..Q5 → 41 个角色（按脸图顺序）
- 保持原有 DLC 行走图作为备选（不改地图事件，只改 Actor）

规则：
  actor id 1..41 对应 face AE86_1:0 ... AE86_6:0
  sheet = AE86_Q{((id-1)//8)+1}
  index = (id-1) % 8
"""

import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

with io.open("data/Actors.json", encoding="utf-8") as f:
    actors = json.load(f)

# 脸图顺序 = actor id 顺序（1..41）
n = 0
for a in actors:
    if not a:
        continue
    aid = a["id"]
    if aid > 41:
        continue
    sheet_idx = (aid - 1) // 8 + 1
    char_idx = (aid - 1) % 8
    new_name = f"AE86_Q{sheet_idx}"
    old = f"{a.get('characterName')}:{a.get('characterIndex')}"
    a["characterName"] = new_name
    a["characterIndex"] = char_idx
    print(f"  {aid:2d} {a['name']:<12} {old} -> {new_name}:{char_idx}")
    n += 1

with io.open("data/Actors.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(actors, f, ensure_ascii=False, separators=(",", ":"))

print(f"\n更新 {n} 个角色")