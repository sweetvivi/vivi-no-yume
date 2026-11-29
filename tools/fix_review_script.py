"""修「回顾」事件的脚本（PowerShell 吃掉了 $）。"""

import io
import json

MAP = "data/Map002.json"

SCRIPT = (
    "var s='\u4ec0\u4e48\u90fd\u6ca1\u5199\u3002'; "
    "if(.value(1)) s='\u7b2c\u4e00\u7ae0\u3000\u795d\u5316\u6d1e\u7a9f'; "
    "if(.value(3)) s='\u7b2c\u4e8c\u7ae0\u3000\u73b0\u4ee3\u5c42'; "
    "if(.value(4)) s='\u7b2c\u4e09\u7ae0\u3000\u672a\u6765\u5c42'; "
    "if(.value(5)) s='\u7b2c\u56db\u7ae0\u3000\u738b\u5ea7\u95f4'; "
    "if(.value(6)) s='\u7ec8\u7ae0\u3000\u8bc4\u4f30\u4e4b\u5854'; "
    ".setValue(38, s);"
)

with io.open(MAP, encoding="utf-8") as f:
    data = json.load(f)

ev = next(e for e in data["events"] if e and e.get("name") == "回顾")
lst = ev["pages"][0]["list"]

fixed = 0
for c in lst:
    if c["code"] == 355:
        c["parameters"][0] = SCRIPT
        fixed += 1

with io.open(MAP, "w", encoding="utf-8", newline="\n") as f:
    json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

print(f"修正 {fixed} 条")
print("脚本:", SCRIPT[:80], "...")