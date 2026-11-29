"""导入 CG 图（CG-B / CG-P / CG-S / 群友默认立绘）。

缩到 816x624（游戏分辨率）或 512x512（立绘）。
跳过「不采用的废弃插图」。
"""

import io
import sys
from pathlib import Path

from PIL import Image

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SRC = Path(r"D:\other\rpgmakerMZ\project\立绘CG插图")
DST = Path(r"D:\other\rpgmakerMZ\project\project1\img\pictures")

# CG 统一 816x624（铺满屏幕）
CG_SIZE = (816, 624)
# 立绘 512
PORTRAIT_SIZE = (512, 512)

# 文件夹 -> {原名: 目标名}
JOBS = {
    "CG-B": (CG_SIZE, {
        "修女战败CG1": "CG_B_01a",
        "修女战败CG2": "CG_B_01b",
        "小冰战败CG1": "CG_B_04",
        "科学家战败CG1": "CG_B_02a",
        "科学家战败CG2": "CG_B_02b",
        "超级AI战败CG1（洗脑）": "CG_B_03a",
        "超级AI战败CG2（洗脑） ": "CG_B_03b",
        "超级AI战败CG3（洗脑） ": "CG_B_03c",
        "超级AI战败（挠痒）CG1": "CG_B_03d",
        "超级AI战败（挠痒）CG2": "CG_B_03e",
    }),
    "CG-P": (CG_SIZE, {
        "CG-P-01深夜群聊": "CG_P_01",
        "CG-P-02村庄全景（安静黄昏）": "CG_P_02",
        "CG-P-03「墙上的东西」": "CG_P_03",
        "CG-P-04小小薇坦白": "CG_P_04",
        "CG-P-05好结局（清晨，手机在响）": "CG_P_05",
        "CG-P-06坏结局（观者正在抽打女仆装的薇薇）": "CG_P_06",
    }),
    "CG-S": (CG_SIZE, {
        "第一章小怪战败": "CG_S_01",
        "第二章小怪战败": "CG_S_02",
        "第三章小怪战败": "CG_S_03",
    }),
    "群友默认立绘（祝）": (PORTRAIT_SIZE, {
        "似掉的群友X_X（立绘）": "Zhu_Dead",
        "平常态的群友（立绘）": "Zhu_Normal",
        "开心的群友（立绘）": "Zhu_Happy",
        "生气的群友（立绘）": "Zhu_Angry",
        "难过的群友（立绘）": "Zhu_Sad",
    }),
}


def fit_cover(im, size):
    """等比缩放并居中裁切到目标尺寸。"""
    tw, th = size
    w, h = im.size
    scale = max(tw / w, th / h)
    nw, nh = int(w * scale + 0.5), int(h * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return im.crop((left, top, left + tw, top + th))


def main() -> int:
    DST.mkdir(parents=True, exist_ok=True)
    total = 0

    for folder, (size, mapping) in JOBS.items():
        d = SRC / folder
        if not d.exists():
            print(f"跳过（不存在）: {folder}")
            continue
        print(f"=== {folder}")
        for p in sorted(d.iterdir()):
            if not p.is_file():
                continue
            key = p.stem
            target = mapping.get(key) or mapping.get(key.strip())
            if target is None:
                print(f"  未映射: {p.name!r}")
                continue

            out = DST / f"{target}.png"
            with Image.open(p) as im:
                im = im.convert("RGB")
                im = fit_cover(im, size)
                im.save(out, "PNG", optimize=True)

            total += 1
            print(f"  {target:<12} {p.stat().st_size/1024:>6.0f} KB -> "
                  f"{out.stat().st_size/1024:>5.0f} KB")

    print(f"\n导入 {total} 张")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())