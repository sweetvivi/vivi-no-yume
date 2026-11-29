"""给梦境加一段中间情节，用上 ViviPJ_Fear / ViviPJ_Shy。

插在「只是个白色的东西。」之后、「我知道这是个梦。」之前。
"""

import io
import json

MAP = "data/Map011.json"

BLOCK = [
    {"code": 355, "indent": 0, "parameters": ["AE86.setPortrait('ViviPJ_Fear');"]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]},
    {"code": 401, "indent": 0, "parameters": ["你走过去。"]},
    {"code": 401, "indent": 0, "parameters": ["窗户没有玻璃。"]},
    {"code": 401, "indent": 0, "parameters": ["伸手出去，摸到的还是白的。"]},
    {"code": 230, "indent": 0, "parameters": [30]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]},
    {"code": 401, "indent": 0, "parameters": ["（不是外面白。）"]},
    {"code": 401, "indent": 0, "parameters": ["（是外面没有东西。）"]},
    {"code": 230, "indent": 0, "parameters": [40]},
    {"code": 355, "indent": 0, "parameters": ["AE86.setPortrait('ViviPJ_Shy');"]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]},
    {"code": 401, "indent": 0, "parameters": ["你低头看了一眼自己。"]},
    {"code": 401, "indent": 0, "parameters": ["睡衣。"]},
    {"code": 401, "indent": 0, "parameters": ["在家里穿的那件。"]},
    {"code": 230, "indent": 0, "parameters": [30]},
    {"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]},
    {"code": 401, "indent": 0, "parameters": ["（为什么会穿着这个。）"]},
    {"code": 230, "indent": 0, "parameters": [30]},
]


def main() -> int:
    with io.open(MAP, encoding="utf-8") as f:
        data = json.load(f)

    ev = next(e for e in data["events"] if e and e.get("name") == "梦·开场")
    lst = ev["pages"][0]["list"]

    if any(c["code"] == 355 and "ViviPJ_Fear" in str(c["parameters"]) for c in lst):
        print("已存在，跳过")
        return 0

    # 找到「只是个白色的东西。」的位置，插在它后面
    idx = None
    for i, c in enumerate(lst):
        if c["code"] == 401 and c["parameters"] and "只是个白色的东西" in c["parameters"][0]:
            idx = i + 1
            break

    if idx is None:
        print("没找到插入点")
        return 1

    lst[idx:idx] = BLOCK
    print(f"插入 {len(BLOCK)} 条（位置 {idx}）")

    with io.open(MAP, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())