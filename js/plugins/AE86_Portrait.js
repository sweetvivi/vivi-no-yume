//=============================================================================
// AE86_Portrait.js
//=============================================================================
/*:
 * @target MZ
 * @plugindesc 立绘系统：对话时自动显示说话人的立绘
 * @author AE86
 *
 * @help
 * 说话时自动显示立绘；旁白时淡出。
 *
 * 事件脚本（355）里可以用：
 *   AE86.setPortrait('Xiaobing_Fear');   切换表情
 *   AE86.clearPortrait();                强制隐藏
 *   AE86.portraitSide('left'|'right');   换边
 *
 * 立绘放在 img/pictures/，512x512。
 */

(() => {
    "use strict";

    const PICTURE_ID = 100;
    const SCALE = 72;  // 512 的 72% = 369px
    // 立绘显示位置（画面 816x624）
    const SIDE = {
        right: { x: 600, y: 235 },
        left: { x: 256, y: 300 },
        center: { x: 408, y: 235 },
    };

    // 说话人 -> 默认立绘
    const DEFAULTS = {
        薇薇: "Vivi_Normal",
        小小薇: "XXW_Normal",
        小冰: "Xiaobing_Normal",
        祝祝修女: "Nun_Bust_Blind",
        观者: "Watcher_Bust",
        超级AI: "AI_Bust",
        科学家: "Scientist_Bust",
        // 以下复用：用同一个立绘代表整个群友
        // （暂时没有独立立绘，用小小薇/薇薇的顶上，避免空白）
    };

    // 用「您」的角色，立绘放左边（对方在右边）
    const LEFT_SIDE = new Set(["小冰", "祝祝修女", "观者", "超级AI", "科学家"]);

    const AE = (window.AE86 = window.AE86 || {});

    AE._portraitName = "";
    AE._portraitSide = "right";
    AE._portraitLock = false;   // true 时禁用自动立绘（CG 演出时用）

    /** 锁定/解锁自动立绘 */
    AE.lockPortrait = function (on) {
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
    };;;;

    /** 当前立绘名 */
    AE.portrait = function () {
        return this._portraitName;
    };

    /** 换边 */
    AE.portraitSide = function (side) {
        this._portraitSide = side;
        if (this._portraitName) this._show(this._portraitName, 0);
    };

    /** 显示指定立绘（切换） */
    AE.setPortrait = function (name, opacity) {
        if (!name) return this.clearPortrait();
        this._show(name, opacity === undefined ? 255 : opacity);
    };

    /** 淡出（不立即消失，避免闪烁） */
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

    /** 隐藏 */
    AE.clearPortrait = function () {
        this._portraitName = "";
        $gameScreen.erasePicture(PICTURE_ID);
    };

    AE._show = function (name, opacity) {
        const changed = name !== this._portraitName;
        this._portraitName = name;

        const pos = SIDE[this._portraitSide] || SIDE.right;
        // 512x512，scale 100%
        $gameScreen.showPicture(PICTURE_ID, name, 1, pos.x, pos.y, SCALE, SCALE, opacity, 0);

        if (changed && opacity === 0) {
            // 淡入
            $gameScreen.movePicture(PICTURE_ID, 1, pos.x, pos.y, SCALE, SCALE, 255, 0, 20);
        }
    };

    /** 根据说话人自动显示 */
    AE.autoPortrait = function (speaker) {
        if (!speaker) {
            // 旁白：保留当前立绘（不要清），
            // 否则「旁白-说话-旁白」的场景会频繁闪烁。
            // 需要清的时候用 AE86.clearPortrait()。
            return;
        }
        if (this._portraitLock) return;
        const def = DEFAULTS[speaker];
        if (!def) {
            // 没有立绘的说话人：保持当前立绘
            return;
        }
        this._portraitSide = LEFT_SIDE.has(speaker) ? "left" : "right";
        if (this._portraitName === def) return;
        this._show(def, 0);
    };

    // ------------------------------------------------------------------
    // 拦截 Show Text（101）
    // 注意：MZ 的 command101 签名是 function(params)，参数从 arguments 传进来，
    // 不是读 this._params。所以必须用 apply(this, arguments) 透传。
    // ------------------------------------------------------------------
    const _command101 = Game_Interpreter.prototype.command101;
    Game_Interpreter.prototype.command101 = function (params) {
        const speaker = params && params[4] ? params[4] : "";
        try {
            AE.autoPortrait(speaker);
        } catch (e) {
            // 静默
        }
        return _command101.apply(this, arguments);
    };

    // ------------------------------------------------------------------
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

    // ------------------------------------------------------------------
    // 战斗结束 / 场景切换时清掉立绘
    // ------------------------------------------------------------------
    const _Scene_Map_terminate = Scene_Map.prototype.terminate;
    Scene_Map.prototype.terminate = function () {
        try {
            AE.clearPortrait();
        } catch (e) {
            /* 静默 */
        }
        _Scene_Map_terminate.call(this);
    };
})();
