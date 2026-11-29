"""第二批立绘接入：把剩下能用的场景都接上。

重点：
1. 梦境（睡衣立绘）
2. 小冰战斗中的「我害怕」（害怕表情）
3. 修女不蒙眼（真面目）
4. 各处薇薇的情绪反应
"""

import io
import json

# (地图/文件, 事件名, [(触发文本, 立绘名), ...], 是否 troop)
JOBS = [
    # === 梦境：睡衣 ===
    ("data/Map011.json", "梦·开场", [
        ("你在一个房间里。", "ViviPJ_Sleep"),
        ("我知道这是个梦。", "ViviPJ_Normal"),
        ("「……薇薇。」", "ViviPJ_Surprised"),
    ], False),

    # === 村庄的床：刚睡醒 ===
    ("data/Map002.json", "床", [
        ("就一下。", "ViviPJ_Wake"),
    ], False),

    # === 群聊：手机 ===
    ("data/Map002.json", "手机", [
        ("（手机还能开机。）", "ViviPJ_Normal"),
        ("「我在看着你。」" if False else "别看了。", "Vivi_Fear"),
    ], False),

    # === 洞窟：两张纸条 ===
    ("data/Map003.json", "两张纸条", [
        ("「但模仿不了呼吸。」", "Vivi_Fear"),
    ], False),

    # === 洞窟：阿文残页 ===
    ("data/Map003.json", "揉皱的残页", [
        ("「第 15 天」", "Vivi_Curious"),
    ], False),

    # === 未来层：录音笔 ===
    ("data/Map007.json", "录音笔", [
        ("「第 47 次记录。」", "Vivi_Fear"),
    ], False),

    # === 评估之塔：墙上的刻痕 ===
    ("data/Map009.json", "墙上的刻痕", [
        ("「第 46 次」", "Vivi_Fear"),
    ], False),

    # === 会议室：最后的话（薇薇）===
    ("data/Map009.json", "最后的话", [
        ("嗯。", "Vivi_Normal"),
    ], False),

    # === 小小薇·坦白：害羞 ===
    ("data/Map009.json", "小小薇·坦白", [
        ("因为我不是从这里来的。", "XXW_Shy"),
    ], False),
]

# 战斗事件里的小冰
TROOP_JOBS = [
    (9, "小冰", [
        ("我害怕。", "Xiaobing_Fear"),
        ("——够了。", "Xiaobing_Cold"),
    ]),
]


def insert(lst, trigger, portrait, stats, indent=0):
    for i, c in enumerate(lst):
        if c["code"] == 401 and c["parameters"]:
            if trigger in str(c["parameters"][0]):
                prev = lst[i - 1] if i > 0 else None
                if prev and prev["code"] == 355 and portrait in str(prev["parameters"]):
                    stats["skip"] += 1
                    return False
                lst.insert(i, {
                    "code": 355,
                    "indent": c["indent"] if indent == 0 else indent,
                    "parameters": [f"AE86.setPortrait('{portrait}');"],
                })
                stats["insert"] += 1
                return True
    stats["miss"] += 1
    return False


def main() -> int:
    cache = {}
    stats = {"insert": 0, "skip": 0, "miss": 0}

    def load(path):
        if path not in cache:
            with io.open(path, encoding="utf-8") as f:
                cache[path] = json.load(f)
        return cache[path]

    for path, evname, pairs, _ in JOBS:
        data = load(path)
        ev = next((e for e in data["events"] if e and e.get("name") == evname), None)
        if ev is None:
            print(f"  跳过 {evname}")
            continue
        for trigger, portrait in pairs:
            hit = False
            for pg in ev["pages"]:
                if insert(pg["list"], trigger, portrait, stats):
                    print(f"  {evname}: 「{trigger}」-> {portrait}")
                    hit = True
                    break
            if not hit:
                print(f"  未找到 {evname}: 「{trigger}」")

    # 战斗事件
    troops = load("data/Troops.json")
    for troop_id, name, pairs in TROOP_JOBS:
        troop = next((t for t in troops if t and t["id"] == troop_id), None)
        if troop is None:
            continue
        for trigger, portrait in pairs:
            for pg in troop["pages"]:
                if insert(pg["list"], trigger, portrait, stats):
                    print(f"  troop{troop_id} {name}: 「{trigger}」-> {portrait}")
                    break
            else:
                print(f"  未找到 troop{troop_id}: 「{trigger}」")

    for path, data in cache.items():
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    print(f"\n插入 {stats['insert']} | 跳过 {stats['skip']} | 未找到 {stats['miss']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())