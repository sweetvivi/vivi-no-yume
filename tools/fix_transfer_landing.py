"""修主线传送的落点冲突。

问题：
- M004「回洞窟」→ M003 (12,2)，但 M003 的「前往前哨」也在 (12,2) → 会立刻弹回
- M006 传送到 M005 (6,4)，M005 的「回前哨」在 (6,9)，不冲突
- M007「回现代层」→ M006 (12,4)，M006「前往未来层」在 (12,2)，还是有点近

修法：把落点挪开，不要正对传送事件。
"""

import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# (地图文件, 事件名, 新落点 mapId, x, y)
FIXES = [
    # M004 回洞窟 → 落在洞窟入口下方，不要落在「前往前哨」上
    ("data/Map004.json", "回洞窟", 3, 12, 3),
    # M007 回现代层 → 落在现代层入口下方
    ("data/Map007.json", "回现代层", 6, 12, 5),
    # M006 回来 → 落在传送门厅入口下方
    ("data/Map006.json", "回来", 5, 6, 5),
    # M005 回前哨 → 落点往下挪
    ("data/Map005.json", "回前哨", 4, 9, 4),
]


def main() -> int:
    for path, evname, tmap, tx, ty in FIXES:
        with io.open(path, encoding="utf-8") as f:
            data = json.load(f)

        ev = next((e for e in data["events"] if e and e.get("name") == evname), None)
        if ev is None:
            print(f"  跳过 {evname}")
            continue

        changed = False
        for pg in ev["pages"]:
            for c in pg["list"]:
                if c["code"] == 201:
                    old = c["parameters"][1:4]
                    c["parameters"][1] = tmap
                    c["parameters"][2] = tx
                    c["parameters"][3] = ty
                    print(f"  {evname}: M{old[0]:03d}({old[1]},{old[2]}) -> "
                          f"M{tmap:03d}({tx},{ty})")
                    changed = True

        if changed:
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())