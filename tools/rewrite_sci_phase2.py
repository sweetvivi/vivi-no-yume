"""按 CG_B_02b 的实际画面重写科学家第二阶段文本。

画面：薇薇被泡在粉色培养罐里（剪影），科学家拿着烧瓶站在旁边。
"""

import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

NEW_LINES = [
    "（罐子里是温的。）",
    "（比体温高一点。）",
    "（液体很稠，抬手要费点力气。）",
    "",
    "（玻璃外面，她在看。）",
    "（手里拿着一只烧瓶。）",
    "（粉色的。）",
    "",
    "科学家：别看它。",
    "科学家：看它会让它长得更快。",
    "",
    "（已经晚了。）",
    "（你已经在看了。）",
    "",
    "科学家：没关系。",
    "科学家：反正你也会习惯的。",
    "科学家：前面几个都习惯了。",
    "",
    "（她把烧瓶举高了一点。）",
    "（对着灯看。）",
    "（像是欣赏什么有趣的东西。）",
    "",
    "科学家：记录上要写一句。",
    "科学家：第四十九号，反应良好。",
]

def line(text):
    out = []
    for key in ("科学家", "修女", "超级AI", "观者", "小冰"):
        if text.startswith(key + "："):
            name = "祝祝修女" if key == "修女" else key
            out.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, name]})
            out.append({"code": 401, "indent": 0, "parameters": [text[len(key) + 1:]]})
            return out
    out.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]})
    out.append({"code": 401, "indent": 0, "parameters": [text]})
    return out


def main() -> int:
    with io.open("data/CommonEvents.json", encoding="utf-8") as f:
        ces = json.load(f)

    for ce in ces:
        if not ce or ce["id"] != 6:
            continue
        lst = ce["list"]

        # 找 CG_B_02b 的 231
        i231 = None
        for i, c in enumerate(lst):
            if c["code"] == 231 and "CG_B_02b" in str(c["parameters"]):
                i231 = i
                break
        if i231 is None:
            print("找不到 CG_B_02b")
            return 1

        # 找这个 231 之后的下一个 235
        i235 = next((i for i in range(i231, len(lst)) if lst[i]["code"] == 235), None)
        if i235 is None:
            print("找不到配对的 235")
            return 1

        # 保留 231 和 230，替换中间的台词
        head = lst[:i231 + 2]   # 231 + 230
        tail = lst[i235:]       # 235 及之后

        body = []
        for t in NEW_LINES:
            if t == "":
                body.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]})
                body.append({"code": 401, "indent": 0, "parameters": [" "]})
            else:
                body.extend(line(t))

        ce["list"] = head + body + tail
        print(f"CE6: CG_B_02b 文本替换（{len(body)} 条）")

    with io.open("data/CommonEvents.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(ces, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())