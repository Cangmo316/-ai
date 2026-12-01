"""重画三张图：分阶段流程图（替换掉表格拼的 图1-1）、两张条形图、饼图。

## 改了什么

1. 图1-1 原来是 Word 表格拼的：五个方框被挤在一列里、箭头成了文字、回流带换行到竖排，
   页面上看着像乱码。改成 PIL 画的横版流程图：
   上排是阶段一（VR 内学习），下排是阶段二（闭眼入睡），中间一条下行箭头，
   末尾一条回流箭头表示状态反馈。

2. 条形图与饼图去掉图内标题与副标题。图题由 Word 的题注给出，
   图里再写一遍等于同一句话出现两次，还占掉垂直空间。

3. 字号整体加大，条形图的值直接标在条尾。
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(r"E:\ppt\Somna软著材料\figs")
OUT.mkdir(parents=True, exist_ok=True)

FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

INK = (32, 34, 38)
GRAY = (104, 110, 118)
LIGHT = (244, 245, 247)
RULE = (216, 220, 226)
MINT = (79, 157, 143)
MINT_L = (226, 240, 236)
BLUE = (108, 142, 196)
BLUE_L = (232, 238, 250)
SAND = (196, 170, 108)


def f(size: int, bold: bool = False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def crop_white(img: Image.Image, pad: int = 40) -> Image.Image:
    gray = img.convert("L").point(lambda v: 255 if v < 250 else 0)
    bbox = gray.getbbox()
    if not bbox:
        return img
    left, top, right, bottom = bbox
    return img.crop((max(0, left - pad), max(0, top - pad),
                     min(img.width, right + pad), min(img.height, bottom + pad)))


def arrow(d: ImageDraw.ImageDraw, x1: int, y1: int, x2: int, y2: int,
          color=(150, 157, 166), width: int = 4, head: int = 16) -> None:
    d.line([(x1, y1), (x2, y2)], fill=color, width=width)
    if x1 == x2:                       # 竖向
        sign = 1 if y2 > y1 else -1
        d.polygon([(x2 - head, y2 - sign * head), (x2 + head, y2 - sign * head), (x2, y2)], fill=color)
    else:                              # 横向
        sign = 1 if x2 > x1 else -1
        d.polygon([(x2 - sign * head, y2 - head), (x2 - sign * head, y2 + head), (x2, y2)], fill=color)


def box(d: ImageDraw.ImageDraw, xy, title, sub="", fill=LIGHT, edge=None,
        tsize=34, ssize=25, radius=16) -> None:
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, radius=radius, fill=fill, outline=edge, width=3 if edge else 1)
    cx = (x0 + x1) // 2
    if sub:
        d.text((cx, y0 + (y1 - y0) // 2 - 26), title, font=f(tsize, True), fill=INK, anchor="mm")
        d.text((cx, y0 + (y1 - y0) // 2 + 22), sub, font=f(ssize), fill=GRAY, anchor="mm")
    else:
        d.text((cx, (y0 + y1) // 2), title, font=f(tsize, True), fill=INK, anchor="mm")


# ────────────────────────────────── 图1-1 分阶段流程图
def flow() -> Path:
    W, H = 2400, 1150
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    # 阶段一：上排三个方框
    d.rounded_rectangle((70, 96, 300, 176), radius=14, fill=MINT_L)
    d.text((185, 136), "阶段一", font=f(34, True), fill=INK, anchor="mm")
    d.text((330, 112), "VR 平台内完成放松意象学习与自我调节训练", font=f(30), fill=GRAY)

    row1_y = 200
    w1, h1, gap1 = 620, 150, 110
    xs1 = 70
    row1 = [("建立放松意象", "在引导下形成可复述的画面"),
            ("练习注意迁移", "把注意从思虑移到画面上"),
            ("进入入睡环节", "撤掉持续画面，只保留声音")]
    for i, (t, s) in enumerate(row1):
        x0 = xs1 + i * (w1 + gap1)
        box(d, (x0, row1_y, x0 + w1, row1_y + h1), t, s,
            fill=(255, 255, 255), edge=MINT)
        if i < len(row1) - 1:
            arrow(d, x0 + w1 + 12, row1_y + h1 // 2, x0 + w1 + gap1 - 12, row1_y + h1 // 2, MINT)

    # 下行箭头：阶段一末 → 阶段二首
    mid_x = xs1 + 2 * (w1 + gap1) + w1 // 2
    arrow(d, mid_x, row1_y + h1 + 14, mid_x, row1_y + h1 + 150, (150, 157, 166), 5, 18)

    # 阶段二：下排五个方框
    d.rounded_rectangle((70, 560, 300, 640), radius=14, fill=BLUE_L)
    d.text((185, 600), "阶段二", font=f(34, True), fill=INK, anchor="mm")
    d.text((330, 576), "闭眼入睡：按当下状态调整刺激，不再依赖视觉输入", font=f(30), fill=GRAY)

    row2_y = 660
    w2, h2, gap2 = 400, 150, 60
    row2 = [("脑电采集", "头皮电极"), ("唤醒特征解码", "前额叶激活"),
            ("参数决策", "强度与间隔"), ("刺激参数调制", "节奏/频谱/包络"), ("声音输出", "闭眼模式")]
    for i, (t, s) in enumerate(row2):
        x0 = xs1 + i * (w2 + gap2)
        box(d, (x0, row2_y, x0 + w2, row2_y + h2), t, s, fill=(255, 255, 255), edge=BLUE)
        if i < len(row2) - 1:
            arrow(d, x0 + w2 + 8, row2_y + h2 // 2, x0 + w2 + gap2 - 8, row2_y + h2 // 2, BLUE)

    # 回流箭头：末框 → 首框（状态反馈）
    last_x = xs1 + 4 * (w2 + gap2) + w2 // 2
    first_x = xs1 + w2 // 2
    y_fb = row2_y + h2 + 90
    d.line([(last_x, row2_y + h2 + 8), (last_x, y_fb)], fill=(150, 157, 166), width=4)
    d.line([(last_x, y_fb), (first_x, y_fb)], fill=(150, 157, 166), width=4)
    arrow(d, first_x, y_fb, first_x, row2_y + h2 + 12, (150, 157, 166), 4, 16)
    d.text(((first_x + last_x) // 2, y_fb - 34), "状态反馈：解码结果用于调整下一轮参数",
           font=f(28), fill=GRAY, anchor="mm")

    p = OUT / "fig-flow.png"
    crop_white(img, 50).save(p)
    return p


# ────────────────────────────────── 条形图（无图内标题）
def bar(kind: str) -> Path:
    data = {
        "evidence": [("有限", 20), ("中等", 3), ("需谨慎", 2), ("不足", 1), ("强", 0)],
        "kind": [("声音景观", 15), ("双耳节拍", 5), ("器乐", 5), ("白噪声", 1)],
    }[kind]
    W = 1600
    bh, gap = 96, 54
    H = 100 + len(data) * (bh + gap)
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    maxv = max(v for _, v in data) or 1
    left, right = 400, W - 190
    for i, (name, val) in enumerate(data):
        y = 40 + i * (bh + gap)
        d.text((60, y + bh // 2), name, font=f(38), fill=INK, anchor="lm")
        w = 0 if val == 0 else max(6, (right - left) * val / maxv)
        color = MINT if val >= 3 else (SAND if val else (206, 210, 216))
        if w:
            d.rounded_rectangle((left, y, left + w, y + bh), radius=12, fill=color)
        d.text((left + w + 26, y + bh // 2), "%d" % val, font=f(40, True), fill=INK, anchor="lm")

    # 基线
    d.line([(left - 14, 20), (left - 14, H - 20)], fill=RULE, width=2)

    p = OUT / ("fig-bar-%s.png" % kind)
    crop_white(img, 40).save(p)
    return p


# ────────────────────────────────── 饼图（无图内标题）
def pie() -> Path:
    W = H = 1100
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    data = [("自然", 4, MINT), ("宇宙", 2, BLUE), ("室内", 2, SAND)]
    total = sum(v for _, v, _ in data)
    box = (60, 120, 700, 760)
    start = -90.0
    for _, val, color in data:
        extent = 360.0 * val / total
        d.pieslice(box, start=start, end=start + extent, fill=color, outline=(255, 255, 255), width=5)
        start += extent

    ly = 200
    for name, val, color in data:
        d.rounded_rectangle((760, ly, 810, ly + 46), radius=10, fill=color)
        d.text((830, ly - 6), name, font=f(38, True), fill=INK)
        d.text((830, ly + 44), "%d 个 · %.0f%%" % (val, val / total * 100), font=f(32), fill=GRAY)
        ly += 150

    p = OUT / "fig-pie-scene.png"
    crop_white(img, 40).save(p)
    return p


def main() -> None:
    for fn in (flow, lambda: bar("evidence"), lambda: bar("kind"), pie):
        p = fn()
        print("  %-26s %s" % (p.name, "%d KB" % (p.stat().st_size // 1024)))


if __name__ == "__main__":
    main()
