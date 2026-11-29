"""变量 13（已救回人数）从未被写入 —— 这是个真 bug。

影响：
1. 第二个结局版本（救人不足 3 人）永远触发
2. 位面之外 5 人的进度对话永远不变
3. 集会事件永远不显示

修法：在每次净化成功（加入队伍）后，变量 13 +1。
阿文(6)、花咲(7)、白柚(18)、喵神(25) 加入时加。
"""

import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# (地图, 事件名, 加入的 actorId)
JOBS = [
    ("data/Map003.json", "阿文", 6),
    ("data/Map003.json", "花咲", 7),
    ("data/Map006.json", "白柚", 18),
    ("data/Map007.json", "喵神", 25),
]


def main() -> int:
    cache = {}

    def load(p):
        if p not in cache:
            with io.open(p, encoding="utf-8") as f:
                cache[p] = json.load(f)
        return cache[p]

    for path, evname, actor_id in JOBS:
        data = load(path)
        ev = next((e for e in data["events"] if e and e.get("name") == evname), None)
        if ev is None:
            print(f"  跳过 {evname}")
            continue

        # 找 129（加入队伍）
        pg = None
        idx = None
        for page in ev["pages"]:
            for i, c in enumerate(page["list"]):
                if c["code"] == 129 and c["parameters"][0] == actor_id:
                    pg = page
                    idx = i
                    break
            if pg:
                break

        if pg is None:
            print(f"  {evname}: 找不到 129")
            continue

        # 检查是否已加
        if any(c["code"] == 122 and c["parameters"][0] == 13 for c in pg["list"]):
            print(f"  {evname}: 已有 122")
            continue

        # 在 129 之后插 122（变量13 +1）
        pg["list"].insert(idx + 1, {
            "code": 122,
            "indent": pg["list"][idx]["indent"],
            "parameters": [13, 13, 0, 0, 1],  # 变量13..13, 操作=add(0), 操作数类型=常量(0), 值=1
        })
        print(f"  {evname}: 129 后加 变量13+1")

    for p, data in cache.items():
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())