"""插入剧情 CG（简化版：只插入，不清理）。

如果重复运行会重复插入，所以用「已存在同图就跳过」判断。
"""

import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

PIC = 95

JOBS = [
    ("data/Map001.json", "序章·开场", "深夜两点。", "CG_P_01",
     ["（屏幕是那时候的屏幕。）", "（群还亮着。）"]),
    ("data/Map002.json", "第一章·醒来", "村子很安静。", "CG_P_02",
     ["（村子在黄昏里。）", "（烟囱有烟。）", "（街上没有人。）"]),
    ("data/Map003.json", "墙上的东西", "墙上有个人形的东西。", "CG_P_03", []),
    ("data/Map009.json", "小小薇·坦白", "我该说了。", "CG_P_04", []),
    ("data/Map009.json", "观者", "闹钟在响。", "CG_P_05", []),
    ("data/CommonEvents.json", "终章·坏结局", "锁链缠上了手腕。", "CG_P_06", []),
]


def show(pic):
    return [
        {"code": 231, "indent": 0, "parameters": [PIC, pic, 1, 408, 312, 100, 100, 0, 0]},
        {"code": 231, "indent": 0, "parameters": [PIC, pic, 1, 408, 312, 100, 100, 255, 20]},
        {"code": 230, "indent": 0, "parameters": [20]},
    ]


def get_list(data, name):
    if isinstance(data, list):
        for e in data:
            if e and e.get("name") == name:
                if "list" in e:
                    return e["list"]
                if e.get("pages"):
                    return e["pages"][0]["list"]
        return None
    for e in data.get("events") or []:
        if e and e.get("name") == name:
            return e["pages"][0]["list"]
    return None


def main() -> int:
    cache = {}

    def load(p):
        if p not in cache:
            with io.open(p, encoding="utf-8") as f:
                cache[p] = json.load(f)
        return cache[p]

    for path, evname, trigger, pic, lines in JOBS:
        data = load(path)
        lst = get_list(data, evname)
        if lst is None:
            print(f"  跳过 {evname}")
            continue

        if any(c["code"] == 231 and pic in str(c["parameters"]) for c in lst):
            print(f"  {evname}: 已有 {pic}，跳过")
            continue

        idx = None
        for i, c in enumerate(lst):
            if c["code"] == 401 and c["parameters"] and trigger in str(c["parameters"][0]):
                idx = i
                break
        if idx is None:
            print(f"  未找到 {evname}: 「{trigger}」")
            continue

        j = idx
        while j > 0 and lst[j]["code"] != 101:
            j -= 1

        block = show(pic)
        for line in lines:
            block.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]})
            block.append({"code": 401, "indent": 0, "parameters": [line]})

        lst[j:j] = block

        # 隐藏点：下一个 301 / 102 / 结束
        end = j + len(block) + 1
        while end < len(lst) and lst[end]["code"] not in (301, 102, 0):
            end += 1
        lst[end:end] = [{"code": 235, "indent": 0, "parameters": [PIC]}]
        print(f"  {evname}: {pic} 显示@{j} 隐藏@{end}")

    for p, data in cache.items():
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())