"""修女：战前多一段「摘下蒙眼布」，用上 Nun_Bust_Open。

设定：她对外一直戴蒙眼布，因为「看」会让她变成别的东西。
被逼到一定程度才摘。
"""

import io
import json

MAP = "data/Map004.json"

# 插在「只有你——会被留下来。」之后
BLOCK = [
    {"code": 355, "indent": 0, "parameters": ["AE86.setPortrait('Nun_Bust_Open');"]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]},
    {"code": 401, "indent": 0, "parameters": ["她伸手，把布摘了。"]},
    {"code": 230, "indent": 0, "parameters": [40]},
    {"code": 101, "indent": 0, "parameters": ["AE86_1", 4, 0, 2, "小小薇"]},
    {"code": 401, "indent": 0, "parameters": ["……眼睛。"]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, "祝祝修女"]},
    {"code": 401, "indent": 0, "parameters": ["很好看吧。"]},
    {"code": 401, "indent": 0, "parameters": ["教会说，这是「看见」的代价。"]},
    {"code": 230, "indent": 0, "parameters": [30]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, "祝祝修女"]},
    {"code": 401, "indent": 0, "parameters": ["所以我一直蒙着。"]},
    {"code": 401, "indent": 0, "parameters": ["现在不用了。"]},
    {"code": 230, "indent": 0, "parameters": [30]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, "祝祝修女"]},
    {"code": 401, "indent": 0, "parameters": ["反正——"]},
    {"code": 401, "indent": 0, "parameters": ["你会是最后一个看见我的人。"]},
]


def main() -> int:
    with io.open(MAP, encoding="utf-8") as f:
        data = json.load(f)

    ev = next((e for e in data["events"] if e and e.get("name") == "祝祝修女"), None)
    if ev is None:
        print("找不到修女")
        return 1

    lst = ev["pages"][0]["list"]
    if any(c["code"] == 355 and "Nun_Bust_Open" in str(c["parameters"]) for c in lst):
        print("已存在，跳过")
        return 0

    # 找「只有你——会被留下来。」之后
    idx = None
    for i, c in enumerate(lst):
        if c["code"] == 401 and c["parameters"] and "会被留下来" in c["parameters"][0]:
            idx = i + 1
            break
    if idx is None:
        # 退而求其次：插在 301 之前
        idx = next((i for i, c in enumerate(lst) if c["code"] == 301), None)
    if idx is None:
        print("找不到插入点")
        return 1

    lst[idx:idx] = BLOCK
    print(f"插入 {len(BLOCK)} 条（位置 {idx}）")

    with io.open(MAP, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())