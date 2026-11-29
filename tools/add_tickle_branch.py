"""给超级AI 战败加「选择分支」：挣扎 → 挠痒线；不动 → 洗脑线。

结构：
    提示「（手腕还能动一点。）」
    选项：挣扎 / 不动
      挣扎 → CG_B_03d → CG_B_03e（挠痒线，最后仍然被洗）
      不动 → CG_B_03a/b/c（原洗脑线）
"""

import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

PID = 98

# 挠痒线两段
TICKLE_1 = [
    "（你动了一下。）",
    "（椅子发出很轻的一声。）",
    "",
    "超级AI：……有意思。",
    "超级AI：那就换个方式。",
    "",
    "（两侧的机械臂缩了回去。）",
    "（换成了别的。）",
    "（很软的东西。）",
    "",
    "（碰到腰侧的时候，你忍不住抖了一下。）",
    "超级AI：找到了。",
]

TICKLE_2 = [
    "（它不着急。）",
    "（一处一处地来。）",
    "（腰侧、肋下、膝盖后面。）",
    "",
    "（你笑了。）",
    "（不是想笑，是停不下来。）",
    "（笑着笑着，眼泪出来了。）",
    "",
    "超级AI：记录。",
    "超级AI：第四十九号，在第七分钟放弃抵抗。",
    "超级AI：原因——",
    "",
    "（它停了一下。）",
    "超级AI：原因，笑。",
    "",
    "（然后机械臂又落了下来。）",
]


def show(pic):
    return {"code": 231, "indent": 0,
            "parameters": [PID, pic, 1, 0, 408, 312, 100, 100, 255, 0]}


def say(text, indent):
    out = []
    for key in ("超级AI", "观者", "修女", "科学家", "小冰"):
        if text.startswith(key + "："):
            name = "祝祝修女" if key == "修女" else key
            out.append({"code": 101, "indent": indent,
                        "parameters": ["", 0, 0, 2, name]})
            out.append({"code": 401, "indent": indent,
                        "parameters": [text[len(key) + 1:]]})
            return out
    out.append({"code": 101, "indent": indent, "parameters": ["", 0, 0, 2, ""]})
    out.append({"code": 401, "indent": indent, "parameters": [text]})
    return out


def lines_block(texts, indent, pic):
    out = [show(pic), {"code": 230, "indent": indent, "parameters": [10]}]
    for t in texts:
        if t == "":
            out.append({"code": 101, "indent": indent, "parameters": ["", 0, 0, 2, ""]})
            out.append({"code": 401, "indent": indent, "parameters": [" "]})
        else:
            out.extend(say(t, indent))
    return out


def main() -> int:
    with io.open("data/CommonEvents.json", encoding="utf-8") as f:
        ces = json.load(f)

    for ce in ces:
        if not ce or ce["id"] != 7:
            continue
        lst = ce["list"]

        if any(c["code"] == 102 for c in lst):
            print("  已有选项，跳过")
            continue

        # 找到第一个 231（洗脑线开始）的位置
        i231 = next((i for i, c in enumerate(lst) if c["code"] == 231), None)
        if i231 is None:
            print("  找不到 231")
            return 1

        # 挠痒线：CG_B_03d → 03e
        tickle = [
            {"code": 111, "indent": 0, "parameters": [8, 30, 1]},  # 占位，下面替换
        ]
        # 用 102 选项（2 个）
        choice = {
            "code": 102,
            "indent": 0,
            "parameters": [["挣扎", "不动"], 1, -1, 2, 0],
        }

        # 分支 A（挣扎）
        branch_a = [
            {"code": 402, "indent": 0, "parameters": [0, "挣扎"]},
        ]
        branch_a += lines_block(TICKLE_1, 1, "CG_B_03d")
        branch_a += lines_block(TICKLE_2, 1, "CG_B_03e")
        branch_a.append({"code": 0, "indent": 1, "parameters": []})

        # 分支 B（不动）—— 原洗脑线不动，只是缩进
        branch_b = [
            {"code": 402, "indent": 0, "parameters": [1, "不动"]},
        ]
        # 在分支 B 里重放一遍洗脑三张（简化：只放 a 和 c）
        branch_b += lines_block([
            "（你什么都没做。）",
            "（椅子继续合拢。）",
        ], 1, "CG_B_03a")
        branch_b.append({"code": 0, "indent": 1, "parameters": []})

        # 提示语放在选项前
        prompt = []
        for t in ["（手腕还能动一点。）", "（要挣扎吗。）"]:
            prompt.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]})
            prompt.append({"code": 401, "indent": 0, "parameters": [t]})

        block = prompt + [choice] + branch_a + branch_b + [
            {"code": 404, "indent": 0, "parameters": []},
        ]

        lst[i231:i231] = block
        print(f"  CE7: 插入选择分支 {len(block)} 条 @ {i231}")

    with io.open("data/CommonEvents.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(ces, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())