"""把 CG-P 系列接进剧情（序章、村庄、洞窟、终章、结局）。

用「显示图片 + 台词 + 关闭图片」的组合。
CG 槽位：95（避免和立绘 100、战败 90/99 冲突）
"""

import io
import json

PIC_ID = 95

# (地图, 事件名, 触发文本, 图片名, [台词], 插在触发句之前还是之后)
JOBS = [
    # === 序章：深夜群聊 ===
    ("data/Map001.json", "序章·开场",
     "深夜两点。", "CG_P_01",
     ["（屏幕是那时候的屏幕。）",
      "（群还亮着。）"], "before"),

    # === 村庄全景 ===
    ("data/Map002.json", "第一章·醒来",
     "村子很安静。", "CG_P_02",
     ["（村子在黄昏里。）",
      "（烟囱有烟。）",
      "（街上没有人。）"], "before"),

    # === 墙上的东西 ===
    ("data/Map003.json", "墙上的东西",
     "墙上有个人形的东西。", "CG_P_03",
     [], "before"),

    # === 小小薇坦白 ===
    ("data/Map009.json", "小小薇·坦白",
     "我该说了。", "CG_P_04",
     [], "before"),

    # === 好结局 ===
    ("data/Map009.json", "观者",
     "闹钟在响。", "CG_P_05",
     [], "before"),

    # === 坏结局（终章 CE9）===
    ("data/CommonEvents.json", "终章·坏结局",
     "锁链缠上了手腕。", "CG_P_06",
     [], "before"),
]


def show_cmds(name, indent=0):
    return [
        {"code": 231, "indent": indent, "parameters": [
            PIC_ID, name, 1, 408, 312, 100, 100, 0, 0]},
        {"code": 232, "indent": indent, "parameters": [
            PIC_ID, 1, 408, 312, 100, 100, 255, 0, 20]},
        {"code": 230, "indent": indent, "parameters": [20]},
    ]


def hide_cmds(indent=0):
    return [
        {"code": 232, "indent": indent, "parameters": [
            PIC_ID, 1, 408, 312, 100, 100, 0, 0, 20]},
        {"code": 230, "indent": indent, "parameters": [20]},
        {"code": 235, "indent": indent, "parameters": [PIC_ID]},
    ]


def find_list(data, evname):
    """返回 (list, 是否 troop)。"""
    if isinstance(data, list):
        for e in data:
            if e and e.get("name") == evname:
                if "list" in e:
                    return e["list"]
                if e.get("pages"):
                    return e["pages"][0]["list"]
        return None
    for e in data.get("events") or []:
        if e and e.get("name") == evname:
            return e["pages"][0]["list"]
    return None


def main() -> int:
    cache = {}

    def load(path):
        if path not in cache:
            with io.open(path, encoding="utf-8") as f:
                cache[path] = json.load(f)
        return cache[path]

    for path, evname, trigger, pic, lines, where in JOBS:
        data = load(path)
        lst = find_list(data, evname)
        if lst is None:
            print(f"  跳过 {evname}")
            continue

        # 已存在就跳过
        if any(c["code"] == 231 and pic in str(c["parameters"]) for c in lst):
            print(f"  {evname}: 已有 {pic}")
            continue

        # 找触发句的 401
        idx = None
        for i, c in enumerate(lst):
            if c["code"] == 401 and c["parameters"] and trigger in str(c["parameters"][0]):
                idx = i
                break
        if idx is None:
            print(f"  未找到 {evname}: 「{trigger}」")
            continue

        # 退到它前面的 101
        j = idx
        while j > 0 and lst[j]["code"] != 101:
            j -= 1

        ins = j if where == "before" else idx + 1
        block = show_cmds(pic)
        # 台词
        for line in lines:
            block.append({"code": 101, "indent": 0, "parameters": ["", 0, 0, 2, ""]})
            block.append({"code": 401, "indent": 0, "parameters": [line]})

        lst[ins:ins] = block
        print(f"  {evname}: 插入 {pic}（{len(block)} 条）")

        # 在该段剧情结束处隐藏图片
        # 简单策略：找到下一个 101（换人说话）或 301（战斗）或 102（选项），在那之前隐藏
        k = ins + len(block)
        while k < len(lst):
            if lst[k]["code"] in (301, 102, 0):
                break
            if lst[k]["code"] == 101 and k > ins + len(block):
                # 换人说话：如果还在这段里，先不隐藏
                pass
            k += 1
        # 在 k 之前隐藏
        lst[k:k] = hide_cmds()
        print(f"    隐藏点：{k}")

    for path, data in cache.items():
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())