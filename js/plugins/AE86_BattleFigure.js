//=============================================================================
// AE86_BattleFigure.js
//=============================================================================
/*:
 * @target MZ
 * @plugindesc 战斗立绘：战斗中用图片显示薇薇，按 HP 换表情
 * @author AE86
 *
 * @help
 * 正面视角下，在战斗画面左下角叠加薇薇的战斗立绘。
 *
 * 按 HP 比例自动换图：
 *   HP > 50%  → ViviBattle_Idle
 *   HP 20-50% → ViviBattle_Hurt
 *   HP 1-20%  → ViviBattle_Critical
 *   HP = 0    → ViviBattle_Down
 *
 * 施法/受击时会短暂切到 Cast/Hurt。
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

    // 状态 -> 图片名
    const BY_HP = [
        { max: 0.0001, name: "ViviBattle_Down" },
        { max: 0.2, name: "ViviBattle_Critical" },
        { max: 0.5, name: "ViviBattle_Hurt" },
        { max: 1.01, name: "ViviBattle_Idle" },
    ];

    function nameForHp(actor) {
        if (!actor) return "ViviBattle_Idle";
        const rate = actor.mhp > 0 ? actor.hp / actor.mhp : 0;
        if (actor.isDead() || rate <= 0) return "ViviBattle_Down";
        for (const row of BY_HP) {
            if (rate <= row.max) return row.name;
        }
        return "ViviBattle_Idle";
    }

    // ------------------------------------------------------------------
    // 战斗场景：加一个立绘 Sprite
    // ------------------------------------------------------------------
    const _Scene_Battle_create = Scene_Battle.prototype.create;
    Scene_Battle.prototype.create = function () {
        _Scene_Battle_create.call(this);
        try {
            this._ae86Figure = new Sprite();
            const bmp = new Bitmap(FIG.width, FIG.height);
            this._ae86Figure.bitmap = bmp;
            this._ae86Figure.x = FIG.x;
            this._ae86Figure.y = FIG.y;
            this._ae86Figure.scale.x = FIG.scale / 100;
            this._ae86Figure.scale.y = FIG.scale / 100;
            this._ae86Figure.opacity = 0;
            this._ae86FigureName = "";
            // 加在下层（不挡窗口）
            this.addChild(this._ae86Figure);
        } catch (e) {
            /* 静默 */
        }
    };

    /** 换图 */
    Scene_Battle.prototype.ae86SetFigure = function (name, immediate) {
        if (!this._ae86Figure || this._ae86FigureName === name) return;
        this._ae86FigureName = name;
        const bmp = ImageManager.loadPicture(name);
        bmp.addLoadListener(() => {
            if (this._ae86Figure) {
                this._ae86Figure.bitmap = bmp;
                if (immediate) this._ae86Figure.opacity = 255;
            }
        });
    };

    // ------------------------------------------------------------------
    // 更新：按 HP 换图 + 淡入
    // ------------------------------------------------------------------
    const _Scene_Battle_update = Scene_Battle.prototype.update;
    Scene_Battle.prototype.update = function () {
        _Scene_Battle_update.call(this);
        try {
            const fig = this._ae86Figure;
            if (!fig) return;

            // 淡入
            if (fig.opacity < 255) fig.opacity = Math.min(255, fig.opacity + 8);

            // 找到薇薇
            const actor = $gameParty.members()[0];
            if (!actor) return;

            const want = nameForHp(actor);
            if (want !== this._ae86FigureName) this.ae86SetFigure(want, true);
        } catch (e) {
            /* 静默 */
        }
    };

    // ------------------------------------------------------------------
    // 受击时切 Hurt
    // ------------------------------------------------------------------
    const _Game_Battler_onDamage = Game_Battler.prototype.onDamage;
    Game_Battler.prototype.onDamage = function (value) {
        _Game_Battler_onDamage.call(this, value);
        try {
            if (this.isActor && this.isActor() && this.actorId && this.actorId() === 1) {
                const scene = SceneManager._scene;
                if (scene instanceof Scene_Battle) {
                    scene.ae86SetFigure("ViviBattle_Hurt", true);
                }
            }
        } catch (e) {
            /* 静默 */
        }
    };

    // 施法时切 Cast
    const _Game_Actor_performAction = Game_Actor.prototype.performAction;
    Game_Actor.prototype.performAction = function (action) {
        _Game_Actor_performAction.call(this, action);
        try {
            if (this.actorId() === 1 && action && action.isSkill()) {
                const scene = SceneManager._scene;
                if (scene instanceof Scene_Battle) {
                    scene.ae86SetFigure("ViviBattle_Cast", true);
                }
            }
        } catch (e) {
            /* 静默 */
        }
    };
})();