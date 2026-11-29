"""给修女（CE5）和科学家（CE6）加第二阶段 CG。

修女：  01a 牵链俯视 → 01b 按在地上
科学家：02a 站着说话 → 02b （看实际画面）
"""

import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

NUN_PHASE2 = [
    "（链子被收紧了。）",
    "（不是拉，是往她那边收。）",
    "（你只能跟着往前跪。）",
    "",
    "修女：对了。",
    "修女：教会还有一条规矩。",
    "修女：被留下来的人，",
    "修女：要先学会跪着说话。",
    "",
    "（她的脸很近。）",
    "（近到能看清她眼睛里的颜色。）",
    "（那不是人的颜色。）",
    "",
    "修女：现在，",
    "修女：说「是」。",
]

SCI_PHASE2 = [
    "（她拧开了第一个瓶子。）",
    "（没有味道。）",
    "（但手腕上凉了一下。）",
    "",
    "科学家：这个很快。",
    "科学家：大概三十秒。",
    "科学家：你会觉得有点热。",
    "科学家：然后什么都不会想了。",
    "",
    "（她的声音很平。）",
    "（平得像在念说明书。）",
    "（瓶口又靠近了一点。）",
    "",
    "科学家：别挣扎。",
    "科学家：挣扎会让它吸收得更快。",
    "科学家：……这个我试过。",
]


def show(pic, pid):
    return {"code": 231, "indent": 0,
            "parameters": [pid, pic, 1, 0, 408, 312, 100, 100, 255, 0]}


def line(text):
    out = []
    for key in ("修女", "科学家", "超级AI", "观者", "小冰"):
        if text.startswith(key + "："):
            name = "祝祝修女" if key == "修女" else key
            out.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, name]})
            out.append({"code": 401, "indent": 0, "parameters": [text[len(key) + 1:]]})
            return out
    out.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]})
    out.append({"code": 401, "indent": 0, "parameters": [text]})
    return out


def build_phase(pic, pid, lines):
    cmds = [show(pic, pid), {"code": 230, "indent": 0, "parameters": [10]}]
    for t in lines:
        if t == "":
            cmds.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]})
            cmds.append({"code": 401, "indent": 0, "parameters": [" "]})
        else:
            cmds.extend(line(t))
    return cmds


def main() -> int:
    with io.open("data/CommonEvents.json", encoding="utf-8") as f:
        ces = json.load(f)

    jobs = {
        5: ("CG_B_01b", NUN_PHASE2, 98),
        6: ("CG_B_02b", SCI_PHASE2, 98),
    }

    for ce in ces:
        if not ce or ce["id"] not in jobs:
            continue

        pic, lines, pid = jobs[ce["id"]]
        lst = ce["list"]

        # 已存在就跳过
        if any(c["code"] == 231 and pic in str(c["parameters"]) for c in lst):
            print(f"  CE{ce['id']}: 已有 {pic}")
            continue

        # 找 235（旧 CG 结束）后插入
        i235 = next((i for i, c in enumerate(lst) if c["code"] == 235), None)
        if i235 is None:
            print(f"  CE{ce['id']}: 没找到 235")
            continue

        # 235 之后加解锁，再插新图
        block = build_phase(pic, pid, lines)
        block.append({"code": 235, "indent": 0, "parameters": [pid]})

        lst[i235 + 1:i235 + 1] = block
        print(f"  CE{ce['id']}: {pic} 插入 {len(block)} 条")

    with io.open("data/CommonEvents.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(ces, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())