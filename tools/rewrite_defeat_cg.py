"""按实际 CG 画面重写战败文本。

四张 Boss CG 的实际内容：
- CG_B_01a: 修女 + 锁链，教会前廊，薇薇跪地
- CG_B_02a: 科学家 + 绳子 + 满架药瓶，薇薇被绑
- CG_B_03a: 超级AI + 洗脑椅（粉色显示器、心形图案），薇薇坐着
- CG_B_04:  小冰 + 王座

写法：不露骨，但用细节和留白让人联想。
"""

import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

TEXT = {
    # 修女：锁链 + 教会 + 床
    "CG_B_01a": [
        "（锁链是先从手腕开始的。）",
        "（不重，只是刚好让人站不起来。）",
        "",
        "修女：教会准备了很久。",
        "修女：蜡烛、床单、还有你。",
        "修女：一样都不能少。",
        "",
        "（烛光很稳。）",
        "（稳得像是已经点了一整夜。）",
        "修女：别怕。",
        "修女：今晚很长。",
        "修女：足够把「净化者」这三个字，",
        "修女：从你身上一点一点剥下来。",
    ],

    # 科学家：绳子 + 药瓶
    "CG_B_02a": [
        "（绳子绕得很整齐。）",
        "（一圈一圈，不紧，但每圈都在同一个位置。）",
        "",
        "科学家：这叫「标准束缚」。",
        "科学家：我改良过。",
        "科学家：不会留痕，也不会让你挣开。",
        "",
        "（架子上的瓶子在发光。）",
        "（颜色都不一样。）",
        "科学家：那些是我的样本。",
        "科学家：现在——",
        "科学家：你也是了。",
        "",
        "科学家：第一瓶会有点凉。",
        "科学家：后面就习惯了。",
    ],

    # 超级AI：洗脑椅 + 粉色屏幕
    "CG_B_03a": [
        "（椅子会自己合拢。）",
        "（手腕、脚踝、颈侧，一处一处扣上。）",
        "",
        "超级AI：放松。",
        "超级AI：这是「校准」。",
        "",
        "（两侧的屏幕亮起来。）",
        "（粉色的，一圈一圈往里转。）",
        "（看久了，会跟着它一起转。）",
        "",
        "超级AI：第四十九次。",
        "超级AI：前面四十八个，都在这一关放弃了自己。",
        "超级AI：你不必例外。",
        "",
        "（屏幕上出现了一个心形。）",
        "（然后是两个。）",
        "（然后数不清了。）",
        "超级AI：很好。",
        "超级AI：你已经不眨眼了。",
    ],

    # 小冰：王座
    "CG_B_04": [
        "（王座是硬的。）",
        "（他把外套脱下来，垫在你背后。）",
        "（动作很轻。）",
        "",
        "小冰：这样会舒服一点。",
        "小冰：……我不是在讨好你。",
        "",
        "（他的手停在半空。）",
        "（像是在等什么。）",
        "",
        "小冰：你知道吗。",
        "小冰：群里每天有几百条消息。",
        "小冰：没有一条是给我的。",
        "",
        "小冰：所以我把你们都叫来了。",
        "小冰：这样，就只剩我们了。",
        "",
        "小冰：……别怕。",
        "小冰：我不会让你一个人的。",
    ],

    # 终章坏结局：观者 + 女仆装 + 鞭子
    "CG_P_06": [
        "（锁链很凉。）",
        "（手腕先是一圈，然后是脚踝。）",
        "",
        "观者：不合格。",
        "观者：但还有救。",
        "",
        "（鞭子没有真的落下来。）",
        "（它只是在空气里响了一下。）",
        "（你就已经跪好了。）",
        "",
        "观者：看。",
        "观者：学得很快。",
        "",
        "（衣服是什么时候换的，你不记得了。）",
        "（头饰很轻。）",
        "（轻得像是本来就应该戴着。）",
        "",
        "观者：从今天起，你学的不是魔法。",
        "观者：是「大数值」。",
        "观者：我会一项一项地教。",
        "观者：教到你听见数字就发抖为止。",
        "",
        "（塔顶的风停了。）",
        "（你听见自己的呼吸。）",
        "（还有锁链很轻的一声响。）",
        "观者：我们有一整座塔的时间。",
    ],
}


def build(pic, lines):
    cmds = [
        {"code": 355, "indent": 0, "parameters": ["AE86.lockPortrait(true);"]},
        {"code": 231, "indent": 0, "parameters": [90, pic, 1, 0, 0, 408, 312, 100, 100, 255, 0]},
        {"code": 230, "indent": 0, "parameters": [10]},
    ]

    for line in lines:
        if line == "":
            cmds.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]})
            cmds.append({"code": 401, "indent": 0, "parameters": [" "]})
            continue

        speaker = None
        for key in ("修女", "科学家", "超级AI", "小冰", "观者"):
            if line.startswith(key + "："):
                speaker = (key, line[len(key) + 1:])
                break

        if speaker:
            name, text = speaker
            display = "祝祝修女" if name == "修女" else name
            cmds.append({"code": 101, "indent": 0,
                         "parameters": ["", 0, 0, 2, display]})
            cmds.append({"code": 401, "indent": 0, "parameters": [text]})
        else:
            cmds.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]})
            cmds.append({"code": 401, "indent": 0, "parameters": [line]})

    return cmds


def main() -> int:
    with io.open("data/CommonEvents.json", encoding="utf-8") as f:
        ces = json.load(f)

    # CE 5-8 用 Boss CG，CE 9 用坏结局 CG
    jobs = {
        5: "CG_B_01a",
        6: "CG_B_02a",
        7: "CG_B_03a",
        8: "CG_B_04",
        9: "CG_P_06",
    }

    for ce in ces:
        if not ce or ce["id"] not in jobs:
            continue

        pic = jobs[ce["id"]]
        lst = ce["list"]

        # 删掉旧的 CG 块（231/235 及它们之间的台词）
        start = next((i for i, c in enumerate(lst) if c["code"] == 231), None)
        if start is not None:
            end = next((i for i, c in enumerate(lst) if c["code"] == 235), None)
            if end is None:
                end = len(lst) - 1
            # 往前退到 lockPortrait
            s2 = start
            while s2 > 0 and lst[s2 - 1]["code"] == 355 and "lockPortrait" in str(lst[s2 - 1]["parameters"]):
                s2 -= 1
            del lst[s2:end + 1]
            print(f"  CE{ce['id']}: 删掉旧块")

        # 找插入点
        idx = next((i for i, c in enumerate(lst) if c["code"] == 102), None)
        if idx is None:
            idx = next((i for i, c in enumerate(lst) if c["code"] == 117), None)
        if idx is None:
            idx = len(lst) - 1

        block = build(pic, TEXT[pic])
        block.append({"code": 235, "indent": 0, "parameters": [90]})
        block.append({"code": 355, "indent": 0, "parameters": ["AE86.lockPortrait(false);"]})

        lst[idx:idx] = block
        print(f"  CE{ce['id']}: {pic} 插入 {len(block)} 条 @ {idx}")

    with io.open("data/CommonEvents.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(ces, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())