"""画「核心功能模块」表图：把 Word 表格换成图片，配色沿用系统架构图。

## 为什么用图代替表

用户要求：核心模块的表做成图片，用不同颜色美化，参照系统架构图的配色。
架构图用的是四个浅底色块（薄荷绿 / 雾蓝 / 沙色 / 淡紫）配深灰文字，
这里沿用同一套色，按模块分组轮换，一眼能看出十项功能的边界。

## 内容

与原来的表 2-1 完全一致（十个模块），文字不改，只换呈现方式。
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(r"E:\ppt\Somna软著材料\figs")
OUT.mkdir(parents=True, exist_ok=True)

FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

INK = (32, 34, 38)
GRAY = (96, 102, 110)
RULE = (225, 228, 233)
HEAD_BG = (238, 241, 244)

# 与系统架构图同一套浅底
TINTS = [(226, 240, 236), (232, 238, 250), (250, 240, 226), (238, 231, 246)]

MODULES = [
    ("登录与权限", "邮箱口令登录，签发令牌；分治疗师、来访者、管理员三种角色，"
                "治疗师只可见名下来访者的会话与指标"),
    ("概览", "今日状态、四项指标卡、入睡潜伏期趋势、当前处方、最近会话、"
            "快捷入口与设备状态"),
    ("智能体", "输入状态描述，返回一句话结论与结构化处方（段落、时长、淡出、理由、置信度），"
             "可一键应用到编排器，并保留推理轨迹"),
    ("VR 场景库", "浏览 8 个场景，查看 Unity Key、主光色温、体积雾、运动速度、"
                "环境声与适用人群；支持新建与改状态"),
    ("音乐与音景", "26 条音轨，标注类型、时长、助眠证据等级；支持试听与波形预览"),
    ("会话编排", "时间轴增删改与排序，逐段设置场景、音轨、时长、淡入淡出与说明；"
                "处方元信息与保存"),
    ("实时会话", "显示当前段落与进度，手动切换场景与音轨、暂停、继续、结束；"
                "事件流按时间记录"),
    ("数据报告", "SOL、SE、TST、HRV 四项指标的趋势与逐日明细，"
                "方案维度效果对比，按区间筛选"),
    ("报告导出", "按当前筛选导出 CSV，用于归档或外部分析"),
    ("设备接入", "头显注册表、在线状态、电量与最后在线时间；接入契约与遥测记录"),
]


def f(size: int, bold: bool = False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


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


def build() -> Path:
    W = 2400
    head_h = 96
    row_font, desc_font = f(34, True), f(28)
    desc_w = W - 200 - 560 - 80          # 描述列可用宽度

    # 先算每行高度
    rows = []
    tmp = Image.new("RGB", (W, 10), (255, 255, 255))
    dt = ImageDraw.Draw(tmp)
    for i, (name, desc) in enumerate(MODULES, 1):
        lines = wrap(dt, desc, desc_font, desc_w)
        h = max(88, 34 + len(lines) * 44)
        rows.append((i, name, lines, h))

    H = head_h + sum(r[3] for r in rows) + 60
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    # 表头
    d.rounded_rectangle((60, 30, W - 60, 30 + head_h), radius=12, fill=HEAD_BG)
    d.text((110, 30 + head_h // 2), "序号", font=f(30, True), fill=GRAY, anchor="lm")
    d.text((260, 30 + head_h // 2), "模块", font=f(30, True), fill=GRAY, anchor="lm")
    d.text((700, 30 + head_h // 2), "功能说明", font=f(30, True), fill=GRAY, anchor="lm")

    y = 30 + head_h
    for idx, (num, name, lines, h) in enumerate(rows):
        tint = TINTS[(num - 1) % len(TINTS)]
        # 序号色块
        d.rounded_rectangle((96, y + 16, 96 + 118, y + h - 16), radius=12, fill=tint)
        d.text((96 + 59, y + h // 2), "%02d" % num, font=f(32, True), fill=INK, anchor="mm")
        # 模块名
        d.text((260, y + h // 2), name, font=row_font, fill=INK, anchor="lm")
        # 描述
        ty = y + 22
        for line in lines:
            d.text((700, ty), line, font=desc_font, fill=GRAY)
            ty += 44
        # 行分隔线
        d.line([(80, y + h), (W - 80, y + h)], fill=RULE, width=2)
        y += h

    p = OUT / "fig-core-modules.png"
    img.save(p)
    return p


if __name__ == "__main__":
    p = build()
    print("  %-28s %d KB  %s" % (p.name, p.stat().st_size // 1024, p.stem))
