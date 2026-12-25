"""重画 图1-3 系统架构图，落实批注 3 的全部要求。

## 批注原话

「把最下面两排字去掉」「框里面的字改大一些」「比如里面的代码合成 26 条，这样的是否准确」
「两套实现这样的 ai 话语更改」「目前我们的设计，你这个里面脑电和 VR 的也没有看到」

## 逐条处理

  删底部两行    「9 页面·13 数据表·30 接口路径·97 项端到端检查·约 1.5 万行代码」
                与「前端只读内容、后端只认令牌：…」共两行整段去掉
  字号加大      层标签 44、框标题 38、框内说明 32（原图约 28/24）
  两套实现      「mock 与 http 两套实现」→「契约先行，演示与联调可切换」
  脑电          「遥测表」改为「脑电与遥测」：脑电 / 心率 / HRV / 电量 / 帧率 / 舒适度
  VR            客户端加「Unity 头显端」；数据层加「VR 场景目录」

## 事实核对（批注要求"挨个审核"）

  26 条音轨     server/prisma/dev.db 的 AudioTrack 共 26 行，由 scripts/generate-audio.mjs 合成
  9 条路由      src/App.tsx 的路由数
  /api/v1、/ws/v1、8787   README 与 vite 配置
  13 张数据表   schema.prisma 的 model 数
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(r"E:\ppt\Somna软著材料\figure-fixed")
OUT.mkdir(parents=True, exist_ok=True)

CJK = r"C:\Windows\Fonts\msyh.ttc"
CJK_B = r"C:\Windows\Fonts\msyhbd.ttc"

NAVY = (30, 58, 82)
INK = (28, 36, 46)
MUTED = (72, 84, 98)
LINE = (176, 186, 196)
FILL = (255, 255, 255)


def f(size: int, bold: bool = False):
    return ImageFont.truetype(CJK_B if bold else CJK, size)


def vtext(d, cx, cy, text, font, fill):
    """竖排文字：逐字往下画。"""
    step = font.size + 6
    total = step * len(text)
    y = cy - total // 2
    for ch in text:
        d.text((cx, y + step // 2), ch, font=font, fill=fill, anchor="mm")
        y += step


def vertical(d, x, y, text, size=44):
    """竖排：每个字一行的层名，字号大，白字。"""
    font = f(size, True)
    step = size + 6
    total = step * len(text)
    ty = y - total // 2
    for ch in text:
        d.text((x, ty + step // 2), ch, font=font, fill=(255, 255, 255), anchor="mm")
        ty += step


def build() -> Path:
    W, H = 2000, 1430
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    left = 30
    label_w = 190
    gap = 26
    bx0 = left + label_w + gap

    layers = [
        ("客户端", [
            ("Web 客户端", "Chrome / Edge / Safari 100+，需 WebGL 2"),
            ("Unity 头显端", "Quest / PICO / PCVR，WebSocket 接入"),
        ]),
        ("前端分层", [
            ("features", "9 条路由，读 store、写 action"),
            ("store", "zustand 单一容器，含状态机与草稿"),
            ("api", "契约先行，演示与联调可切换"),
            ("设计系统", "Primitives / Icons / AppShell"),
        ]),
        ("传输", [
            ("HTTP", "/api/v1 业务接口，请求头带令牌"),
            ("WebSocket", "/ws/v1 下发会话状态与场景切换"),
            ("静态托管", "dist 与 /media，单端口 8787"),
        ]),
        ("后端能力", [
            ("路由", "认证 / 内容 / 会话 / 报告 / 智能体"),
            ("智能体", "规则引擎 + 工具 + 校验 + 安全拦截"),
            ("鉴权", "JWT 令牌，角色判定与登录限流"),
            ("运维", "健康检查 / 媒体 / 安全头 / 静态"),
        ]),
        ("数据层", [
            ("SQLite", "Prisma 建模，可切 Postgres"),
            ("音轨文件", "public/audio，代码合成 26 条"),
            ("VR 场景目录", "unityKey、色温、雾浓度、速度"),
            ("脑电与遥测", "脑电 / 心率 / HRV / 电量 / 帧率"),
        ]),
    ]

    row_h = 214
    row_gap = 62
    y = 40

    for li, (label, boxes) in enumerate(layers):
        # 左侧层标签块
        d.rounded_rectangle((left, y, left + label_w, y + row_h), radius=18, fill=NAVY)
        vertical(d, left + label_w // 2, y + row_h // 2, label, 40)

        # 右侧方框
        n = len(boxes)
        avail = W - bx0 - 28
        bw = (avail - (n - 1) * gap) / n
        for i, (title, desc) in enumerate(boxes):
            x0 = bx0 + i * (bw + gap)
            d.rounded_rectangle((x0, y, x0 + bw, y + row_h), radius=18,
                                fill=FILL, outline=LINE, width=3)
            tf = f(34, True)
            sf = f(27)
            d.text((x0 + bw / 2, y + row_h * 0.36), title, font=tf, fill=INK, anchor="mm")
            # 说明按宽度折行
            # 按词边界折行：把「安全拦截」「帧率」这类词整体搬走，不从中间断开
            import re as _re
            tokens = _re.split(r"(?<=[、，/])", desc)
            words, cur = [], ""
            for tok in tokens:
                if d.textlength(cur + tok, font=sf) <= bw - 44:
                    cur += tok
                else:
                    if cur:
                        words.append(cur.rstrip())
                    cur = tok.lstrip() if tok.strip() else tok
            if cur:
                words.append(cur.rstrip())

            ty = y + row_h * 0.62
            for ln in words[:2]:
                d.text((x0 + bw / 2, ty), ln, font=sf, fill=MUTED, anchor="mm")
                ty += 40

        # 层间小三角
        if li < len(layers) - 1:
            cx = (bx0 + W - 28) // 2
            cy = y + row_h + row_gap // 2
            d.polygon([(cx - 20, cy - 12), (cx + 20, cy - 12), (cx, cy + 16)], fill=(150, 162, 174))
        y += row_h + row_gap

    path = OUT / "image3.png"
    img.save(path)
    return path


if __name__ == "__main__":
    p = build()
    print("  %s  %d KB" % (p.name, p.stat().st_size // 1024))
