"""修立绘插入位置错误。

问题：
    101 (说话人)     <- command101 只收集紧跟其后的 401
    355 setPortrait   <- 插在这里会打断收集
    401 台词          <- 这句会被丢掉！

修法：把 355 移到 101 之前。
    355 setPortrait
    101 (说话人)
    401 台词
"""

import io
import json
import glob

FILES = (
    sorted(glob.glob("data/Map[0-9][0-9][0-9].json"))
    + ["data/CommonEvents.json", "data/Troops.json"]
)


def fix_list(lst):
    """把 101 之后紧跟的 355 移到 101 之前。返回修了几处。"""
    fixed = 0
    i = 0
    while i < len(lst) - 1:
        c = lst[i]
        nxt = lst[i + 1]
        if c["code"] == 101 and nxt["code"] == 355:
            # 确认 355 后面是 401（说明这句台词被孤立了）
            if i + 2 < len(lst) and lst[i + 2]["code"] == 401:
                cmd = lst.pop(i + 1)
                lst.insert(i, cmd)
                fixed += 1
                i += 2
                continue
        i += 1
    return fixed


def main() -> int:
    total = 0
    for path in FILES:
        with io.open(path, encoding="utf-8") as f:
            data = json.load(f)

        n = 0
        if "events" in data:
            for e in data.get("events") or []:
                if e:
                    for pg in e["pages"]:
                        n += fix_list(pg["list"])
        elif isinstance(data, list):
            for e in data:
                if not e:
                    continue
                if "list" in e:
                    n += fix_list(e["list"])
                for pg in e.get("pages", []):
                    n += fix_list(pg["list"])

        if n:
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
            print(f"  {path}: 修 {n} 处")
            total += n

    print(f"\n共修 {total} 处")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())