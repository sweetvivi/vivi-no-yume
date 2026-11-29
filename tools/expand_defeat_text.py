"""给各层小怪战败写完整的「被怎么样」描述。

现在的文本太短（一句），改成 2-3 句，和 CG 画面配合。
变量 37 存多行文本，Window_Base 的 drawTextEx 支持换行。
"""

import io

PATH = "js/plugins/AE86_Systems.js"

with io.open(PATH, encoding="utf-8") as f:
    s = f.read()

# 替换 processDefeat 里的 text 赋值
old_start = s.find("            let text = \"\";")
old_end = s.find("            $gameVariables.setValue(CFG.varDefeatText, text);")

if old_start < 0 or old_end < 0:
    raise SystemExit("找不到 processDefeat 的 text 块")

new_block = '''            let text = "";
            if (/宝箱怪/.test(names)) {
                text = "被塞回了箱子里。\\n盖子从外面合上了。\\n里面很黑，而且很窄。";
            } else if (/史莱姆|祝·树/.test(names)) {
                text = "被黏住了，一路拖进洞窟深处。\\n石子的声音很近。\\n它们没有停下来的意思。";
            } else if (/鸦|无人机|侦察机/.test(names)) {
                text = "被拎起来带走了。\\n风很大。\\n不知道飞了多久。";
            } else if (/机械|蜈蚣|守卫机|哨兵/.test(names)) {
                text = "被关进了一间没有窗的房间。\\n门从外面锁上。\\n只有门缝底下一条光。";
            } else if (/影子|雾怪|雕像/.test(names)) {
                text = "被拖进了数据的缝隙。\\n周围的墙一格一格散开。\\n然后重新排了一遍。";
            } else if (/群友/.test(names)) {
                text = "被按住了。\\n它们围了上来。\\n谁也没有说话。";
            } else if (/修女/.test(names)) {
                text = "被按在墙上。\\n烛光晃了一下。\\n走廊尽头有扇门。";
            } else if (/科学家/.test(names)) {
                text = "被推进了实验舱。\\n舱门合上了。\\n外面传来拧瓶盖的声音。";
            }
'''

s = s[:old_start] + new_block + s[old_end:]

with io.open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)

print("已扩充战败文本")