"""给五个只说过一句话的角色补第二段（按救回人数 >= 2 触发）。"""

import io
import json

JOBS = [
    ("data/Map006.json", "十三", [
        ("self", ["找到了。"]),
        ("self", ["他在那边画猫。"]),
        ("self", ["……我就不去打扰了。"]),
        ("", ["他把手插回口袋里。"]),
        ("self", ["你呢。在找谁。"]),
        ("vivian", ["找一个说「我找到了一个好东西」的人。"]),
        ("self", ["哦。"]),
        ("self", ["那你要快点。"]),
    ]),
    ("data/Map002.json", "阿百", [
        ("self", ["你知道我为什么记这个吗。"]),
        ("self", ["因为不记的话，就真的没有了。"]),
        ("self", ["祝化之后，连名字都想不起来。"]),
        ("self", ["所以我写下来。"]),
        ("", ["他把本子合上。"]),
        ("self", ["……写下来，就还在。"]),
    ]),
    ("data/Map003.json", "鬼狐", [
        ("self", ["……我好一点了。"]),
        ("self", ["刚才一直在数墙上的裂缝。"]),
        ("self", ["数到三百多，就不那么怕了。"]),
        ("self", ["你要不要也数数。"]),
    ]),
    ("data/Map007.json", "晚儿", [
        ("self", ["我跟着你们走了一段。"]),
        ("self", ["然后你们就上去了。"]),
        ("self", ["我在这儿等。"]),
        ("", ["她往台阶上缩了缩。"]),
        ("self", ["……你们回来的时候，记得叫我。"]),
    ]),
    ("data/Map007.json", "殇", [
        ("self", ["我想起来了。"]),
        ("self", ["粉色是我自己选的。"]),
        ("self", ["因为我不喜欢灰的。"]),
        ("", ["她低头看了看自己的手。"]),
        ("self", ["就算变成这样……我也想有点颜色。"]),
    ]),
]

FACES = {
    "十三": ("AE86_4", 3),
    "阿百": ("AE86_3", 5),
    "鬼狐": ("AE86_5", 2),
    "晚儿": ("AE86_C4", 6),
    "殇": ("AE86_5", 6),
    "薇薇": ("AE86_1", 0),
}


def main() -> int:
    cache = {}

    for path, name, steps in JOBS:
        if path not in cache:
            with io.open(path, encoding="utf-8") as f:
                cache[path] = json.load(f)
        data = cache[path]

        ev = next((e for e in data["events"] if e and e.get("name") == name), None)
        if ev is None:
            print(f"  跳过 {name}")
            continue

        lst = ev["pages"][0]["list"]
        if any(c["code"] == 111 for c in lst):
            print(f"  {name}: 已有分支")
            continue

        end = next(i for i in range(len(lst) - 1, -1, -1) if lst[i]["code"] == 0)

        block = [{"code": 111, "indent": 0, "parameters": [1, 13, 0, 2, 1]}]  # 变量13 >= 2
        for who, lines in steps:
            if who == "self":
                face, fidx = FACES.get(name, ("", 0))
                speaker = name
            elif who == "vivian":
                face, fidx = FACES["薇薇"]
                speaker = "薇薇"
            else:
                face, fidx, speaker = "", 0, ""
            block.append({"code": 101, "indent": 1,
                          "parameters": [face, fidx, 0, 2, speaker]})
            block += [{"code": 401, "indent": 1, "parameters": [l]} for l in lines]
        block.append({"code": 0, "indent": 1, "parameters": []})
        block.append({"code": 412, "indent": 0, "parameters": []})

        lst[end:end] = block
        print(f"  {name}: +{len(block)} 条")

    for path, data in cache.items():
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
