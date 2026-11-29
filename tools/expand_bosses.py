"""科学家和超级AI各加一段，用上 Scientist_Full / AI_Full。

重点：给这两个 Boss 一点「人味」，别只是功能性反派。
"""

import io
import json

# === 科学家（现代层）===
SCI_MAP = "data/Map006.json"

SCI_BLOCK = [
    {"code": 355, "indent": 0, "parameters": ["AE86.setPortrait('Scientist_Full');"]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]},
    {"code": 401, "indent": 0, "parameters": ["她在台子边上坐下。"]},
    {"code": 401, "indent": 0, "parameters": ["白大褂的角沾了一点东西。"]},
    {"code": 230, "indent": 0, "parameters": [30]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, "科学家"]},
    {"code": 401, "indent": 0, "parameters": ["你以为我是疯子。"]},
    {"code": 401, "indent": 0, "parameters": ["也许吧。"]},
    {"code": 230, "indent": 0, "parameters": [30]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, "科学家"]},
    {"code": 401, "indent": 0, "parameters": ["但我以前也有一条走廊要走。"]},
    {"code": 401, "indent": 0, "parameters": ["走完了，就到这儿了。"]},
    {"code": 230, "indent": 0, "parameters": [40]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, "科学家"]},
    {"code": 401, "indent": 0, "parameters": ["所以我在这儿做实验。"]},
    {"code": 401, "indent": 0, "parameters": ["至少有事情做。"]},
    {"code": 355, "indent": 0, "parameters": ["AE86.setPortrait('Scientist_Bust');"]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, "科学家"]},
    {"code": 401, "indent": 0, "parameters": ["来。"]},
    {"code": 401, "indent": 0, "parameters": ["让我看看你能走多远。"]},
]

# === 超级AI（未来层）===
AI_MAP = "data/Map007.json"

AI_BLOCK = [
    {"code": 355, "indent": 0, "parameters": ["AE86.setPortrait('AI_Full');"]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]},
    {"code": 401, "indent": 0, "parameters": ["整个空间亮了一下。"]},
    {"code": 401, "indent": 0, "parameters": ["不是灯。"]},
    {"code": 401, "indent": 0, "parameters": ["是「它」在看。"]},
    {"code": 230, "indent": 0, "parameters": [40]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, "超级AI"]},
    {"code": 401, "indent": 0, "parameters": ["第四十八次。"]},
    {"code": 101, "indent": 0, "parameters": ["AE86_1", 4, 0, 2, "小小薇"]},
    {"code": 401, "indent": 0, "parameters": ["……什么？"]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, "超级AI"]},
    {"code": 401, "indent": 0, "parameters": ["我数过。"]},
    {"code": 401, "indent": 0, "parameters": ["每一个走到这里的人，都问过同一个问题。"]},
    {"code": 230, "indent": 0, "parameters": [30]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, "超级AI"]},
    {"code": 401, "indent": 0, "parameters": ["「为什么。」"]},
    {"code": 230, "indent": 0, "parameters": [40]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, "超级AI"]},
    {"code": 401, "indent": 0, "parameters": ["我给不出答案。"]},
    {"code": 401, "indent": 0, "parameters": ["但我可以给出数值。"]},
    {"code": 355, "indent": 0, "parameters": ["AE86.setPortrait('AI_Bust');"]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, "超级AI"]},
    {"code": 401, "indent": 0, "parameters": ["让我看看你的。"]},
]

JOBS = [
    (SCI_MAP, "科学家", SCI_BLOCK, "让我看看你能走多远" if False else None),
    (AI_MAP, "超级AI", AI_BLOCK, None),
]


def main() -> int:
    for path, evname, block, _ in JOBS:
        with io.open(path, encoding="utf-8") as f:
            data = json.load(f)

        ev = next((e for e in data["events"] if e and e.get("name") == evname), None)
        if ev is None:
            print(f"  找不到 {evname}")
            continue

        lst = ev["pages"][0]["list"]
        if any(c["code"] == 355 and "setPortrait" in str(c["parameters"]) for c in lst):
            print(f"  {evname}: 已有立绘，跳过")
            continue

        idx = next((i for i, c in enumerate(lst) if c["code"] == 301), None)
        if idx is None:
            print(f"  {evname}: 没找到 301")
            continue

        lst[idx:idx] = block
        print(f"  {evname}: 插入 {len(block)} 条")

        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())