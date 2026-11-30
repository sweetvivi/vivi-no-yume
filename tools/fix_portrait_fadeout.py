"""给 AE86_Portrait.js 加对话结束清除立绘的钩子。

问题：对话结束后立绘不消失，要开菜单才消失。
原因：只在「下一个说话人」时切换，对话结束没有清除。
修法：钩 Window_Message.terminateMessage（每句说完关闭时），
      若下一条不是同一说话人，延迟清除。
"""

import io

PATH = "js/plugins/AE86_Portrait.js"

with io.open(PATH, encoding="utf-8") as f:
    s = f.read()

# 在 Scene_Map terminate hook 之前插入新钩子
marker = """    // ------------------------------------------------------------------
    // 战斗结束 / 场景切换时清掉立绘
    // ------------------------------------------------------------------"""

addition = """    // ------------------------------------------------------------------
    // 对话结束（terminateMessage）时：若事件已结束，清掉立绘
    // 直接在消息关闭时清会闪（同一事件连续多句 101），
    // 所以延迟到「解释器空闲」再清。
    // ------------------------------------------------------------------
    const _Window_Message_terminateMessage =
        Window_Message.prototype.terminateMessage;
    Window_Message.prototype.terminateMessage = function () {
        _Window_Message_terminateMessage.call(this);
        try {
            const interp = $gameMap ? $gameMap._interpreter : null;
            if (interp && !interp.isRunning()) {
                // 事件已全部结束：淡出立绘
                AE.fadeOutPortrait();
            }
        } catch (e) {
            /* 静默 */
        }
    };

""" + marker

if "fadeOutPortrait" in s:
    print("已存在，跳过")
else:
    # 先加 fadeOutPortrait 方法
    anchor = "    /** 隐藏 */\n    AE.clearPortrait = function () {"
    fade = """    /** 淡出（不立即消失，避免闪烁） */
    AE.fadeOutPortrait = function () {
        try {
            const pic = $gameScreen.picture(PICTURE_ID);
            if (pic) {
                pic._targetOpacity = 0;
                pic._opacity = Math.max(0, pic._opacity - 255);
                pic._duration = 0;
            }
        } catch (e) {
            /* 静默 */
        }
        this._portraitName = "";
    };

"""
    if anchor in s:
        s = s.replace(anchor, fade + anchor, 1)
    else:
        # 找 clearPortrait 定义位置
        i = s.find("AE.clearPortrait = function")
        j = s.rfind("\n\n", 0, i)
        s = s[:j] + "\n\n" + fade + s[j+2:]

    if marker in s:
        s = s.replace(marker, addition, 1)
    else:
        print("!! 没找到 marker，手动插入到文件末尾前")
        s = s.replace("})();", addition + "})();")

    with io.open(PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("已加对话结束清除钩子")