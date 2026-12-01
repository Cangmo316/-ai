"""用 PIL 画 Somna 说明书要用的图：饼图、条形图、两张树状图。

## 为什么自己画

环境里没有 matplotlib，但 Word 里拼图又做不出分层树的效果。
比邻AI 那张系统架构图的形式是：左边一个彩色层标签，右边若干浅灰方框，
层与层之间一个 ▼，最底下一排关键数字。这里用 PIL 像素级复刻这个版式。

## 数据出处（都查过库，不是编的）

  场景 8 个：自然 4、宇宙 2、室内 2        server/prisma/dev.db · Scene.category
  音轨 26 条：有限 20、中等 3、需谨慎 2、不足 1、强 0
                                          AudioTrack.evidenceLevel
  音轨类型：声音景观 15、双耳节拍 5、音乐 5、白噪声 1
                                          AudioTrack.kind

## 字体

Windows 自带微软雅黑（msyh.ttc）。中文必须指定字体，否则 PIL 画出方块。
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(r"E:\ppt\Somna软著材料\figs")
OUT.mkdir(parents=True, exist_ok=True)

FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

INK = (32, 34, 38)
GRAY = (108, 112, 120)
LIGHT = (244, 245, 247)
RULE = (223, 226, 231)
GREEN = (79, 157, 143)
GREEN_L = (226, 240, 236)


def f(size: int, bold: bool = False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def text(d: ImageDraw.ImageDraw, xy, s, size=26, color=INK, bold=False, anchor="la"):
    d.text(xy, s, font=f(size, bold), fill=color, anchor=anchor)


def rrect(d, box, radius=14, fill=None, outline=None, width=2):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)



def crop_white(img: Image.Image, pad: int = 40) -> Image.Image:
    """裁掉四周空白，避免整张图在 Word 里显得上半部分有内容、下半部分是空的。"""
    gray = img.convert("L")
    # 反相后取非零区域
    mask = gray.point(lambda v: 255 if v < 250 else 0)
    bbox = mask.getbbox()
    if not bbox:
        return img
    left, top, right, bottom = bbox
    left = max(0, left - pad); top = max(0, top - pad)
    right = min(img.width, right + pad); bottom = min(img.height, bottom + pad)
    return img.crop((left, top, right, bottom))


def wrap(d: ImageDraw.ImageDraw, s: str, font, max_w: int) -> list[str]:
    lines, cur = [], ""
    for ch in s:
        if d.textlength(cur + ch, font=font) <= max_w:
            cur += ch
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


# ────────────────────────────────── 系统架构树
def architecture() -> Path:
    W, H = 2400, 1760
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    text(d, (80, 70), "Somna 静眠  系统架构", 62, INK, True)
    text(d, (80, 158), "治疗师在浏览器里编处方，后端把会话状态与场景切换下发给头显。"
                       "前端与后端同仓，服务端刻意保持单体。", 27, GRAY)

    layers = [
        ("客户端", "Web", GREEN_L, [
            ("浏览器", "Chrome / Edge / Safari 100+，需 WebGL 2"),
            ("治疗师视图", "可切换名下来访者，看全部指标"),
            ("来访者视图", "只看自己的会话与报告"),
        ]),
        ("前端分层", "9 页面", (232, 238, 250), [
            ("features", "9 个路由目录，只读 store、调 action"),
            ("store", "zustand 单一容器：会话状态机 + 编排草稿"),
            ("api", "contract 定接口，mock 与 http 两套实现"),
            ("设计系统", "Primitives / Icons / AppShell，零组件库"),
        ]),
        ("传输", "3 通道", (250, 240, 226), [
            ("HTTP", "/api/v1 业务接口，请求头带令牌"),
            ("WebSocket", "/ws/vr 下发会话状态与场景切换"),
            ("静态托管", "dist 与 /media，单端口 8787"),
        ]),
        ("后端能力", "4 组", (238, 231, 246), [
            ("路由", "认证 / 内容 / 会话 / 报告 / 智能体"),
            ("智能体", "规则引擎 + 工具 + 校验 + 安全拦截"),
            ("鉴权", "JWT 令牌、角色判定、登录限流"),
            ("运维", "健康检查 / 媒体 / 安全头 / 静态"),
        ]),
        ("数据层", "13 表", (250, 231, 231), [
            ("SQLite", "Prisma 管理，可切 Postgres"),
            ("音轨文件", "public/audio，代码合成 26 条"),
            ("遥测表", "心率 / HRV / 电量 / 帧率 / 舒适度"),
        ]),
    ]

    y = 230
    for idx, (name, sub, color, boxes) in enumerate(layers):
        chip_h = 116
        rrect(d, (80, y, 400, y + chip_h), radius=16, fill=color)
        text(d, (240, y + 34), name, 34, INK, True, anchor="ma")
        text(d, (240, y + 78), sub, 26, GRAY, anchor="ma")

        n = len(boxes)
        left, right = 430, W - 80
        gap = 18
        bw = (right - left - gap * (n - 1)) / n
        for i, (title, desc) in enumerate(boxes):
            x0 = left + i * (bw + gap)
            rrect(d, (x0, y, x0 + bw, y + chip_h), radius=14, fill=LIGHT)
            text(d, (x0 + 24, y + 24), title, 30, INK, True)
            lines = wrap(d, desc, f(24), int(bw) - 48)
            yy = y + 70
            for ln in lines[:2]:
                text(d, (x0 + 24, yy), ln, 24, GRAY)
                yy += 34
        y += chip_h

        if idx < len(layers) - 1:
            cy = y + 16
            d.polygon([(W // 2 - 22, cy), (W // 2 + 22, cy), (W // 2, cy + 26)], fill=(196, 201, 208))
            y += 58

    # 底部关键数字
    y += 18
    d.line([(80, y), (W - 80, y)], fill=RULE, width=2)
    y += 26
    stats = [("9", "页面"), ("13", "数据表"), ("30", "接口路径"),
             ("97", "端到端检查"), ("1.5 万", "代码行")]
    sw = (W - 160) / len(stats)
    for i, (num, label) in enumerate(stats):
        x = 80 + i * sw
        text(d, (x + 20, y), num, 46, GREEN, True)
        text(d, (x + 20, y + 62), label, 25, GRAY)

    path = OUT / "fig-arch.png"
    crop_white(img, 50).save(path)
    return path


# ────────────────────────────────── 技术特点树
def tech_tree() -> Path:
    W, H = 2400, 1500
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    text(d, (80, 70), "技术特点的构成", 62, INK, True)
    text(d, (80, 158), "三条支线：数据怎么存、运行怎么稳、工程怎么省。每条支线三个要点。", 27, GRAY)

    # 根
    root = (80, 620, 420, 820)
    rrect(d, root, radius=18, fill=GREEN_L, outline=GREEN, width=3)
    text(d, (250, 680), "技术特点", 40, INK, True, anchor="ma")
    text(d, (250, 740), "3 支线 / 9 要点", 24, GRAY, anchor="ma")

    branches = [
        ("数据层", (232, 238, 250), [
            ("处方结构化", "段落绑定场景/音轨/时长/淡出，可复用可校验"),
            ("证据分级", "26 条音轨按五档标注，等级偏低的长段编排会提示"),
            ("内容与逻辑分离", "换内容不改代码，头显无需重新发版"),
        ], 250),
        ("运行层", (250, 240, 226), [
            ("状态机独立", "四种状态集中判定，前后端共用同一套规则"),
            ("恒温计时", "记累计秒数加恢复时刻，暂停与刷新都不跑偏"),
            ("实时下发", "WebSocket 推会话状态与场景切换，断线退避重连"),
        ], 620),
        ("工程层", (238, 231, 246), [
            ("接口先行", "页面只依赖 SomnaApi，Mock 与真实后端可对调"),
            ("零组件库", "界面、图表、图标自研，减少依赖体积"),
            ("音轨自建", "代码合成循环素材，无版权依赖，参数可复现"),
        ], 990),
    ]

    for name, color, items, ytop in branches:
        # 分支标签
        rrect(d, (520, ytop, 760, ytop + 90), radius=14, fill=color)
        text(d, (640, ytop + 44), name, 32, INK, True, anchor="ma")
        # 连线：根 → 分支
        d.line([(420, 720), (470, 720), (470, ytop + 45), (520, ytop + 45)],
               fill=(186, 192, 200), width=3)
        d.line([(760, ytop + 45), (820, ytop + 45)], fill=(186, 192, 200), width=3)

        for i, (title, desc) in enumerate(items):
            yy = ytop + i * 100
            rrect(d, (820, yy, W - 80, yy + 86), radius=12, fill=LIGHT)
            text(d, (844, yy + 14), title, 30, INK, True)
            text(d, (844, yy + 52), desc, 23, GRAY)

    path = OUT / "fig-tech-tree.png"
    crop_white(img, 50).save(path)
    return path


# ────────────────────────────────── 饼图：场景类别
def pie_scene() -> Path:
    W = H = 1300
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    text(d, (80, 60), "内容库场景类别构成", 46, INK, True)
    text(d, (80, 126), "共 8 个场景 · 数据取自内置内容库", 24, GRAY)

    data = [("自然", 4, (79, 157, 143)), ("宇宙", 2, (108, 142, 196)),
            ("室内", 2, (196, 158, 108))]
    total = sum(v for _, v, _ in data)
    box = (150, 250, 950, 1050)
    start = -90.0
    for name, val, color in data:
        extent = 360.0 * val / total
        d.pieslice(box, start=start, end=start + extent, fill=color, outline=(255, 255, 255), width=4)
        start += extent

    # 图例
    ly = 300
    for name, val, color in data:
        d.rounded_rectangle((990, ly, 1030, ly + 40), radius=8, fill=color)
        text(d, (1050, ly - 4), name, 30, INK, True)
        text(d, (1050, ly + 40), "%d 个 · %.0f%%" % (val, val / total * 100), 26, GRAY)
        ly += 130

    path = OUT / "fig-pie-scene.png"
    crop_white(img, 40).save(path)
    return path


# ────────────────────────────────── 条形图：证据等级
def bar_evidence() -> Path:
    W, H = 1600, 1150
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    text(d, (80, 56), "26 条音轨的助眠证据等级", 46, INK, True)
    text(d, (80, 122), "数据取自内置内容库 · 无「强」级音轨", 24, GRAY)

    data = [("有限", 20), ("中等", 3), ("需谨慎", 2), ("不足", 1), ("强", 0)]
    maxv = 20
    y0, bh, gap = 260, 86, 52
    left, right = 340, W - 160
    for i, (name, val) in enumerate(data):
        y = y0 + i * (bh + gap)
        text(d, (80, y + 20), name, 30, INK)
        w = 0 if val == 0 else (right - left) * val / maxv
        color = (79, 157, 143) if val >= 3 else (196, 170, 108) if val else (208, 212, 218)
        if w:
            d.rounded_rectangle((left, y, left + w, y + bh), radius=10, fill=color)
        text(d, (left + w + 22 if w else left + 22, y + 22), "%d" % val, 34, INK, True)

    d.line([(left, y0 - 30), (left, y0 + len(data) * (bh + gap) - gap + 10)], fill=(206, 210, 216), width=2)

    path = OUT / "fig-bar-evidence.png"
    crop_white(img, 40).save(path)
    return path


# ────────────────────────────────── 条形图：音轨类型
def bar_kind() -> Path:
    W, H = 1600, 1050
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    text(d, (80, 56), "26 条音轨的类型分布", 46, INK, True)
    text(d, (80, 122), "声音景观占多数，双耳节拍与器乐各 5 条", 24, GRAY)

    data = [("声音景观", 15, "soundscape"), ("双耳节拍", 5, "binaural"),
            ("器乐", 5, "music"), ("白噪声", 1, "white-noise")]
    maxv = 15
    y0, bh, gap = 250, 78, 46
    left, right = 340, W - 300
    for i, (name, val, _k) in enumerate(data):
        y = y0 + i * (bh + gap)
        text(d, (80, y + 18), name, 30, INK)
        w = (right - left) * val / maxv
        color = (79, 157, 143) if val >= 5 else (196, 170, 108)
        d.rounded_rectangle((left, y, left + w, y + bh), radius=10, fill=color)
        text(d, (left + w + 22, y + 18), "%d 条" % val, 30, INK, True)

    path = OUT / "fig-bar-kind.png"
    crop_white(img, 40).save(path)
    return path


def main() -> None:
    for fn in (architecture, tech_tree, pie_scene, bar_evidence, bar_kind):
        p = fn()
        print("  %-26s %s" % (p.name, "%d KB" % (p.stat().st_size // 1024)))


if __name__ == "__main__":
    main()
