//=============================================================================
// AE86_BattleFigure.js
//=============================================================================
/*:
 * @target MZ
 * @plugindesc 战斗立绘：按 HP 显示常驻状态，受击时短暂切受伤
 * @author AE86
 *
 * @help
 * 战斗画面左下角叠加薇薇的战斗立绘。
 *
 * 常驻状态（按 HP）：
 *   HP > 20%  → ViviBattle_Idle       （待机）
 *   HP ≤ 20%  → ViviBattle_Critical   （濒死，一直保持）
 *   HP = 0    → ViviBattle_Down       （倒下）
 *
 * 临时状态：
 *   受击时 → ViviBattle_Hurt（显示约 0.5 秒后回到常驻状态）
 *   施法时 → ViviBattle_Cast（显示约 0.6 秒后回到常驻状态）
 */

(() => {
    "use strict";

    const AE = (window.AE86 = window.AE86 || {});

    const FIG = {
        width: 512,
        height: 512,
        scale: 48,   // 512 的 48% = 246px
        x: 40,       // 左下角
        y: 250,
    };

    // 受击/施法表情持续帧数
    const FLASH_FRAMES = 30;

    /** 常驻状态（只看 HP） */
    function baseName(actor) {
        if (!actor || actor.isDead() || actor.hp <= 0) return "ViviBattle_Down";
        const rate = actor.mhp > 0 ? actor.hp / actor.mhp : 1;
        return rate <= 0.2 ? "ViviBattle_Critical" : "ViviBattle_Idle";
    }

    // ------------------------------------------------------------------
    // 场景创建
    // ------------------------------------------------------------------
    const _Scene_Battle_create = Scene_Battle.prototype.create;
    Scene_Battle.prototype.create = function () {
        _Scene_Battle_create.call(this);
        try {
            const sp = new Sprite();
            sp.bitmap = new Bitmap(FIG.width, FIG.height);
            sp.x = FIG.x;
            sp.y = FIG.y;
            sp.scale.x = FIG.scale / 100;
            sp.scale.y = FIG.scale / 100;
            sp.opacity = 0;
            this._ae86Fig = sp;
            this._ae86FigName = "";
            this._ae86Flash = 0;      // 临时表情剩余帧数
            this._ae86FlashName = "";
            this.addChild(sp);
        } catch (e) {
            /* 静默 */
        }
    };

    /** 切图 */
    Scene_Battle.prototype.ae86Set = function (name) {
        if (!this._ae86Fig || this._ae86FigName === name) return;
        this._ae86FigName = name;
        const bmp = ImageManager.loadPicture(name);
        bmp.addLoadListener(() => {
            if (this._ae86Fig) this._ae86Fig.bitmap = bmp;
        });
    };

    /** 触发临时表情 */
    Scene_Battle.prototype.ae86Flash = function (name, frames) {
        if (!this._ae86Fig) return;
        this._ae86Flash = frames || FLASH_FRAMES;
        this._ae86FlashName = name;
        this.ae86Set(name);
    };

    // ------------------------------------------------------------------
    // update
    // ------------------------------------------------------------------
    const _Scene_Battle_update = Scene_Battle.prototype.update;
    Scene_Battle.prototype.update = function () {
        _Scene_Battle_update.call(this);
        try {
            const sp = this._ae86Fig;
            if (!sp) return;

            // 淡入
            if (sp.opacity < 255) sp.opacity = Math.min(255, sp.opacity + 8);

            const actor = $gameParty.members()[0];
            if (!actor) return;

            const base = baseName(actor);

            // 临时表情倒计时
            if (this._ae86Flash > 0) {
                this._ae86Flash--;
                if (this._ae86Flash === 0) {
                    // 回到常驻状态
                    this.ae86Set(base);
                }
                return;
            }

            // 常驻状态
            this.ae86Set(base);
        } catch (e) {
            /* 静默 */
        }
    };

    // ------------------------------------------------------------------
    // 受击 → 临时 Hurt
    // ------------------------------------------------------------------
    const _Game_Battler_onDamage = Game_Battler.prototype.onDamage;
    Game_Battler.prototype.onDamage = function (value) {
        _Game_Battler_onDamage.call(this, value);
        try {
            if (this.isActor && this.isActor() && this.actorId() === 1) {
                const scene = SceneManager._scene;
                if (scene instanceof Scene_Battle) {
                    // 倒下时不显示 Hurt
                    if (this.hp > 0) scene.ae86Flash("ViviBattle_Hurt");
                }
            }
        } catch (e) {
            /* 静默 */
        }
    };

    // ------------------------------------------------------------------
    // 施法 → 临时 Cast
    // ------------------------------------------------------------------
    const _Game_Actor_performAction = Game_Actor.prototype.performAction;
    Game_Actor.prototype.performAction = function (action) {
        _Game_Actor_performAction.call(this, action);
        try {
            if (this.actorId() === 1 && action && action.isSkill() && this.hp > 0) {
                const scene = SceneManager._scene;
                if (scene instanceof Scene_Battle) {
                    scene.ae86Flash("ViviBattle_Cast", 36);
                }
            }
        } catch (e) {
            /* 静默 */
        }
    };
})();