"""修「回顾」：「还是空的。」应该只在没有任何进度时显示。

改法：用 111 条件分支 + 412 else，把所有章节判断包在一个大 if 里。
用变量做标记：先假设有进度，最后判断。
"""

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

i402 = next(i for i, c in enumerate(lst) if c["code"] == 402)
iend = next(i for i in range(i402, len(lst)) if lst[i]["code"] == 0)

# 结构：从最远往后判断，每个条件分支里「显示并跳出」
# 用 115（exit event）不行，因为后面还有选项
# 改用：最远优先，一旦匹配就只显示那一个，其余用嵌套
stages = [
    (6, "终章　评估之塔"),
    (5, "第四章　王座间"),
    (4, "第三章　未来层"),
    (3, "第二章　现代层"),
    (1, "第一章　祝化洞窟"),
]

# 反向构建嵌套：从最后一个往前包
block = []
for idx, (sw, title) in enumerate(stages):
    block.append(cond_switch(sw))
    block.extend(say(title, 1 + idx))
    # 如果这不是最后一个 stage，需要 else 里继续判断
    # 简单做法：直接按最远优先排列，每个分支独立显示
    block.append({"code": 0, "indent": 1 + idx, "parameters": []})
    block.append({"code": 412, "indent": idx, "parameters": []})

# 用变量 38 做标记：有任何一个为真就设为 1
mark = [
    {"code": 122, "indent": 0, "parameters": [38, 38, 0, 0, 0]},
]
for sw, _ in stages:
    mark.append(cond_switch(sw))
    mark.append({"code": 122, "indent": 1, "parameters": [38, 38, 0, 0, 1]})
    mark.append({"code": 0, "indent": 1, "parameters": []})
    mark.append({"code": 412, "indent": 0, "parameters": []})

# 判断 var38 == 0 时显示「还是空的」
empty_check = [
    {"code": 111, "indent": 0, "parameters": [1, 38, 1, 0, 0]},
    *say("还是空的。", 1),
    {"code": 0, "indent": 1, "parameters": []},
    {"code": 412, "indent": 0, "parameters": []},
]

new_block = mark + block + empty_check
lst[i402 + 1:iend] = new_block

with io.open(MAP, "w", encoding="utf-8", newline="\n") as f:
    json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

print(f"重写（{len(new_block)} 条）")