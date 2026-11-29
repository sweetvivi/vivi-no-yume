"""把立绘缩放后导入 img/pictures/。

原图都是 2048x2048，缩到 512x512（1/4）。
文件名改成 ASCII，MZ 对中文文件名支持不好。
"""

import io
import sys
from pathlib import Path

from PIL import Image

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SRC = Path(r"D:\other\rpgmakerMZ\project\立绘CG插图")
DST = Path(r"D:\other\rpgmakerMZ\project\project1\img\pictures")
SIZE = 512

# 原文件名（不含 .png）-> 目标名
MAP = {
    # 小冰
    "小冰害怕表情上半身": "Xiaobing_Fear",
    "小冰开心表情上半身": "Xiaobing_Happy",
    "小冰通常放松表情上半身": "Xiaobing_Normal",
    "小冰阴冷表情上半身": "Xiaobing_Cold",
    "小冰立绘（永雏塔菲的打扮，卡通画风，与其他角色格格不入的画风）": "Xiaobing_Full",
    # 修女
    "祝祝修女立绘（没有蒙眼布的状态）": "Nun_Full_Open",
    "祝祝修女立绘（蒙眼布的状态，通常对外表现为此态）": "Nun_Full_Blind",
    "祝祝修女角色上半身（带有蒙眼布）": "Nun_Bust_Blind",
    "祝祝修女角色上半身（没有蒙眼布）": "Nun_Bust_Open",
    # 观者
    "观者侧身立绘": "Watcher_Side",
    "观者立绘": "Watcher_Full",
    "观者通常表情上半身": "Watcher_Bust",
    # 超级AI
    "超级AI化身的反派美少女角色上半身": "AI_Bust",
    "超级AI化身的反派美少女角色立绘": "AI_Full",
    # 科学家
    "邪恶女科学家角色上半身": "Scientist_Bust",
    "邪恶女科学家角色立绘": "Scientist_Full",
    # 小小薇
    "小小薇害羞状态（上半身）": "XXW_Shy",
    "小小薇开心状态（上半身）": "XXW_Happy",
    "小小薇无奈状态（上半身）": "XXW_Helpless",
    "小小薇立绘": "XXW_Full",
    "小小薇通常状态（上半身）": "XXW_Normal",
    "小小薇难过状态（上半身）": "XXW_Sad",
    # 薇薇战斗
    "朴素魔法使一张使用魔法战斗的画面立绘": "ViviBattle_Cast",
    "朴素魔法使受到敌怪攻击的画面立绘": "ViviBattle_Hurt",
    "朴素魔法使处于战斗状态的画面立绘": "ViviBattle_Idle",
    "朴素魔法使状态非常差的画面立绘（如果生命值低于某个值到1，就不展示其他的战斗立绘，只摆这一个就可以了）": "ViviBattle_Critical",
    "朴素魔法使被敌怪打败生命值归0无法战斗的角色立绘": "ViviBattle_Down",
    # 薇薇表情
    "朴素魔法使受到伤害的姿势表情": "Vivi_Hurt",
    "朴素魔法使吃惊的表情": "Vivi_Surprised",
    "朴素魔法使对什么好奇或产生兴趣的表情": "Vivi_Curious",
    "朴素魔法使开心的表情": "Vivi_Happy",
    "朴素魔法使感到害怕的表情": "Vivi_Fear",
    "朴素魔法使无语的表情": "Vivi_Speechless",
    "朴素魔法使有些生气的表情": "Vivi_Angry",
    "朴素魔法使正常的放松姿态的样子": "Vivi_Normal",
    "朴素魔法使脸红害羞的表情": "Vivi_Shy",
    "朴素魔法使（常装）立绘": "Vivi_Full",
    # 睡衣
    "睡衣1刚睡醒的样子": "ViviPJ_Wake",
    "睡衣1感到害怕的表情": "ViviPJ_Fear",
    "睡衣1正在睡觉或者打瞌睡": "ViviPJ_Sleep",
    "睡衣1正常的放松姿态的样子": "ViviPJ_Normal",
    "睡衣1立绘": "ViviPJ_Full",
    "睡衣1脸红害羞的表情": "ViviPJ_Shy",
    "睡衣1遇到了什么吃惊的事情十分惊讶": "ViviPJ_Surprised",
}


def main() -> int:
    DST.mkdir(parents=True, exist_ok=True)

    done, missed = 0, []
    for p in sorted(SRC.rglob("*.png")):
        key = p.stem
        target = MAP.get(key)
        if target is None:
            missed.append(p.name)
            continue

        out = DST / f"{target}.png"
        with Image.open(p) as im:
            im = im.convert("RGBA")
            im = im.resize((SIZE, SIZE), Image.LANCZOS)
            im.save(out, "PNG", optimize=True)

        done += 1
        src_kb = p.stat().st_size / 1024
        out_kb = out.stat().st_size / 1024
        print(f"  {target:<22} {src_kb:>6.0f} KB -> {out_kb:>5.0f} KB")

    print(f"\n导入 {done} 张")
    if missed:
        print(f"未映射 {len(missed)} 张:")
        for m in missed:
            print("  " + m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
