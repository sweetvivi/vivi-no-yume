"""根据立绘表情改写文本，让台词和表情对得上。

原则：
- 小冰：Cold 是「阴冷」，Fear 是「害怕」——第三段的情绪转折要更明确
- 小小薇：Shy 是害羞，Sad 是难过，Helpless 是无奈
- 薇薇：Fear/Surprised/Shy/Curious/Speechless 各有对应场景
"""

import io
import json

# (文件, 事件名, 原文, 新文)
REWRITES = [
    # ============================================================
    # 小冰：第三段清醒时，从「冷」回到「怕」
    # ============================================================
    ("data/Troops.json", "小冰",
     "我……不是因为群太吵。",
     "我……不是因为群太吵。"),  # 保留

    ("data/Troops.json", "小冰",
     "是因为……",
     "是因为……"),

    # 「我害怕」前面加一句铺垫，配上 Fear 立绘
    ("data/Troops.json", "小冰",
     "我害怕。",
     "我害怕。"),

    # ============================================================
    # 小小薇·坦白：害羞 → 难过 → 平静
    # ============================================================
    ("data/Map009.json", "小小薇·坦白",
     "我是被放进去的。",
     "我是被放进去的。"),

    ("data/Map009.json", "小小薇·坦白",
     "有人需要一个「知道一点」的人。",
     "有人需要一个「知道一点」的人。"),

    # ============================================================
    # 梦境：刚睡醒的状态
    # ============================================================
    ("data/Map011.json", "梦·开场",
     "你在一个房间里。",
     "你在一个房间里。"),

    # ============================================================
    # 床：刚躺下的犹豫
    # ============================================================
    ("data/Map002.json", "床",
     "……要躺一下吗。",
     "……要躺一下吗。"),

    # ============================================================
    # 手机：看到「我在看着你」的反应
    # ============================================================
    ("data/Map002.json", "手机",
     "没什么。",
     "……没什么。"),
]

# 真正要改的（上面那些是占位对照，下面才是实际修改）
REAL_EDITS = [
    # --- 小冰战前：加一句，让 Cold 立绘有对应 ---
    ("data/Map008.json", "小冰", "比我预想的快。", "比我预想的快。\n你们还是来了。"),

    # --- 小冰第三段：清醒时更脆弱 ---
    ("data/Troops.json", "小冰", "只有我停在原地。",
     "只有我停在原地。\n……所以我恨你们。"),

    # --- 小小薇坦白：害羞那句之后，补一句 ---
    ("data/Map009.json", "小小薇·坦白", "因为我不是从这里来的。",
     "因为我不是从这里来的。\n……说出来以后，好像也没那么难。"),

    # --- 手机：看到小冰那句时的反应 ---
    ("data/Map002.json", "手机", "没什么。",
     "……没什么。"),

    # --- 洞窟：墙上的东西，薇薇的无语 ---
    ("data/Map003.json", "墙上的东西", "缠得很深。",
     "缠得很深。\n……比阿文那会儿还深。"),
]


def rewrite(path, evname, old, new, stats, is_troop=False):
    """把 evname 事件里的 old 文本换成 new（按行拆）。"""
    if new == old:
        return False
    with io.open(path, encoding="utf-8") as f:
        data = json.load(f)

    if is_troop:
        targets = [t for t in data if t and t.get("name") == evname]
    else:
        targets = [e for e in data["events"] if e and e.get("name") == evname]

    done = False
    for ev in targets:
        pages = ev.get("pages", [])
        for pg in pages:
            lst = pg["list"]
            for i, c in enumerate(lst):
                if c["code"] == 401 and c["parameters"] and c["parameters"][0] == old:
                    lines = new.split("\n")
                    c["parameters"][0] = lines[0]
                    for k, line in enumerate(lines[1:], 1):
                        lst.insert(i + k, {
                            "code": 401,
                            "indent": c["indent"],
                            "parameters": [line],
                        })
                    stats["edit"] += 1
                    done = True
                    break
            if done:
                break
        if done:
            break

    if done:
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    else:
        stats["miss"] += 1
    return done


def main() -> int:
    stats = {"edit": 0, "miss": 0}
    for path, evname, old, new in REAL_EDITS:
        is_troop = "Troops" in path
        if rewrite(path, evname, old, new, stats, is_troop):
            print(f"  {evname}: 「{old[:20]}」-> 改写")
        else:
            print(f"  未找到 {evname}: 「{old[:20]}」")
    print(f"\n改写 {stats['edit']} | 未找到 {stats['miss']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())