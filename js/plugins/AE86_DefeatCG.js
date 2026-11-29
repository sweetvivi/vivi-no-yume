//=============================================================================
// AE86_DefeatCG.js
//=============================================================================
/*:
 * @target MZ
 * @plugindesc 小怪战败 CG：GAME OVER 画面上显示对应插图
 * @author AE86
 *
 * @help
 * 改 Scene_Gameover，按变量 37（战败提示文本）判断显示哪张 CG。
 *
 *   洞窟（被黏住/拖进）  → CG_S_01
 *   没有窗的房间/牢房    → CG_S_02
 *   数据缝隙/被拆解      → CG_S_03
 *
 * CG 铺满全屏，上面的文字用 Window_Base 叠。
 */

(() => {
    "use strict";

    const CFG = {
        varDefeatText: 37,
        width: 816,
        height: 624,
    };

    // 关键字 -> 图片名（顺序重要，先匹配先生效）
    const RULES = [
        { keys: ["拖进", "洞窟深处", "黏", "粘"], name: "CG_S_01" },
        { keys: ["没有窗", "房间", "关进", "牢"], name: "CG_S_02" },
        { keys: ["数据", "缝隙", "拆", "小块"], name: "CG_S_03" },
        { keys: ["箱子", "塞回"], name: "CG_S_02" },
        { keys: ["拎起来", "带走"], name: "CG_S_02" },
        { keys: ["围了上来", "按住"], name: "CG_S_01" },
        { keys: ["数据的缝隙"], name: "CG_S_03" },
    ];

    function pickPicture(text) {
        if (!text) return "";
        for (const r of RULES) {
            for (const k of r.keys) {
                if (text.indexOf(k) >= 0) return r.name;
            }
        }
        return "";
    }

    // ------------------------------------------------------------------
    // Scene_Gameover
    // ------------------------------------------------------------------
    const _createBackground = Scene_Gameover.prototype.createBackground;
    Scene_Gameover.prototype.createBackground = function () {
        _createBackground.call(this);

        try {
            const text = $gameVariables.value(CFG.varDefeatText);
            const name = pickPicture(text);

            if (name) {
                // 盖住原来那张 GAME OVER 图
                const sp = new Sprite();
                sp.bitmap = ImageManager.loadPicture(name);
                sp.x = 0;
                sp.y = 0;
                sp.scale.x = Graphics.width / CFG.width;
                sp.scale.y = Graphics.height / CFG.height;
                sp.opacity = 0;
                this.addChild(sp);
                this._ae86CG = sp;
                this._ae86CGName = name;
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
                sp.opacity = Math.min(255, sp.opacity + 8);
            }
        } catch (e) {
            /* 静默 */
        }
    };

    // 清掉变量，避免下次误用
    const _start = Scene_Gameover.prototype.start;
    Scene_Gameover.prototype.start = function () {
        _start.call(this);
        try {
            $gameVariables.setValue(CFG.varDefeatText, "");
        } catch (e) {
            /* 静默 */
        }
    };
})();