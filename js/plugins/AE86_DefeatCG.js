//=============================================================================
// AE86_DefeatCG.js
//=============================================================================
/*:
 * @target MZ
 * @plugindesc 小怪战败 CG：GAME OVER 画面上按战败提示显示对应插图
 * @author AE86
 *
 * @help
 * 方案 A：改 Scene_Gameover，按变量 37（战败提示文本）判断显示哪张 CG。
 *
 *   洞窟（黏住）  → CG_S_01
 *   没有窗的房间  → CG_S_02
 *   数据缝隙      → CG_S_03
 *
 * 匹配规则：看文本里有没有关键字。
 */

(() => {
    "use strict";

    const CFG = {
        varDefeatText: 37,
        pictureId: 99,
    };

    // 关键字 -> 图片名
    const RULES = [
        { keys: ["拖进", "洞窟深处", "黏"], name: "CG_S_01" },
        { keys: ["没有窗", "房间"], name: "CG_S_02" },
        { keys: ["数据", "缝隙", "拆"], name: "CG_S_03" },
        { keys: ["箱子", "塞回"], name: "CG_S_02" },
        { keys: ["拎起来", "带走"], name: "CG_S_02" },
        { keys: ["围了上来", "按住"], name: "CG_S_01" },
    ];

    function pickPicture(text) {
        if (!text) return "";
        for (const r of RULES) {
            if (r.keys.some((k) => text.indexOf(k) >= 0)) return r.name;
        }
        return "";
    }

    // ------------------------------------------------------------------
    // Scene_Gameover：背景之后叠 CG
    // ------------------------------------------------------------------
    const _createBackground = Scene_Gameover.prototype.createBackground;
    Scene_Gameover.prototype.createBackground = function () {
        _createBackground.call(this);

        try {
            const text = $gameVariables.value(CFG.varDefeatText);
            const name = pickPicture(text);

            // 文字仍然显示（原来的逻辑在 AE86_Systems 里）
            if (name) {
                const sp = new Sprite();
                sp.bitmap = ImageManager.loadPicture(name);
                sp.x = 0;
                sp.y = 0;
                sp.scale.x = Graphics.width / 816;
                sp.scale.y = Graphics.height / 624;
                sp.opacity = 0;
                this.addChildAt(sp, 1);
                this._ae86CG = sp;
            }
        } catch (e) {
            /* 静默 */
        }
    };

    const _update = Scene_Gameover.prototype.update;
    Scene_Gameover.prototype.update = function () {
        _update.call(this);
        try {
            const sp = this._ae86CG;
            if (sp && sp.opacity < 255) {
                sp.opacity = Math.min(255, sp.opacity + 6);
            }
        } catch (e) {
            /* 静默 */
        }
    };
})();