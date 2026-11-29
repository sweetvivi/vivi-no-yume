"""把立绘接进剧情：在特定对话行之后插入 355 脚本切换表情。

SECENE: (地图, 事件名, [触发文本, 立绘名])
逻辑：找到含「触发文本」的 401，在它前面插入 355 换立绘。
（这样玩家进到那句话时，立绘已经换好了）
"""

import io
import json

# (地图文件, 事件名, [(触发文本片段, 立绘名), ...])
SCENES = [
    # === 小冰战前三段：通常 → 阴冷 ===
    ("data/Map008.json", "小冰", [
        ("来了。", "Xiaobing_Normal"),
        ("因为这里是我造的。", "Xiaobing_Cold"),
    ]),

    # === 修女战前 ===
    ("data/Map004.json", "祝祝修女", [
        ("终于抓到你了", "Nun_Bust_Blind"),
    ]),

    # === 科学家战前 ===
    ("data/Map006.json", "科学家", [
        ("来了。", "Scientist_Bust"),
    ]),

    # === 观者战前 ===
    ("data/Map009.json", "观者", [
        ("又一个爬上来的。", "Watcher_Bust"),
    ]),

    # === 小小薇坦白：通常 → 难过 → 通常 ===
    ("data/Map009.json", "小小薇·坦白", [
        ("我该说了。", "XXW_Normal"),
        ("我是被放进去的。", "XXW_Sad"),
        ("但我知道一件事", "XXW_Normal"),
    ]),

    # === 未来层：数据流冲散（薇薇视角）===
    ("data/Map007.json", "数据流·冲散", [
        ("薇薇！", "XXW_Surprised" if False else "XXW_Sad"),
    ]),

    # === 洞窟：墙上的东西 ===
    ("data/Map003.json", "墙上的东西", [
        ("还活着。", "XXW_Sad"),
    ]),

    # === 村庄开场 ===
    ("data/Map002.json", "序章·醒来" if False else "小小薇", [
        ("中世纪。", "XXW_Normal"),
    ]),
]

# 特殊：薇薇自己的立绘
VIVI_SCENES = [
    ("data/Map009.json", "观者", [
        ("评估？", "Vivi_Surprised"),
    ]),
]


def insert_switch(lst, trigger, portrait, stats):
    """在含 trigger 的 401 前插入 355。"""
    for i, c in enumerate(lst):
        if c["code"] == 401 and c["parameters"]:
            if trigger in str(c["parameters"][0]):
                # 检查前面是否已经有同一个 355
                prev = lst[i - 1] if i > 0 else None
                if prev and prev["code"] == 355 and portrait in str(prev["parameters"]):
                    stats["skip"] += 1
                    return False
                script = f"AE86.setPortrait('{portrait}');"
                lst.insert(i, {"code": 355, "indent": c["indent"], "parameters": [script]})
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

    for path, evname, pairs in SCENES:
        data = load(path)
        ev = next((e for e in data["events"] if e and e.get("name") == evname), None)
        if ev is None:
            print(f"  跳过 {evname}（找不到）")
            continue
        for trigger, portrait in pairs:
            for pg in ev["pages"]:
                if insert_switch(pg["list"], trigger, portrait, stats):
                    print(f"  {evname}: 「{trigger}」-> {portrait}")
                    break

    for path, evname, pairs in VIVI_SCENES:
        data = load(path)
        ev = next((e for e in data["events"] if e and e.get("name") == evname), None)
        if ev is None:
            continue
        for trigger, portrait in pairs:
            for pg in ev["pages"]:
                if insert_switch(pg["list"], trigger, portrait, stats):
                    print(f"  {evname}: 「{trigger}」-> {portrait}")
                    break

    for path, data in cache.items():
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    print(f"\n插入 {stats['insert']} | 跳过 {stats['skip']} | 未找到 {stats['miss']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())