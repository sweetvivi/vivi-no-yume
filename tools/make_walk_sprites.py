"""从脸图生成行走图 —— 按内容类型分别处理。

类型判断：
- person: 有人肤色 + 多色 → Q 版小人
- cat:    灰白低饱和 + 有毛发质感 → 猫
- icon:   高饱和 + 颜色少 + 大面积纯色 → 图标剪影

同时对主要角色（薇薇/小小薇/小冰/修女/观者/AI/科学家）
改用立绘里的脸做脸图。
"""

import io
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

FACES = Path("img/faces")
OUT = Path("img/characters")
OUT.mkdir(parents=True, exist_ok=True)

FRAME = 48
SHEET_W = FRAME * 3 * 4
SHEET_H = FRAME * 4 * 2


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))


def boost(rgb, k=1.25):
    mx = max(rgb)
    if mx == min(rgb):
        return rgb
    return tuple(clamp(mx - (mx - c) * k) for c in rgb)


def colors_of(im, k=8):
    im = im.convert("RGB").resize((48, 48), Image.LANCZOS)
    q = im.quantize(colors=k, method=Image.MEDIANCUT).convert("RGB")
    return Counter(list(q.getdata()))


def classify(im):
    """返回 (类型, 主色, 副色, 肤色)。"""
    c = colors_of(im)
    total = sum(c.values())

    # 皮肤检测
    skin_px = 0
    for rgb, n in c.items():
        r, g, b = rgb
        if r > 185 and r >= g >= b and 10 < (r - b) < 95:
            skin_px += n
    skin_ratio = skin_px / total

    # 饱和度
    sats = []
    for rgb, n in c.items():
        mx, mn = max(rgb), min(rgb)
        if mx > 240 and mx - mn < 25:
            continue
        sats.append((mx - mn) / 255 if mx else 0)
    avg_sat = sum(sats) / len(sats) if sats else 0

    # 纯色占比（图标特征）
    top_rgb, top_n = c.most_common(1)[0]
    top_ratio = top_n / total

    # 灰白（猫特征）
    grayish = sum(
        n for rgb, n in c.items()
        if max(rgb) - min(rgb) < 35 and 60 < max(rgb) < 235
    ) / total

    # 空白（纯黑）
    if top_ratio > 0.90 and max(top_rgb) < 20:
        return "empty", (80, 80, 90), (110, 110, 120), (246, 220, 200)

    # 猫：几乎全灰（gray > 0.85）且没有皮肤
    if grayish > 0.85 and skin_ratio < 0.05:
        kind = "cat"
    # 图标：大面积纯色（> 0.42）且几乎没皮肤
    elif top_ratio > 0.42 and skin_ratio < 0.06:
        kind = "icon"
    else:
        kind = "person"

    # 取色
    by_sat = sorted(
        [(rgb, n) for rgb, n in c.items()
         if not (max(rgb) > 240 and max(rgb) - min(rgb) < 25) and max(rgb) > 25],
        key=lambda x: -((max(x[0]) - min(x[0])) / 255 if max(x[0]) else 0),
    )

    main = boost(by_sat[0][0], 1.25) if by_sat else (110, 100, 130)
    if sum(main) / 3 > 205:
        main = tuple(clamp(v * 0.72) for v in main)
    second = boost(by_sat[1][0], 1.1) if len(by_sat) > 1 else tuple(clamp(v * 0.8) for v in main)

    skin = (246, 220, 200)
    for rgb, _ in c.most_common():
        r, g, b = rgb
        if r > 190 and r >= g >= b and 10 < (r - b) < 95:
            skin = boost(rgb, 1.05)
            break

    return kind, main, second, skin


def shade(rgb, f):
    return tuple(clamp(c * f) for c in rgb)


def _rect(px, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(FRAME, y1)):
        for x in range(max(0, x0), min(FRAME, x1)):
            px[x, y] = (*color, 255)


def _ellipse(px, cx, cy, rx, ry, color):
    for y in range(max(0, cy - ry), min(FRAME, cy + ry + 1)):
        for x in range(max(0, cx - rx), min(FRAME, cx + rx + 1)):
            dx = (x - cx) / max(1, rx)
            dy = (y - cy) / max(1, ry)
            if dx * dx + dy * dy <= 1.0:
                px[x, y] = (*color, 255)


def _tri(px, x0, y0, w, h, color, flip=1):
    """向下收窄的三角（耳朵/尾巴用）。"""
    for i in range(h):
        ww = max(1, w - i)
        for x in range(x0, x0 + ww):
            xx = x if flip > 0 else (x0 + w - 1 - (x - x0))
            px[xx, y0 + i] = (*color, 255)


# ----------------------------------------------------------------------
# person
# ----------------------------------------------------------------------
def draw_person(hair, cloth, skin, direction, step):
    im = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
    px = im.load()
    bob = {0: 0, 1: -1, 2: 0}[step]
    cx = FRAME // 2

    hair_d, hair_l = shade(hair, 0.7), shade(hair, 1.2)
    cloth_d, cloth_l = shade(cloth, 0.7), shade(cloth, 1.15)
    skin_d = shade(skin, 0.88)
    shoe = (45, 40, 52)

    if direction == "down":
        _ellipse(px, cx, 15 + bob, 9, 9, hair_d)
        _ellipse(px, cx, 14 + bob, 8, 8, hair)
        _ellipse(px, cx, 18 + bob, 6, 6, skin)
        _rect(px, cx - 7, 12 + bob, cx + 7, 16 + bob, hair)
        for ex in (cx - 3, cx + 3):
            px[ex, 19 + bob] = (*shade(hair, 0.35), 255)
            px[ex, 20 + bob] = (*shade(hair, 0.35), 255)
        px[cx - 5, 21 + bob] = (240, 170, 170, 170)
        px[cx + 5, 21 + bob] = (240, 170, 170, 170)
        _rect(px, cx - 6, 25 + bob, cx + 6, 36 + bob, cloth)
        _rect(px, cx - 3, 25 + bob, cx + 3, 27 + bob, cloth_l)
        _rect(px, cx - 6, 34 + bob, cx + 6, 36 + bob, cloth_d)
        _rect(px, cx - 5, 36 + bob, cx - 2, 43 + bob, skin_d)
        _rect(px, cx + 2, 36 + bob, cx + 5, 43 + bob, skin_d)
        _rect(px, cx - 5, 43 + bob, cx - 1, 46 + bob, shoe)
        _rect(px, cx + 2, 43 + bob, cx + 6, 46 + bob, shoe)

    elif direction == "up":
        _ellipse(px, cx, 15 + bob, 9, 9, hair_d)
        _ellipse(px, cx, 14 + bob, 8, 8, hair)
        _ellipse(px, cx - 2, 12 + bob, 3, 2, hair_l)
        _rect(px, cx - 2, 22 + bob, cx + 2, 25 + bob, skin_d)
        _rect(px, cx - 6, 25 + bob, cx + 6, 36 + bob, shade(cloth, 0.85))
        _rect(px, cx - 6, 34 + bob, cx + 6, 36 + bob, cloth_d)
        _rect(px, cx - 5, 36 + bob, cx - 2, 43 + bob, skin_d)
        _rect(px, cx + 2, 36 + bob, cx + 5, 43 + bob, skin_d)
        _rect(px, cx - 5, 43 + bob, cx - 1, 46 + bob, shoe)
        _rect(px, cx + 2, 43 + bob, cx + 6, 46 + bob, shoe)

    else:
        flip = -1 if direction == "left" else 1
        _ellipse(px, cx, 15 + bob, 8, 9, hair_d)
        _ellipse(px, cx, 14 + bob, 7, 8, hair)
        _ellipse(px, cx + flip * 2, 18 + bob, 5, 6, skin)
        _rect(px, cx - 6, 12 + bob, cx + 6, 15 + bob, hair)
        ex = cx + flip * 4
        px[ex, 19 + bob] = (*shade(hair, 0.35), 255)
        px[ex, 20 + bob] = (*shade(hair, 0.35), 255)
        _rect(px, cx - 5, 25 + bob, cx + 5, 36 + bob, cloth)
        _rect(px, cx - 5, 34 + bob, cx + 5, 36 + bob, cloth_d)
        _rect(px, cx - 4, 36 + bob, cx - 1, 43 + bob, skin_d)
        _rect(px, cx + 1, 36 + bob, cx + 4, 43 + bob, shade(skin_d, 0.9))
        _rect(px, cx - 4, 43 + bob, cx, 46 + bob, shoe)
        _rect(px, cx + 1, 43 + bob, cx + 5, 46 + bob, shoe)

    return im


# ----------------------------------------------------------------------
# cat
# ----------------------------------------------------------------------
def draw_cat(fur, accent, direction, step):
    im = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
    px = im.load()
    bob = {0: 0, 1: -1, 2: 0}[step]
    cx = FRAME // 2

    fur_d = shade(fur, 0.72)
    fur_l = shade(fur, 1.15)
    pink = (232, 160, 170)
    eye = (60, 120, 90)

    # 身体
    _ellipse(px, cx, 34 + bob, 9, 8, fur)
    _ellipse(px, cx, 36 + bob, 8, 6, fur_d)

    if direction == "down":
        # 头
        _ellipse(px, cx, 20 + bob, 8, 7, fur)
        # 耳朵
        _tri(px, cx - 8, 12 + bob, 5, 5, fur_d, 1)
        _tri(px, cx + 3, 12 + bob, 5, 5, fur_d, -1)
        px[cx - 6, 14 + bob] = (*pink, 255)
        px[cx + 6, 14 + bob] = (*pink, 255)
        # 眼睛
        _ellipse(px, cx - 3, 19 + bob, 1, 2, eye)
        _ellipse(px, cx + 3, 19 + bob, 1, 2, eye)
        # 鼻子
        px[cx, 22 + bob] = (*pink, 255)
        # 胡子
        for dx in (-1, 1):
            px[cx + dx * 4, 22 + bob] = (*fur_d, 200)
            px[cx + dx * 6, 21 + bob] = (*fur_d, 160)
            px[cx + dx * 6, 23 + bob] = (*fur_d, 160)
        # 尾巴
        _rect(px, cx + 8, 28 + bob, cx + 11, 34 + bob, fur_d)

    elif direction == "up":
        _ellipse(px, cx, 20 + bob, 8, 7, shade(fur, 0.85))
        _tri(px, cx - 8, 12 + bob, 5, 5, fur_d, 1)
        _tri(px, cx + 3, 12 + bob, 5, 5, fur_d, -1)
        # 尾巴翘起来
        _rect(px, cx - 1, 26 + bob, cx + 2, 30 + bob, fur_d)
        _rect(px, cx - 2, 24 + bob, cx + 3, 27 + bob, fur_d)

    else:
        flip = -1 if direction == "left" else 1
        _ellipse(px, cx + flip * 2, 20 + bob, 7, 7, fur)
        _tri(px, cx + flip * 2 - 2, 12 + bob, 4, 4, fur_d, 1)
        _ellipse(px, cx + flip * 5, 19 + bob, 1, 2, eye)
        px[cx + flip * 7, 22 + bob] = (*pink, 255)
        # 尾巴
        _rect(px, cx - flip * 8, 28 + bob, cx - flip * 5, 34 + bob, fur_d)

    return im


# ----------------------------------------------------------------------
# icon
# ----------------------------------------------------------------------
def draw_icon(main, second, direction, step):
    im = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
    px = im.load()
    bob = {0: 0, 1: -1, 2: 0}[step]
    cx = FRAME // 2
    cy = 26 + bob

    d = shade(main, 0.7)
    l = shade(main, 1.2)

    if direction == "up":
        main = shade(main, 0.8)

    # 一个菱形徽章
    size = 12
    for i in range(size * 2):
        w = size - abs(i - size)
        y = cy - size + i
        for x in range(cx - w, cx + w):
            if 0 <= y < FRAME:
                px[x, y] = (*main, 255)

    # 内圈
    for i in range(size):
        w = (size - 3) - abs(i - (size - 3))
        y = cy - (size - 3) + i
        for x in range(cx - w, cx + w):
            if 0 <= y < FRAME:
                px[x, y] = (*second, 255)

    # 中心点
    _ellipse(px, cx, cy, 2, 2, l)

    return im


def make_block(kind, a, b, c):
    block = Image.new("RGBA", (FRAME * 3, FRAME * 4), (0, 0, 0, 0))
    dirs = ["down", "left", "right", "up"]
    for row, d in enumerate(dirs):
        for col in range(3):
            if kind == "person":
                f = draw_person(a, b, c, d, col)
            elif kind == "cat":
                f = draw_cat(a, b, d, col)
            elif kind == "empty":
                f = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
            else:
                f = draw_icon(a, b, d, col)
            block.alpha_composite(f, (col * FRAME, row * FRAME))
    return block


def main() -> int:
    people = []
    for sheet in sorted(FACES.glob("AE86_*.png")):
        im = Image.open(sheet).convert("RGB")
        name = sheet.stem
        for idx in range(8):
            col = idx % 4
            row = idx // 4
            tile = im.crop((col * 144, row * 144, (col + 1) * 144, (row + 1) * 144))
            kind, a, b, c = classify(tile)
            people.append((name, idx, kind, a, b, c))

    print(f"共 {len(people)} 个角色")
    from collections import Counter as C2
    print("类型分布:", dict(C2(p[2] for p in people)))

    for si in range(0, len(people), 8):
        batch = people[si:si + 8]
        sheet = Image.new("RGBA", (SHEET_W, SHEET_H), (0, 0, 0, 0))
        for bi, (name, idx, kind, a, b, c) in enumerate(batch):
            col = bi % 4
            row = bi // 4
            block = make_block(kind, a, b, c)
            sheet.alpha_composite(block, (col * FRAME * 3, row * FRAME * 4))
            print(f"  {name}:{idx:<2} {kind}")

        out_path = OUT / f"AE86_Q{si // 8 + 1}.png"
        sheet.save(out_path, "PNG", optimize=True)
        print(f"    -> {out_path.name} ({out_path.stat().st_size / 1024:.0f} KB)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())