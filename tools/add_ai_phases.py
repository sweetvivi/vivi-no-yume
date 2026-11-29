"""把超级AI 的三张洗脑 CG 做成递进演出。

a: 坐上去（准备）
b: 护目镜+口球+手铐（进行中）
c: 猫耳标记（完成）

每张之间换图 + 停一下，做出「一步步」的感觉。
"""

import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# 三段文本
PHASES = [
    ("CG_B_03a", [
        "（椅子会自己合拢。）",
        "（手腕、脚踝、颈侧，一处一处扣上。）",
        "",
        "超级AI：放松。",
        "超级AI：这是「校准」。",
        "",
        "（两侧的屏幕亮起来。）",
        "（粉色的，一圈一圈往里转。）",
    ]),
    ("CG_B_03b", [
        "（一副护目镜落下来。）",
        "（正好卡在眼睛上，摘不掉。）",
        "",
        "（有什么东西被塞进嘴里。）",
        "（不大，但说不出话了。）",
        "",
        "超级AI：第四十九次。",
        "超级AI：前面四十八个，都在这一关放弃了自己。",
        "超级AI：你不必例外。",
        "",
        "（屏幕上的圈越转越快。）",
        "（你还在数。）",
        "（数到第七圈的时候，忘了自己在数什么。）",
    ]),
    ("CG_B_03c", [
        "（不知道过了多久。）",
        "（护目镜内侧亮了一下。）",
        "（像是被盖了一个章。）",
        "",
        "超级AI：很好。",
        "超级AI：你已经不眨眼了。",
        "",
        "（两侧的屏幕上，出现了同样的图案。）",
        "（一个接一个。）",
        "（每一个都是你。）",
        "",
        "超级AI：第五十次，可以开始了。",
    ]),
]


def show(pic, indent=0):
    # 231: [id, name, origin, designation, x, y, sx, sy, opacity, blend]
    return {
        "code": 231,
        "indent": indent,
        "parameters": [98, pic, 1, 0, 408, 312, 100, 100, 255, 0],
    }


def line(text, indent=1):
    """生成一条台词（旁白或角色）。"""
    out = []
    for key in ("超级AI", "观者", "修女", "科学家", "小冰"):
        if text.startswith(key + "："):
            out.append({"code": 101, "indent": indent,
                        "parameters": ["", 0, 0, 2,
                                       "祝祝修女" if key == "修女" else key]})
            out.append({"code": 401, "indent": indent, "parameters": [text[len(key) + 1:]]})
            return out
    out.append({"code": 101, "indent": indent, "parameters": ["", 0, 0, 2, ""]})
    out.append({"code": 401, "indent": indent, "parameters": [text]})
    return out


def build_block():
    cmds = [
        {"code": 355, "indent": 0, "parameters": ["AE86.lockPortrait(true);"]},
        {"code": 355, "indent": 0, "parameters": [
            "$gameScreen.erasePicture(100);$gameScreen.erasePicture(99);"]},
    ]

    for i, (pic, lines) in enumerate(PHASES):
        cmds.append(show(pic))
        cmds.append({"code": 230, "indent": 0, "parameters": [10]})
        for t in lines:
            if t == "":
                cmds.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]})
                cmds.append({"code": 401, "indent": 0, "parameters": [" "]})
            else:
                cmds.extend(line(t))
        # 换图前停一下
        if i < len(PHASES) - 1:
            cmds.append({"code": 230, "indent": 0, "parameters": [30]})

    cmds.append({"code": 235, "indent": 0, "parameters": [98]})
    cmds.append({"code": 355, "indent": 0, "parameters": ["AE86.lockPortrait(false);"]})
    return cmds


def main() -> int:
    with io.open("data/CommonEvents.json", encoding="utf-8") as f:
        ces = json.load(f)

    for ce in ces:
        if not ce or ce["id"] != 7:
            continue

        lst = ce["list"]

        # 删掉旧的 CG 块
        start = next((i for i, c in enumerate(lst) if c["code"] == 231), None)
        if start is not None:
            end = next((i for i, c in enumerate(lst) if c["code"] == 235), None)
            s2 = start
            while s2 > 0 and lst[s2 - 1]["code"] == 355:
                s2 -= 1
            if end is not None:
                e2 = end + 1
                while e2 < len(lst) and lst[e2]["code"] == 355:
                    e2 += 1
                del lst[s2:e2]
            else:
                del lst[s2:]
            print("  删掉旧块")

        idx = next((i for i, c in enumerate(lst) if c["code"] == 102), None)
        if idx is None:
            idx = next((i for i, c in enumerate(lst) if c["code"] == 117), None)
        if idx is None:
            idx = len(lst) - 1

        block = build_block()
        lst[idx:idx] = block
        print(f"  CE7: 三张洗脑 CG 插入 {len(block)} 条 @ {idx}")

    with io.open("data/CommonEvents.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(ces, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())