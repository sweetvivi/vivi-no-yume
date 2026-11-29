"""重建 plugins.js 结尾：保留全部 AE86 插件，格式合法。"""

import io
import json
import re

PATH = "js/plugins.js"

# 所有要保证存在的 AE86 插件（按加载顺序）
AE86_PLUGINS = [
    ("AE86_Portrait", "立绘系统：对话时自动显示说话人的立绘"),
    ("AE86_BattleFigure", "战斗立绘：按 HP 换表情"),
    ("AE86_DefeatCG", "小怪战败CG"),
    ("AE86_Systems", "AE86 核心系统：形态切换、束缚、QTE、色情条"),
]

with io.open(PATH, encoding="utf-8") as f:
    s = f.read()

# 找到第一个 AE86 插件的位置（从那里往后全部重写）
idx = None
for name, _ in AE86_PLUGINS:
    i = s.find('{"name": "%s"' % name)
    if i >= 0 and (idx is None or i < idx):
        idx = i
if idx is None:
    # 没有任何 AE86 插件：插到数组末尾
    idx = s.rfind("]")

head = s[:idx]
lines = []
for i, (name, desc) in enumerate(AE86_PLUGINS):
    comma = "," if i < len(AE86_PLUGINS) - 1 else ""
    lines.append(
        '{"name": "%s", "status": true, "description": "%s", "parameters": {}}%s\n'
        % (name, desc, comma)
    )
tail = "".join(lines) + "];\n"

new = head + tail
with io.open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write(new)

pattern = re.compile(r"var \$plugins\s*=\s*(\[.*\])\s*;", re.S)
m = pattern.search(new)
data = json.loads(m.group(1))
print(f"插件总数 {len(data)}")
for i, p in enumerate(data):
    if "AE86" in p["name"]:
        print(f"  {i:2d} {p['name']:<22} {p['status']}")