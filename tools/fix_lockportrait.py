"""让 lockPortrait 真正隐藏立绘：改 _targetOpacity 而不是 _opacity。

Game_Picture.update() 每帧把 _opacity 朝 _targetOpacity 插值，
所以只改 _opacity 会被覆盖。
"""

import io

PATH = "js/plugins/AE86_Portrait.js"

with io.open(PATH, encoding="utf-8") as f:
    s = f.read()

start = s.find("AE.lockPortrait = function (on) {")
if start < 0:
    raise SystemExit("找不到 lockPortrait")

i = s.find("{", start)
depth = 0
end = i
for j in range(i, len(s)):
    if s[j] == "{":
        depth += 1
    elif s[j] == "}":
        depth -= 1
        if depth == 0:
            end = j + 1
            break

new_block = '''AE.lockPortrait = function (on) {
        this._portraitLock = !!on;
        if (on) {
            this._portraitName = "";
            // 改 target 而不是当前值（update 每帧会覆盖 _opacity）
            try {
                const pic = $gameScreen.picture(PICTURE_ID);
                if (pic) {
                    pic._targetOpacity = 0;
                    pic._opacity = 0;
                    pic._duration = 0;
                }
            } catch (e) {
                /* 静默 */
            }
        }
    };'''

s = s[:start] + new_block + s[end:]

with io.open(PATH, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)

print("已改为改 targetOpacity")
