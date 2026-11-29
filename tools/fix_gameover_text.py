"""让 Scene_Gameover 的战败文本显示在下方，带半透明底。

AE86_Systems.js 里的 createBackground 用 Window_Base 画文字，
这里改成靠下 + 加底色，避免挡住 CG 主体。
"""

import io

PATH = "js/plugins/AE86_Systems.js"

with io.open(PATH, encoding="utf-8") as f:
    s = f.read()

start = s.find("const _Scene_Gameover_createBackground")
if start < 0:
    raise SystemExit("找不到 createBackground hook")

# 找到这一段结束（下一个 const _Scene_ 或注释块）
end = s.find("// ------------------------------------------------------------------", start)
if end < 0:
    end = start + 1200

old = s[start:end]

new = '''const _Scene_Gameover_createBackground =
        Scene_Gameover.prototype.createBackground;
    Scene_Gameover.prototype.createBackground = function () {
        _Scene_Gameover_createBackground.call(this);
        const msg = $gameVariables.value(CFG.varDefeatText);
        if (!msg) return;
        $gameVariables.setValue(CFG.varDefeatText, "");
        // 靠下显示，带半透明底，不挡 CG
        const h = 110;
        const y = Graphics.height - h - 40;
        const win = new Window_Base(
            new Rectangle(40, y, Graphics.width - 80, h)
        );
        win.opacity = 160;
        win.contentsOpacity = 255;
        win.contents.fontSize = 20;
        win.changeTextColor("#f0e8ff");
        win.drawTextEx(String(msg), 30, 20);
        this.addChild(win);
    };

    '''

s = s[:start] + new + s[end:]

with io.open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)

print("已改 Scene_Gameover 文本位置")