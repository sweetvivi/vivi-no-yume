"""重建 plugins.js 结尾，保证 AE86 三个插件都在且格式正确。"""

import io
import json
import re

PATH = "js/plugins.js"

with io.open(PATH, encoding="utf-8") as f:
    s = f.read()

idx = s.find('{"name": "AE86_Portrait"')
if idx < 0:
    idx = s.find('{"name": "AE86_BattleFigure"')
if idx < 0:
    raise SystemExit("找不到 AE86 条目")

head = s[:idx]
tail = (
    '{"name": "AE86_Portrait", "status": true, '
    '"description": "立绘系统：对话时自动显示说话人的立绘", "parameters": {}},\n'
    '{"name": "AE86_BattleFigure", "status": true, '
    '"description": "战斗立绘：按 HP 换表情", "parameters": {}}\n'
    "];\n"
)

new = head + tail
with io.open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write(new)

pattern = re.compile(r"var \$plugins\s*=\s*(\[.*\])\s*;", re.S)
m = pattern.search(new)
if not m:
    raise SystemExit("正则没匹配到")

data = json.loads(m.group(1))
print(f"解析成功，插件 {len(data)} 个")
for i, pl in enumerate(data):
    if "AE86" in pl["name"]:
        print(f"  {i:2d} {pl['name']:<22} {pl['status']}")