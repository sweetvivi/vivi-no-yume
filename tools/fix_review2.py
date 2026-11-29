"""把「回顾」改成纯条件分支，不用脚本（避免 $ 问题）。"""

import io
import json

MAP = "data/Map002.json"


def cond_switch(sw):
    return {"code": 111, "indent": 0, "parameters": [0, sw, 0]}


def say(text, indent=1):
    return [
        {"code": 101, "indent": indent, "parameters": ["", 0, 0, 2, ""]},
        {"code": 401, "indent": indent, "parameters": [text]},
    ]


with io.open(MAP, encoding="utf-8") as f:
    data = json.load(f)

ev = next(e for e in data["events"] if e and e.get("name") == "回顾")
lst = ev["pages"][0]["list"]

# 找到「看到哪了」分支的位置（第一个 402）
i402 = next(i for i, c in enumerate(lst) if c["code"] == 402)

# 找到这个分支的结束（下一个 0）
iend = next(i for i in range(i402, len(lst)) if lst[i]["code"] == 0)

# 新分支内容：从最远的章节往下判断
# 开关 6→终章，5→第四章，4→第三章，3→第二章，1→第一章
block = []
stages = [
    (6, "终章　评估之塔"),
    (5, "第四章　王座间"),
    (4, "第三章　未来层"),
    (3, "第二章　现代层"),
    (1, "第一章　祝化洞窟"),
]
for sw, title in stages:
    block.append(cond_switch(sw))
    block.extend(say(title, 1))
    block.append({"code": 0, "indent": 1, "parameters": []})
    block.append({"code": 412, "indent": 0, "parameters": []})

# 都没有的情况
block.extend(say("还是空的。", 1))

lst[i402 + 1:iend] = block

with io.open(MAP, "w", encoding="utf-8", newline="\n") as f:
    json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

print(f"替换为条件分支（{len(block)} 条）")