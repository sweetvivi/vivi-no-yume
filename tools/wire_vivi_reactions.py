"""用表情立绘给群友互动加「薇薇的反应」。

用上：Vivi_Happy / Vivi_Angry / Vivi_Speechless / Vivi_Curious
思路：群友说了什么 → 薇薇的表情反应。
"""

import io
import json

# (地图, 事件名, [(触发文本, 立绘名)])
JOBS = [
    # === 橙子发图（Happy + Speechless）===
    ("data/Map002.json", "橙子", [
        ("有人要图吗。", "Vivi_Speechless"),
        ("这个点了你还不睡。", "Vivi_Happy"),
    ]),

    # === ⑨ 抽卡（Angry）===
    ("data/Map002.json", "⑨", [
        ("我抽了三十发，什么都没出。", "Vivi_Speechless"),
        ("我发现一个 bug。", "Vivi_Curious"),
    ]),

    # === 皮老智画猫（Happy）===
    ("data/Map002.json", "皮老智", [
        ("画得不错吧。", "Vivi_Happy"),
    ]),

    # === 初雪（Happy）===
    ("data/Map007.json", "初雪", [
        ("薇薇！", "Vivi_Happy"),
    ]),

    # === 星璇猫猫（Speechless）===
    ("data/Map006.json", "星璇猫猫", [
        ("我只是路过的。", "Vivi_Speechless"),
    ]),

    # === 基世界人（Speechless）===
    ("data/Map007.json", "基世界人", [
        ("这张图我刚才发过吧。", "Vivi_Speechless"),
    ]),

    # === 久远崎彩祸（Curious）===
    ("data/Map006.json", "久远崎彩祸", [
        ("我知道这身衣服很奇怪。", "Vivi_Curious"),
    ]),

    # === 天辽阔（Speechless）===
    ("data/Map007.json", "天辽阔", [
        ("有没有……", "Vivi_Speechless"),
    ]),

    # === 篮子（Curious）===
    ("data/Map003.json", "篮子", [
        ("这个季度的推荐……", "Vivi_Curious"),
    ]),

    # === 黄狐狸（Curious）===
    ("data/Map003.json", "黄狐狸", [
        ("我本来是来找薰衣草的。", "Vivi_Curious"),
    ]),
]


def main() -> int:
    cache = {}
    total = 0

    def load(path):
        if path not in cache:
            with io.open(path, encoding="utf-8") as f:
                cache[path] = json.load(f)
        return cache[path]

    for path, evname, pairs in JOBS:
        data = load(path)
        ev = next((e for e in data["events"] if e and e.get("name") == evname), None)
        if ev is None:
            print(f"  跳过 {evname}")
            continue

        for trigger, portrait in pairs:
            hit = False
            for pg in ev["pages"]:
                lst = pg["list"]
                for i, c in enumerate(lst):
                    if c["code"] != 401 or not c["parameters"]:
                        continue
                    if trigger not in str(c["parameters"][0]):
                        continue

                    # 找这句所在的 101（往回找）
                    j = i
                    while j > 0 and lst[j]["code"] != 101:
                        j -= 1
                    # 插在 101 之前
                    prev = lst[j - 1] if j > 0 else None
                    if prev and prev["code"] == 355 and portrait in str(prev["parameters"]):
                        break

                    lst.insert(j, {
                        "code": 355,
                        "indent": lst[j]["indent"],
                        "parameters": [f"AE86.setPortrait('{portrait}');"],
                    })
                    total += 1
                    hit = True
                    print(f"  {evname}: 「{trigger}」-> {portrait}")
                    break
                if hit:
                    break

    for path, data in cache.items():
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    print(f"\n共插入 {total} 处")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())