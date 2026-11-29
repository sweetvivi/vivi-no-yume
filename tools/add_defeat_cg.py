"""重写战败 CG 的插入逻辑（修正 231 参数）。

MZ 的 231（显示图片）参数：
    [pictureId, name, origin, x, y, scaleX, scaleY, opacity, blendMode]
淡入淡出用 231 直接给 opacity（一次性），或用 232（移动图片）。
"""

import io
import json

DEFEAT_TEXT = {
    "CG_B_01": [
        "（走廊尽头那扇门，原来真的是房间。）",
        "（床铺得很整齐。）",
        "（整齐得像是准备了很久。）",
        "",
        "修女：我说过了。",
        "修女：这条走廊没有出口。",
        "修女：现在——",
        "修女：连你也没有了。",
    ],
    "CG_B_02": [
        "（台子是冷的。）",
        "（她把手套摘了，动作很慢。）",
        "",
        "科学家：别紧张。",
        "科学家：只是取样。",
        "科学家：会有点久。",
        "科学家：我这个人，做事一向很细。",
    ],
    "CG_B_03": [
        "（数据流一层一层压下来。）",
        "（像是有人在很远的地方，一页一页地翻你。）",
        "",
        "超级AI：第四十九次。",
        "超级AI：这一次的数据，很完整。",
        "超级AI：我会好好保存。",
        "超级AI：连细节一起。",
    ],
    "CG_B_04": [
        "（王座是硬的。）",
        "（他坐在上面，看着你。）",
        "",
        "小冰：你看。",
        "小冰：现在只有我们两个了。",
        "小冰：这样就很好。",
        "小冰：……这样就好。",
    ],
}

SPEAKERS = {
    "修女": ("", 0, "祝祝修女"),
    "科学家": ("", 0, "科学家"),
    "超级AI": ("", 0, "超级AI"),
    "小冰": ("", 0, "小冰"),
    "观者": ("", 0, "观者"),
}

BOSS_MAP = {
    5: ("CG_B_01a", "CG_B_01"),
    6: ("CG_B_02a", "CG_B_02"),
    7: ("CG_B_03a", "CG_B_03"),
    8: ("CG_B_04", "CG_B_04"),
}


def build(pic_name, pic_id, lines):
    cmds = [
        # 显示图片：居中，全屏，先透明
        {"code": 231, "indent": 0, "parameters": [
            pic_id, pic_name, 1, 408, 312, 100, 100, 0, 0]},
        # 淡入（232 移动图片，opacity 0->255，20 帧）
        {"code": 232, "indent": 0, "parameters": [
            pic_id, 1, 408, 312, 100, 100, 255, 0, 20]},
        {"code": 230, "indent": 0, "parameters": [20]},
    ]

    for line in lines:
        if line == "":
            cmds.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]})
            cmds.append({"code": 401, "indent": 0, "parameters": [" "]})
            continue

        speaker = None
        for key, (face, fidx, name) in SPEAKERS.items():
            if line.startswith(key + "："):
                speaker = (face, fidx, name, line[len(key) + 1:])
                break

        if speaker:
            face, fidx, name, text = speaker
            cmds.append({"code": 101, "indent": 0,
                         "parameters": [face, fidx, 0, 2, name]})
            cmds.append({"code": 401, "indent": 0, "parameters": [text]})
        else:
            cmds.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]})
            cmds.append({"code": 401, "indent": 0, "parameters": [line]})

    # 不淡出——让 CG 一直显示到选项界面
    return cmds


def main() -> int:
    with io.open("data/CommonEvents.json", encoding="utf-8") as f:
        ces = json.load(f)

    for ce in ces:
        if not ce or ce["id"] not in BOSS_MAP:
            continue

        pic_name, key = BOSS_MAP[ce["id"]]
        lst = ce["list"]

        # 删掉之前插入的 CG 块（231/232/235 以及它们之间的台词）
        if any(c["code"] == 231 for c in lst):
            # 找 231 的开始和 235 的结束
            start = next(i for i, c in enumerate(lst) if c["code"] == 231)
            end = next(i for i, c in enumerate(lst) if c["code"] == 235)
            del lst[start:end + 1]
            print(f"  CE{ce['id']}: 删掉旧的 {end - start + 1} 条")

        idx = next((i for i, c in enumerate(lst) if c["code"] == 102), None)
        if idx is None:
            print(f"  CE{ce['id']}: 没找到选项")
            continue

        block = build(pic_name, 90, DEFEAT_TEXT[key])
        lst[idx:idx] = block
        print(f"  CE{ce['id']}: 插入 {len(block)} 条 ({pic_name})")

    with io.open("data/CommonEvents.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(ces, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())