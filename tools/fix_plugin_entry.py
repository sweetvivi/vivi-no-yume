"""把 plugins.js 的结尾重写正确。

原状态（坏的）：
    {"name": "AE86_Systems", ...}
    {name:AE86_Portrait,status:true,...},
    ];

目标：
    {"name": "AE86_Systems", ...},
    {"name": "AE86_Portrait", ...}
    ];
"""

import io
import json
import re

PATH = "js/plugins.js"

with io.open(PATH, encoding="utf-8") as f:
    text = f.read()

# 找到 AE86_Systems 那条的开头
idx = text.find('{"name": "AE86_Systems"')
if idx < 0:
    raise SystemExit("找不到 AE86_Systems")

head = text[:idx]
tail = (
    '{"name": "AE86_Systems", "status": true, '
    '"description": "AE86 核心系统：形态切换、束缚、QTE、色情条", "parameters": {}},\n'
    '{"name": "AE86_Portrait", "status": true, '
    '"description": "立绘系统：对话时自动显示说话人的立绘", "parameters": {}}\n'
    "];\n"
)

new_text = head + tail

with io.open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write(new_text)

# 验证
m = re.search(r"var \$plugins\s*=\s*(\[.*\])\s*;", new_text, re.S)
data = json.loads(m.group(1))
print(f"解析成功，插件 {len(data)} 个")
for i, p in enumerate(data):
    if "AE86" in p["name"]:
        print(f"  {i:2d} {p['name']:<20} {p['status']}")
