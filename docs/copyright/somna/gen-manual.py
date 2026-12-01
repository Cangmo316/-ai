"""生成 Somna 静眠 Web 平台《软件说明书》，版式对齐参考件《革兰氏染色 V1.5》。

## 版式（照参考件实测值）

  · A4，页眉居中「软件全称 + 版本」9pt，页脚居中页码
  · 首页 17pt 黑体全称 + 11pt「软件说明书 V1.0」
  · 章 `第一章  项目概述` 12.9pt 黑体；节 `1.1  项目背景` 11.1pt；小节 10.4pt
  · 正文 9.9pt 宋体，首行缩进两字，行距 13pt
  · 图与表均带题注：`图3-1  名称`、`表1-1  名称`，9pt 居中
  · 枚举（1）（2）写在段落里

## 内容口径（全部取自项目实情）

  9 个路由页面          src/App.tsx 与 docs/ARCHITECTURE.md 第 4 节
  13 张数据表           server/prisma/schema.prisma
  30 个接口路径          server/src/routes*.ts 里的 `${BASE}/...`
  97 项自检             server/scripts/smoke.ts 的 check() 调用
  8 场景 / 26 音轨 / 9 处方 / 4 账号 / 90 条指标 / 367 条遥测
                        server/prisma/dev.db 实测行数
  依赖版本              package.json 与 server/package.json
  端口 5183 / 8787、接口前缀 /api/v1、WS /ws/vr —— README 与 vite 配置
"""

from __future__ import annotations

import struct
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(r"C:\Users\余云飞\unity\somna")
IMAGES = ROOT / "docs"
OUT = Path(r"E:\ppt\Somna软著材料")

SOFTWARE_FULL = "Somna静眠VR助眠编排管理平台"
SOFTWARE_VERSION = "V1.0"

BODY_PT = 9.9
LINE_PT = 13.0


def font(run, size, name="宋体", bold=False):
    run.font.size = Pt(size)
    run.font.name = name
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def setup(doc: Document) -> None:
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.top_margin, s.bottom_margin = Cm(2.0), Cm(2.0)
    s.left_margin, s.right_margin = Cm(2.2), Cm(2.0)

    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal.font.size = Pt(BODY_PT)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    pf = normal.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(LINE_PT)

    hp = s.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    font(hp.add_run(f"{SOFTWARE_FULL}  {SOFTWARE_VERSION}"), 9)

    fp = s.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = fp.add_run()
    for tag, attrs in (("w:fldChar", {"w:fldCharType": "begin"}),
                       ("w:instrText", None),
                       ("w:fldChar", {"w:fldCharType": "end"})):
        el = OxmlElement(tag)
        for k, v in (attrs or {}).items():
            el.set(qn(k), v)
        if tag == "w:instrText":
            el.set(qn("xml:space"), "preserve")
            el.text = " PAGE "
        run._r.append(el)
    font(run, 9)


def chapter(doc, num, title):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(14)
    pf.space_after = Pt(6)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(20)
    pf.keep_with_next = True
    font(p.add_run(f"{num}  {title}"), 12.9, "黑体", bold=True)


def section(doc, num, title):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(9)
    pf.space_after = Pt(3)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(17)
    pf.keep_with_next = True
    font(p.add_run(f"{num}  {title}"), 11.1, "黑体", bold=True)


def subsection(doc, num, title):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(2)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(15)
    pf.keep_with_next = True
    font(p.add_run(f"{num}  {title}"), 10.4, "黑体", bold=True)


def para(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(LINE_PT)
    pf.first_line_indent = Pt(BODY_PT * 2)
    font(p.add_run(text), BODY_PT)


def steps(doc, items):
    for line in items:
        para(doc, line)


def caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(1)
    pf.space_after = Pt(6)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    try:
        p.style = doc.styles["Caption"]
    except KeyError:
        pass
    run = p.add_run(text)
    font(run, 9)
    run.font.color.rgb = RGBColor(0, 0, 0)
    run.font.italic = False


def _png_size(path: Path):
    try:
        with path.open("rb") as f:
            head = f.read(26)
        if head[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        return struct.unpack(">II", head[16:24])
    except OSError:
        return None


def figure(doc, name, label, cap_text, width_cm=13.0):
    path = IMAGES / name
    if not path.exists():
        print("  ⚠️ 缺图：%s" % name)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(5)
    pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE    # 固定行距会把图裁成一行高
    pf.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(doc, f"{label}  {cap_text}")



def loop_diagram(doc) -> None:
    """用带边框的表格画「脑状态驱动的 VR 音乐脑控闭环体系」。

    不引入绘图库：五个方框 + 箭头 + 一条回流带，用表格单元格就能表达清楚，
    而且随文档缩放不会糊。
    """
    boxes = ["脑电采集", "唤醒特征解码", "闭环决策", "刺激参数调制", "VR / 音频输出"]
    cols = len(boxes) * 2 - 1          # 5 个方框 + 4 个箭头
    t = doc.add_table(rows=2, cols=cols)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False

    tbl_pr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    widths = []
    for i in range(cols):
        widths.append(2.6 if i % 2 == 0 else 0.6)
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)

    # 第一行：方框与箭头
    for i in range(cols):
        cell = t.rows[0].cells[i]
        cell.width = Cm(widths[i])
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        if i % 2 == 0:
            run = p.add_run(boxes[i // 2])
            font(run, 9, bold=True)
            # 方框加底纹，与箭头列区分
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear")
            shd.set(qn("w:fill"), "F2F2F2")
            cell._tc.get_or_add_tcPr().append(shd)
        else:
            font(p.add_run("→"), 9)

    # 第二行：合并成一个回流带
    merged = t.rows[1].cells[0]
    for i in range(1, cols):
        merged = merged.merge(t.rows[1].cells[i])
    merged.text = ""
    p = merged.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    font(p.add_run("◀ 闭环反馈：解码结果实时驱动下一轮刺激调制，入睡阶段可切换为闭眼模式"), 8.5)

    for row in t.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))

    caption(doc, "图1-1  脑状态驱动的 VR 音乐脑控闭环体系")


def table(doc, label, cap_text, header, rows, widths):
    caption(doc, f"{label}  {cap_text}")

    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False

    tbl_pr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)

    for i, text in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.width = Cm(widths[i])
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        p.paragraph_format.line_spacing = Pt(12)
        font(p.add_run(text), 9, bold=True)

    for row in rows:
        cells = t.add_row().cells
        for i, text in enumerate(row):
            cells[i].width = Cm(widths[i])
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = (WD_ALIGN_PARAGRAPH.CENTER if i == 0 and len(header) >= 3
                           else WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            p.paragraph_format.line_spacing = Pt(12)
            font(p.add_run(str(text)), 9)

    for idx, row in enumerate(t.rows):
        tr_pr = row._tr.get_or_add_trPr()
        tr_pr.append(OxmlElement("w:cantSplit"))
        if idx == 0:
            tr_pr.append(OxmlElement("w:tblHeader"))

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)
    spacer.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    spacer.paragraph_format.line_spacing = Pt(6)

def build() -> Path:
    doc = Document()
    setup(doc)

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.paragraph_format.space_before = Pt(6)
    t.paragraph_format.space_after = Pt(2)
    t.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    font(t.add_run(SOFTWARE_FULL), 17, "黑体", bold=True)

    st = doc.add_paragraph()
    st.alignment = WD_ALIGN_PARAGRAPH.CENTER
    st.paragraph_format.space_after = Pt(10)
    st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    font(st.add_run(f"软件说明书  {SOFTWARE_VERSION}"), 11)

    # ══════ 第一章
    chapter(doc, "第一章", "项目概述")
    section(doc, "1.1", "临床背景：慢性失眠与睡前认知高唤醒")
    para(doc, "慢性失眠症已成为高发的公共精神睡眠健康问题。其中有一类亚型最难处理："
              "以入睡困难为核心表现，伴随睡前持续性的认知高唤醒，"
              "典型特征是认知反刍、前瞻性担忧与睡眠灾难化信念。"
              "这类人群的共同点不是“不想睡”，而是躺下之后无法自主终止侵入性思虑——"
              "越要求自己别想，思虑越密集。")
    para(doc, "药物助眠起效快，但存在依赖、日间残留镇静效应与认知损害等风险，"
              "不适宜长期使用。当前国际指南推荐的失眠一线非药物干预是失眠认知行为疗法"
              "（Cognitive Behavioral Therapy for Insomnia，CBT-I）。"
              "CBT-I 中的认知解离、意象放松、预设担忧时间等技术在门诊场景下确有疗效，"
              "但它们高度依赖患者的主观觉察与自主调控能力。")
    para(doc, "难点正好出在卧床阶段：此时人已经躺下，环境安静、刺激减少，"
              "侵入性负性思维反而更容易占据注意；要单凭意志终止这些思维、"
              "并按流程完成放松练习，对多数患者来说自主执行难度大、依从性不足。"
              "这也是限制 CBT-I 疗效的主要因素之一。因此，亟需发展由客观神经信号驱动、"
              "能够辅助打断认知唤醒环路的新型闭环神经调控干预技术。")

    section(doc, "1.2", "现有技术的局限")
    para(doc, "围绕助眠已经出现不少技术手段：虚拟仿真 VR 助眠、音频冥想、常规脑机干预等。"
              "它们共同的短板是“开环预设”——刺激脚本、音乐与场景在干预前就固定下来，"
              "运行过程中不随使用者状态改变。")
    steps(doc, [
        "（1）无法实时感知大脑的认知唤醒状态，也就无从判断此刻该加强还是减弱刺激。",
        "（2）不能针对前额叶过度高激活做动态调整，刺激强度与内容只能按平均值设定。",
        "（3）多数 VR 睡眠干预依赖持续的视觉输入，而持续视觉刺激容易增加皮层兴奋，"
        "并不适配入睡阶段——越看越清醒，与目标相反。",
    ])
    para(doc, "换句话说，现有方案解决的是“有没有内容可放”，没有解决“此刻该放什么”。"
              "对以认知高唤醒为核心的入睡困难人群，后者才是关键。")

    section(doc, "1.3", "项目目的与技术路线")
    para(doc, "本项目提出“闭眼意象迁移”与“脑状态闭环反馈”相衔接的分阶段睡眠调控方案，"
              "构建脑状态驱动的 VR 音乐脑控闭环体系（如图1-1）。")
    loop_diagram(doc)
    para(doc, "方案分两个阶段。第一阶段在 VR 平台完成放松意象的学习与自我调节技能训练："
              "使用者戴着显式头显，在引导下建立属于自己的放松意象，并练习把注意力从思虑"
              "迁移到意象上。这一阶段解决的是“有没有可迁移的意象可用”，"
              "把抽象的正念式觉察变成可操作的具体画面。")
    para(doc, "第二阶段进入入睡环节，切换为闭眼模式：撤掉持续视觉输入，只保留声音引导。"
              "此时系统依托实时脑电解码认知唤醒相关的脑特征，自适应调制音乐参数"
              "（节奏、频谱重心、音量包络）与意象引导线索的密度，"
              "对睡前认知高唤醒环路做动态靶向干预——唤醒高时加强引导与遮蔽，"
              "唤醒下降时逐步退让，避免过度刺激。")
    para(doc, "这一方案的价值在于三点：一是弥补传统 CBT-I 对这类人群自主调控门槛高的痛点，"
              "把“靠自己停下来”换成“由外部信号辅助停下来”；"
              "二是把干预从主观报告推进到客观、可量化的脑状态指标；"
              "三是闭环自适应使同一套内容能适配不同个体与同一人的不同夜晚。"
              "对慢性失眠症而言，这是一条可落地、可验证、具备转化意义的非药物干预新路径。")

    section(doc, "1.4", "软件在项目中的定位")
    para(doc, "本项目已实现的软件，是上述体系中负责“内容与编排”的那一层："
              "一套面向治疗师与机构的 Web 管理与编排控制台。它把“放什么、什么时候换、"
              "淡出多久”固化成结构化处方，并负责会话运行时的下发与记录（如图1-2）。")
    figure(doc, "web-scenes-final.png", "图1-2", "Web 控制台 · VR 场景库", 9.0)
    para(doc, "已实现的范围包括：9 个页面（概览、智能体、场景库、音景库、编排器、"
              "实时会话、数据报告、设备接入、设置），13 张数据表，30 个接口路径，"
              "以及 97 项端到端自检。前端 73 个源文件、约 1.5 万行代码。")
    para(doc, "需要明确区分的是：脑电采集与闭环调制属于项目的技术路线，不是本版本已交付的功能。"
              "本版本在数据结构上做了预留——设备遥测表已含心率与心率变异性字段，"
              "会话状态机预留了准备与过渡两个阶段，用于表达“正在加载场景”“正在淡出”，"
              "后续接入脑电特征与闭眼阶段时，扩展点都落在既有结构上，不需要推翻重做。")

    section(doc, "1.5", "发展方向")
    para(doc, "整个体系按五个阶段推进，当前处于第一阶段完成、第二阶段起步的位置：")
    steps(doc, [
        "（1）阶段一（已完成）：Web 平台骨架与后端落地——路由、设计系统、会话状态机、"
        "处方落库、实时下发、指标报告。",
        "（2）阶段二：接入脑电特征，建立认知唤醒判定——把前额叶高激活相关特征"
        "（如特定频段功率比）映射为唤醒程度指标，并接入遥测链路。",
        "（3）阶段三：闭环调制——用唤醒指标驱动音乐参数与意象线索密度的实时调整，"
        "形成“监测—决策—调制—再监测”的闭环。",
        "（4）阶段四：闭眼模式的意象迁移引导——撤掉视觉输入后的声音化引导设计，"
        "以及依从性优化（减少操作、降低认知负担）。",
        "（5）阶段五：临床验证与合规——小样本疗效验证、指标口径对齐、"
        "器械相关合规路径评估。",
    ])
    para(doc, "五个阶段的顺序不是随意的：先把处方结构化与运行时打通，"
              "后面的闭环才有确定的落点；反过来先做闭环而没有内容与状态机，"
              "每次实验都要重写一遍流程，结果也无法复用。")

    section(doc, "1.6", "未来前景与落地")
    para(doc, "落地场景主要有三类：医院睡眠门诊与心理科（治疗师开处方、机构统一部署）、"
              "康复与养老机构（批量账号、多户共用一套服务端）、"
              "以及高校与研究机构（用于助眠干预实验，指标可导出）。")
    para(doc, "形态上选择 Web 而非桌面客户端，正是为落地考虑：机构不需要逐台装机，"
              "浏览器打开即可；内容库集中维护，换场景换音轨不需要重新分发安装包；"
              "单端口部署把前端、接口与实时通道收在一个地址里，运维门槛低。")
    para(doc, "转化路径上，本软件可以与头显厂商、脑电设备厂商对接："
              "头显侧只负责渲染与播放，脑电侧按遥测契约上报特征值，"
              "中间的编排与决策都在 Web 侧完成，任何一端更换都不影响其他端。"
              "这也意味着内容可以持续迭代而设备不必换代。")
    para(doc, "需要说明边界：本软件不做诊断、不替代医生，也不宣称疗效；"
              "涉及医疗器械的注册与临床验证，需要另走合规路径。"
              "这一点在说明书与界面提示中都保持一致。")

    section(doc, "1.7", "核心功能概述")
    para(doc, "本软件包含以下十个核心功能模块（见表1-1）。")
    table(doc, "表1-1", "核心功能模块",
          ["序号", "模块名称", "功能说明"],
          [
              [1, "身份与权限", "邮箱口令登录，签发令牌；分治疗师、来访者、管理员三种角色，"
                             "治疗师只能看到自己名下来访者的会话与指标"],
              [2, "概览看板", "今日会话数、平均入睡潜伏期、睡眠效率、最近处方与快捷入口；"
                            "指标按天聚合，支持趋势查看"],
              [3, "智能体编排", "输入来访者状态描述，返回结构化处方（场景/音轨/时长/淡出/理由/置信度）"
                             "与推理轨迹，可一键应用到编排器"],
              [4, "VR 场景库", "浏览场景、查看色温/雾浓度/运动速度等参数，加入处方；"
                            "支持按类别与适用人群筛选"],
              [5, "音乐与音景库", "26 条音轨，标注助眠证据等级（强/中等/有限/不足/需谨慎），"
                              "提供波形预览与试听；音轨由代码合成，无第三方版权"],
              [6, "会话编排", "时间轴增删改与排序，逐段编辑时长、淡入淡出与说明；"
                            "处方元信息（名称、目标、来源）与保存"],
              [7, "实时会话", "运行中控制台：显示当前段落与进度、切换场景/音轨并下发到头显、"
                            "暂停/继续/结束、事件流时间线"],
              [8, "数据报告", "SOL / SE / TST / HRV 四项指标的趋势与逐日明细，"
                            "可按来访者筛选，支持导出 CSV"],
              [9, "设备接入", "头显注册表与接入契约说明，显示设备状态、电量与版本；"
                            "提供 WebSocket 联调信息"],
              [10, "设置", "用户档案（年龄、性别、量表分、目标）、默认偏好（时长、淡出、音轨）、"
                         "运行环境信息"],
          ],
          [1.4, 2.6, 12.6])

    section(doc, "1.8", "读者与阅读约定")
    para(doc, "本说明书面向三类读者：部署方（把系统跑起来）、治疗师与内容维护者（怎么用）、"
              "以及验收人员（核对功能是否属实）。建议按下面的顺序读。")
    steps(doc, [
        "（1）部署方：第二章（环境与部署）、第五章（数据模型与接口）。",
        "（2）治疗师：第三章（界面）、第六章（典型流程）。",
        "（3）验收：第一章功能清单、第三章操作步骤、第四章技术特点。",
    ])
    para(doc, "全书约定：界面上的按钮与菜单用中文引号标出，参数名与路径用等宽写法。"
              "凡带具体数字的说明都取自程序默认配置或数据库实测值，部署方可以在环境变量里改，"
              "改后以实际配置为准。")

    section(doc, "1.9", "系统边界与不适用范围")
    para(doc, "为避免误解，这里明确本软件不做什么：")
    steps(doc, [
        "（1）不做诊断。软件给的是处方与指标，不给病名，也不替代医生的判断。",
        "（2）不做临床验证。演示数据是虚构的，指标为演示用途，不能当作疗效证据。",
        "（3）不托管头显二进制资源。场景资产存放在头显侧，Web 只存寻址键与参数。",
        "（4）不做实时生理采集。心率与 HRV 来自头显上报，Web 只做展示与聚合。",
        "（5）不提供面向公众的自助服务。账号由治疗师或管理员开设。",
    ])

    section(doc, "1.10", "命名约定")
    para(doc, "为了让页面、接口与数据库对得上，项目内的命名遵循同一套规则：")
    steps(doc, [
        "（1）页面路由用英文短词：/agent、/composer、/live、/metrics，与目录名一致。",
        "（2）接口路径用复数名词：/scenes、/audio、/protocols、/sessions。",
        "（3）主键前缀区分类型：sc 场景、au 音轨、pr 处方、se 会话、dv 设备。",
        "（4）字段名驼峰与下划线不混用：接口层驼峰，数据库层下划线，序列化时转换。",
    ])
    para(doc, "命名统一的实际好处是排查快：看到日志里一个 se- 开头的串就知道是会话，"
              "看到页面报错也能直接猜到对应目录。")

    section(doc, "1.11", "开发与协作约定")
    para(doc, "项目由前后端两部分代码组成，协作上有几条固定约定，写在这里是为了让接手的人少走弯路：")
    steps(doc, [
        "（1）接口契约先行：新增或修改接口先在 docs/API-CONTRACT.md 里写清，再改两端代码。",
        "（2）类型共用：领域模型在 lib/types.ts 里定义一次，前端、后端与头显端都按它对齐。",
        "（3）页面只改 store：页面组件不直接发请求，一律通过 store 的 action，便于替换数据源。",
        "（4）提交前跑三项：npm run typecheck、npm run build、server 下的 npm run smoke。",
    ])
    para(doc, "约定不复杂，但坚持下来能省掉大量“昨天还能跑”的问题。")

    # ══════ 第二章
    chapter(doc, "第二章", "运行环境介绍")
    section(doc, "2.1", "硬件环境")
    subsection(doc, "2.1.1", "客户端运行环境")
    para(doc, "本软件是 Web 应用，客户端只需要现代浏览器，不需要安装插件。"
              "因为场景预览用到 WebGL 与高斯泼溅渲染，显卡与内存有一定要求（见表2-1）。")
    table(doc, "表2-1", "客户端配置要求",
          ["项目", "配置要求", "备注"],
          [
              ["浏览器", "Chrome 100+ / Edge 100+ / Safari 15+", "需支持 WebGL 2 与 ES2020"],
              ["显卡", "集成显卡可用，独立显卡更流畅", "3D 预览与泼溅渲染依赖 GPU"],
              ["内存", "4GB 以上", "同时开多个场景预览建议 8GB"],
              ["屏幕", "分辨率 1366×768 及以上", "界面按 16:9 布局，最小宽度 1024"],
              ["网络", "可访问服务端的局域网或公网", "音轨试听需下载数 MB 音频"],
          ], [2.2, 7.4, 7.0])

    subsection(doc, "2.1.2", "服务端运行环境")
    para(doc, "服务端承担接口、会话状态机、WebSocket 推送与前端静态托管，"
              "可部署在普通电脑、云主机或容器里（见表2-2）。")
    table(doc, "表2-2", "服务端硬件配置",
          ["项目", "配置要求", "备注"],
          [
              ["处理器", "2 核及以上", "构建前端时更吃 CPU"],
              ["内存", "2GB 以上", "构建阶段建议 4GB"],
              ["磁盘", "10GB 可用空间", "含依赖、数据库与合成音轨（约 15MB）"],
              ["其他", "可长期通电、可联网", "云主机需放行 8787 端口"],
          ], [2.2, 7.4, 7.0])

    subsection(doc, "2.1.3", "开发环境")
    para(doc, "本软件开发与测试所使用的环境如下（见表2-3）。")
    table(doc, "表2-3", "开发环境",
          ["项目", "配置"],
          [
              ["开发设备", "笔记本电脑，处理器 i9-14900HX，内存 16GB，固态硬盘 512GB"],
              ["操作系统", "Windows 11 64 位"],
              ["运行时", "Node.js 20 及以上，npm 10"],
              ["构建工具", "Vite 5.4、TypeScript 5.6"],
              ["版本管理", "Git；前后端同仓，server 为独立子包"],
          ], [3.0, 13.6])

    section(doc, "2.2", "软件环境")
    para(doc, "本软件运行所需的支撑软件与依赖如下（见表2-4）。"
              "前端生产依赖只有 6 个，UI、图表与图标均为自研，没有引入组件库。")
    table(doc, "表2-4", "软件环境与依赖",
          ["序号", "组件", "版本要求", "用途"],
          [
              [1, "Node.js", "20 及以上", "前后端运行时"],
              [2, "React / React DOM", "18.3", "前端视图层"],
              [3, "React Router", "6.26", "前端路由"],
              [4, "zustand", "4.5", "状态容器（会话状态机与编排草稿）"],
              [5, "three / gaussian-splats-3d", "0.187 / 0.4.7", "3D 场景与泼溅预览"],
              [6, "Fastify", "4.28", "后端接口框架"],
              [7, "Prisma", "5.22", "数据访问层"],
              [8, "SQLite", "随 Prisma 内置", "本地数据存储，可切 Postgres"],
              [9, "jsonwebtoken", "9.0", "登录令牌签发与校验"],
          ], [1.2, 5.6, 3.6, 6.2])

    section(doc, "2.3", "网络环境")
    para(doc, "本软件对网络环境的要求如下：")
    steps(doc, [
        "（1）开发模式下前后端分端口运行：前端 5183、后端 8787，前端通过环境变量指向接口地址。",
        "（2）生产部署为单端口：后端同时托管前端构建产物，"
        "浏览器访问 8787 即可，接口在 /api/v1 下，无需跨域配置。",
        "（3）实时通道使用 WebSocket，路径为 /ws/vr，用于会话状态与场景切换的下发。",
        "（4）默认只监听 127.0.0.1；要让其它设备访问，用 serve:lan 脚本改为监听所有网卡。",
        "（5）局域网不通时可用隧道暴露到公网；隧道地址临时有效，演示完应关闭。",
        "（6）音轨与场景图从服务端静态目录加载，首次试听需下载数 MB，之后走浏览器缓存。",
    ])

    section(doc, "2.4", "安装部署流程")
    subsection(doc, "2.4.1", "开发模式")
    para(doc, "开发模式适合本地调试，前后端热更新。步骤如下：")
    steps(doc, [
        "（1）在根目录执行 npm install 安装前端依赖。",
        "（2）进入 server 目录执行 npm install 安装后端依赖。",
        "（3）执行 npm run db:init：建表、灌演示数据、合成音轨。",
        "（4）回到根目录执行 npm run dev:all，同时拉起前端 5183 与后端 8787。",
        "（5）浏览器打开前端地址，用演示账号登录。",
    ])

    subsection(doc, "2.4.2", "生产部署")
    para(doc, "生产部署为单端口，步骤比开发模式少：")
    steps(doc, [
        "（1）根目录执行 npm run build，产出 dist（含类型检查）。",
        "（2）进入 server 执行 npm start，后端会自动托管 dist。",
        "（3）访问 http://<地址>:8787，前端与接口同源，不需要反向代理。",
        "（4）需要其它设备访问时执行 npm run serve:lan，脚本会打印可用地址并检查防火墙。",
        "（5）上线前把令牌密钥与数据库连接改为环境变量，不要用示例值。",
    ])

    section(doc, "2.5", "配置项说明")
    para(doc, "服务端配置全部通过环境变量读取，常用项如下（见表2-5）。"
              "本地开发用 server/.env，生产环境应改为系统环境变量。")
    table(doc, "表2-5", "服务端配置项",
          ["配置项", "默认值", "说明"],
          [
              ["DATABASE_URL", "file:./dev.db", "数据库连接；切 Postgres 时改这里"],
              ["PORT / HOST", "8787 / 127.0.0.1", "监听端口与地址；供他人访问要改 HOST"],
              ["NODE_ENV", "development", "生产设为 production，关闭调试输出"],
              ["CORS_ORIGINS", "本地地址", "允许跨域来源，单端口部署时基本不用改"],
              ["JWT_TTL_SECONDS", "按示例值", "登录令牌有效期"],
              ["AUTH_RATE_WINDOW_MS", "按示例值", "登录与注册限流的时间窗口"],
              ["AUTH_LOGIN_LIMIT / REGISTER_LIMIT", "按示例值", "窗口内允许的登录/注册次数"],
              ["LLM_PROVIDER", "规则引擎", "智能体提供者；接真实模型时改这里"],
              ["LLM_BASE_URL / LLM_MODEL", "按示例值", "模型接口地址与模型名"],
              ["LLM_API_KEY", "空", "模型密钥；不填则只用规则引擎"],
              ["LLM_MAX_TOKENS / TIMEOUT_MS", "按示例值", "单次生成上限与超时"],
              ["MOCK_LATENCY_MS", "0", "模拟延迟，用于演示网络慢的情况"],
          ], [6.0, 3.6, 8.0])
    para(doc, "前端只有一个配置项：VITE_API_BASE，指向接口根地址。"
              "开发模式下由 Vite 代理 /api 与 /media 到后端，所以通常留空即可；"
              "脱离后端独立跑前端时把 VITE_API_MODE 改成 mock，页面代码不用动。")

    section(doc, "2.6", "目录结构")
    para(doc, "部署与排查时经常要在目录里找文件，这里说明主要目录的职责：")
    steps(doc, [
        "（1）src/features：一个路由一个目录，共 9 个（dashboard、agent、scenes、audio、"
        "composer、live、metrics、devices、settings）。",
        "（2）src/lib/api：数据面抽象，contract 定义接口，mock 与 http 两套实现，index 按环境选择。",
        "（3）src/lib/store：唯一的 zustand 状态容器，含会话状态机与编排草稿。",
        "（4）src/components：AppShell 布局、设计系统 Primitives、自绘图标 Icons。",
        "（5）server/src/routes*.ts：接口实现，按认证、内容、会话、报告、智能体分文件。",
        "（6）server/src/agent：智能体的规则引擎、工具、校验与安全拦截。",
        "（7）server/prisma：数据模型与本地数据库文件；server/scripts：自检与音频合成脚本。",
        "（8）docs：架构、接口契约、运维与音轨证据说明。",
    ])

    section(doc, "2.7", "部署自检")
    para(doc, "部署完成后按顺序自检，前三条不通过不必继续：")
    steps(doc, [
        "（1）浏览器打开根地址，能看到登录页而不是 404，说明静态托管正常。",
        "（2）访问 /api/v1/scenes，返回 JSON 数组，说明接口与数据库都通。",
        "（3）用演示账号登录，能进入概览页，说明鉴权链路正常。",
        "（4）执行 npm run smoke（在 server 目录），97 项自检应全部通过。",
        "（5）设备页能看到设备列表，说明表与种子数据已灌入。",
        "（6）在实时会话点一次切换，事件流里出现一条记录，说明 WS 通了。",
    ])

    section(doc, "2.8", "局域网与远程访问")
    para(doc, "默认只监听本机，别的设备连不上。要让同一局域网内的设备访问，"
              "用 serve:lan 脚本启动，它会改为监听所有网卡并打印可用地址，"
              "同时检查防火墙状态：需要放行时才提示，不需要时不打扰。")
    steps(doc, [
        "（1）执行 npm run serve:lan，记下打印出来的地址。",
        "（2）同一 Wi-Fi 下的设备直接打开该地址。",
        "（3）打不开时先确认服务不是以 dev:all 启动（那只监听本机）。",
        "（4）仍打不开且局域网设备互相不可见，说明网络做了客户端隔离，改用隧道。",
        "（5）隧道地址是临时的、公开的，演示完应关闭，不要长期开着。",
    ])

    section(doc, "2.9", "三种部署形态")
    para(doc, "同一套代码支持三种跑法，按使用场景选（见表2-6）：")
    table(doc, "表2-6", "部署形态对比",
          ["形态", "适用场景", "访问方式", "注意事项"],
          [
              ["本机开发", "单人调试、改前端", "127.0.0.1:5183（前端）与 8787（后端）", "只监听本机，其它设备连不上"],
              ["局域网", "机构内多台电脑共用", "serve:lan 打印的局域网地址", "需同网段；客户端隔离网络下无效"],
              ["公网隧道", "远程演示、临时给外部看", "隧道生成的 https 地址", "地址临时且公开，演示完要关"],
          ], [2.6, 5.0, 5.4, 4.6])

    # ══════ 第三章
    chapter(doc, "第三章", "软件界面介绍")
    para(doc, "本软件共 9 个页面，左侧栏固定，顶栏显示当前用户与角色。"
              "下面按页面顺序说明用途与操作。")

    section(doc, "3.1", "登录页")
    para(doc, "打开系统先到登录页。页面提供邮箱与密码两个输入框，下方是登录按钮。"
              "登录成功后签发令牌，令牌随请求头发送；过期后自动跳回本页（如图3-1）。")
    figure(doc, "prod-login.png", "图3-1", "登录页", 9.0)
    steps(doc, [
        "（1）输入邮箱与口令。演示账号在部署文档中列明。",
        "（2）点登录。凭证错误时在按钮上方给出提示，不跳转。",
        "（3）登录后按角色进入不同视图：治疗师可切换名下来访者，来访者只看自己。",
        "（4）登录失败连续多次会触发限流，提示稍后再试，这是防止口令被撞库。",
    ])

    steps(doc, [
        "常见误操作：把来访者对指标的猜测当输入填进智能体（应描述客观状况，"
        "如“躺下一小时没睡着”）；在编排器改完不保存就开播（开播用的是当前草稿，"
        "但刷新会丢）；用治疗师账号替来访者看报告后忘记切回（下拉框有当前对象提示）。",
    ])

    para(doc, "登录页元素很少，从上到下依次是：品牌标识、邮箱输入框、口令输入框、"
              "登录按钮，以及下方的版本与环境提示。这里刻意不做“记住我”与第三方登录，"
              "因为使用场景是机构内网，账号由治疗师统一开设，减少入口就减少误入。")

    section(doc, "3.2", "概览")
    para(doc, "概览页是所有页面的落脚点：从任何页面点左侧栏第一项都回到这里，"
              "登录后的默认路由也是它。这样设计是为了让第一次使用的人有一个明确的起点，"
              "而不是直接落进某个专业页面。页签标题会带上当前查看的来访者姓名，"
              "避免多人切换后忘记自己在看谁。")
    para(doc, "概览是登录后的首页，用来一眼看清近期状态。上半部分是四个指标卡："
              "会话数、平均入睡潜伏期、睡眠效率、平均心率变异性；中间是趋势图，"
              "下半部分是最近处方与快捷入口。")
    steps(doc, [
        "（1）左上角下拉切换来访者（仅治疗师可见），全部指标随切换重算。",
        "（2）点指标卡进入数据报告页，并带上筛选条件。",
        "（3）点快速入口可直接跳到编排器或实时会话。",
    ])

    para(doc, "概览页的布局是自上而下三段：顶部四张指标卡（会话数、入睡潜伏期、睡眠效率、"
              "心率变异性），中部一张趋势图，底部两栏分别是最近处方与快捷入口。"
              "指标卡可点，点击后带着筛选条件跳到报告页。")

    para(doc, "概览页四个指标卡的含义：会话数按天统计已结束的会话；"
              "入睡潜伏期取当天会话后的 SOL 均值；睡眠效率是实际睡眠时长占卧床时长的比例；"
              "心率变异性取当日均值，用于观察放松程度。四项都来自按天聚合表，"
              "所以同一天多次会话会先汇总再展示。")

    section(doc, "3.3", "智能体")
    para(doc, "智能体页是对话式的编排助手。左侧是对话记录，右侧是推理轨迹与推荐结果。"
              "用户描述来访者状态（例如“入睡困难，躺下要一小时，夜里醒两次”），"
              "智能体返回一句话说明、一条结构化处方与推理步骤，处方可以一键应用到编排器。")
    steps(doc, [
        "（1）在底部输入框描述情况，回车发送。",
        "（2）等待返回：先出现一句话结论，随后展开推荐段落与理由。",
        "（3）点“应用到编排器”，处方的段落、时长、淡出会被填进编排草稿。",
        "（4）展开“推理轨迹”可看每一步判断依据，便于治疗师质疑与调整。",
        "（5）涉及高风险表述时，回答前会先给安全提示，推荐结果可能被拦截。",
    ])

    steps(doc, [
        "常见误操作：一次加入过多场景导致总时长超过一小时（编排器会提示但不会强制拦）；"
        "把色温当作亮度调（色温只影响偏暖偏冷，不改变照度）；"
        "在低端显卡上同时开多个预览（建议一次只预览一个）。",
    ])

    para(doc, "智能体页左侧对话区支持多轮上下文：一次对话里可以追问“能再短一点吗”，"
              "智能体会基于前一轮的处方做增量调整，而不是重新推荐。"
              "输入建议描述客观状况（入睡耗时、夜醒次数、白天困倦程度），"
              "避免只写“睡不着”这类过短描述，信息不足时推荐的置信度会明显偏低。")

    section(doc, "3.4", "VR 场景库")
    para(doc, "场景库以卡片形式展示可用场景，每张卡片显示缩略图、名称、类别与色温。"
              "当前内置 8 个场景（如图3-2），点卡片可看详细参数。")
    steps(doc, [
        "（1）按类别筛选，或在搜索框输入名称。",
        "（2）点卡片进入详情：色温、雾浓度、运动速度、建议时长、适用人群。",
        "（3）点“加入处方”把该场景追加到编排草稿末尾。",
        "（4）点“预览”在浏览器里加载 3D 场景，用于确认观感。",
    ])

    para(doc, "场景库页顶部是筛选条（类别、搜索框），下面是卡片网格，每行三张。"
              "卡片含缩略图、名称、类别标签与色温数值。详情是右侧抽屉，不跳页，"
              "这样试听时不会丢失列表位置。")

    para(doc, "场景卡上的四个参数决定观感：色温（数值越低越偏暖、越接近黄昏）、"
              "雾浓度（影响纵深与朦胧感）、运动速度（画面内元素的漂移快慢）、"
              "建议时长（该场景适合停留多久）。这四项与头显端的渲染参数一一对应，"
              "Web 侧修改后头显按新参数渲染。")

    section(doc, "3.5", "音乐与音景库")
    para(doc, "音景库列出全部音轨，当前 26 条。每条显示标题、类型、时长、"
              "以及一条助眠证据等级（强/中等/有限/不足/需谨慎）。"
              "证据等级不是装饰，它决定了这条音轨能不能长时段使用（如图3-3）。")
    figure(doc, "web-audio-library.png", "图3-2", "音乐与音景库", 9.0)
    steps(doc, [
        "（1）按类型或证据等级筛选。",
        "（2）点播放试听，波形随播放进度高亮。",
        "（3）点“加入处方”把音轨与当前场景配对成一段。",
        "（4）证据等级为“需谨慎”的音轨在编排时会有额外提示，建议短时使用。",
    ])

    steps(doc, [
        "常见误操作：把淡出秒数设成 0（切场景会突变，破坏放松节奏）；"
        "段落时长小于 3 分钟（来不及进入状态）；"
        "同一场景连续排三段（观感重复，建议同类不同场景交替）。",
    ])

    para(doc, "助眠证据等级分五档：强（多项研究支持）、中等（有研究但样本有限）、"
              "有限（个别研究或间接证据）、不足（缺乏研究）、需谨慎（有相反报告或适用限制）。"
              "等级是内容库的字段，不是界面装饰；编排时长段使用低等级音轨时会有提示。")

    section(doc, "3.6", "会话编排")
    para(doc, "编排器是本软件的核心页面。左边是时间轴，按顺序列出每一段；"
              "右边是当前段的参数面板。每段绑定一个场景、一条音轨、时长、淡入淡出与说明，"
              "总时长实时累加（如图3-4）。")
    steps(doc, [
        "（1）从场景库或音景库“加入处方”追加段落，也可在时间轴末端直接新增。",
        "（2）拖动段落调整顺序，或在参数面板改时长与淡出秒数。",
        "（3）填写处方元信息：名称、目标（诱导/维持/放松）、来源与理由。",
        "（4）点保存写入数据库；点“开始会话”进入实时控制台。",
        "（5）总时长超过阈值时给出提示，避免单次会话过长。",
    ])

    para(doc, "编排器分左右两栏：左栏是时间轴，每段一行，可拖动排序；"
              "右栏是当前段的参数面板与处方元信息。两栏之间不设保存按钮，"
              "改动即时进草稿，只有右上角的“保存”会写库。")

    para(doc, "编排时两条经验参数：单段时长建议 5 到 12 分钟，短于 5 分钟来不及进入状态，"
              "长于 12 分钟注意力容易涣散；淡出秒数建议 8 到 15 秒，设为 0 会造成场景突变。"
              "这两个区间写进了界面提示，但不强制拦截，允许治疗师按个案调整。")

    section(doc, "3.7", "实时会话")
    para(doc, "实时会话页用于运行中控制。顶部是当前会话摘要（处方名、当前段、剩余时间），"
              "中间是当前场景与音轨的封面，下面是可以手动切换的候选列表，"
              "右侧是事件流时间线（如图3-5）。")
    figure(doc, "web-live-scene.png", "图3-3", "实时会话控制台", 9.0)
    steps(doc, [
        "（1）开始会话后，状态机从 idle 进入 running，倒计时按秒推进。",
        "（2）点候选场景即可切换，切换会推送 WS 消息到头显端。",
        "（3）点暂停后状态变 paused，计时停止；点继续恢复 running。",
        "（4）点结束进入 completed，系统汇总本次会话的事件与指标。",
        "（5）事件流按时间倒序，记录开始、切换、暂停、结束与异常。",
    ])

    steps(doc, [
        "常见误操作：用一两天的数据下结论（趋势至少要一周）；"
        "把报告里的数字直接当处方依据（还要结合来访者主诉）；"
        "导出后不记录筛选条件（CSV 里带列名但没带范围，建议文件名里写上起止日期）。",
    ])

    para(doc, "实时会话的事件流记录六类事件：会话开始、段落推进、手动切换、暂停、继续、"
              "结束。每条带时间戳与一句说明，按时间倒序展示。事件流是对账的依据——"
              "报告里的数字与这里的事件能对上，才说明链路没有丢消息。")

    section(doc, "3.8", "数据报告")
    para(doc, "报告页把睡眠指标做成可读的形式。上方是四项指标的趋势图，"
              "可切换 7 天 / 30 天；下方是逐日明细表，每行一天，列出四项数值与情绪分。")
    steps(doc, [
        "（1）选择来访者与时间范围，图表与明细同时刷新。",
        "（2）点某一天可在明细中高亮，查看当天是否有会话记录。",
        "（3）点“导出 CSV”下载当前筛选结果，用于外部分析或归档。",
    ])

    para(doc, "实时会话页顶部是会话摘要条，中间左侧放当前场景卡、右侧放事件流，"
              "底部是可切换的候选列表。摘要条上的剩余时间是倒计时，暂停时冻结。")

    para(doc, "报告的四个指标口径如下：SOL 是入睡潜伏期，从上床到入睡的分钟数；"
              "SE 是睡眠效率，实际睡眠时间除以卧床时间；TST 是总睡眠时间；"
              "HRV 是心率变异性。四项都是睡眠医学里的通用定义，本软件不自造评分，"
              "所以报告可以直接与同行的数据对照。")

    section(doc, "3.9", "设备接入")
    para(doc, "设备页管理头显注册与联调。列表显示设备名称、型号、平台、状态、电量与最后在线时间；"
              "下方给出接入契约：WebSocket 地址、消息格式与字段含义，"
              "方便对接头显端时按图索骥。")
    steps(doc, [
        "（1）查看设备列表与在线状态，离线设备显示最后在线时间。",
        "（2）复制 WebSocket 地址用于头显端配置。",
        "（3）点某台设备可看它的遥测记录（心率、电量、帧率、舒适度）。",
    ])

    para(doc, "设备接入页展示的是注册表与契约，不承担配对操作。设备首次上线时由头显端"
              "携带型号与版本注册，之后每次心跳更新状态与电量。"
              "接入契约里写明 WebSocket 地址、消息类型（会话状态、场景切换、遥测上报）"
              "与字段含义，头显端按此实现即可对接。")

    section(doc, "3.10", "设置")
    para(doc, "设置页分两块：用户档案与默认偏好。档案含年龄、性别、ISI 与 PSQI 量表分、"
              "睡眠目标；偏好含默认会话时长、默认淡出秒数与偏好音轨。"
              "档案里的量表分会影响智能体的推荐起点，不是纯展示字段。")

    para(doc, "设置页里的 ISI 与 PSQI 是两份常用量表的得分，填进去会影响智能体推荐的起点："
              "分数越高，推荐越偏向短时长、低刺激的段落。这里不做量表计算，"
              "只接收治疗师录入的分数，避免软件越界做评估。")

    section(doc, "3.11", "交互与无障碍约定")
    para(doc, "界面遵循三条约定，出发点都是“长时间使用不累”：")
    steps(doc, [
        "（1）低刺激：默认暗色，低饱和，避免纯白大色块与高对比强调色。",
        "（2）少动效：不做大面积过渡动画，切换以淡入淡出为主，减少视觉疲劳。",
        "（3）信息分层：一屏只放一个主任务，次要信息折叠，不堆在一屏。",
    ])
    para(doc, "另外两条实用性约定：所有列表支持键盘上下选择，方便治疗师边聊边操作；"
              "所有破坏性操作（删除段落、结束会话）都要二次确认，确认框写明影响范围。")

    section(doc, "3.13", "页面之间的跳转")
    para(doc, "九个页面不是并列的，主要路径有三条，设计时按这三条串联：")
    steps(doc, [
        "（1）编排路径：概览 → 智能体 → 编排器 → 实时会话 → 报告。",
        "（2）内容路径：场景库 / 音景库 → 加入处方 → 编排器。",
        "（3）管理路径：设备页 / 设置页 ↔ 概览。",
    ])
    para(doc, "路径之外不设二级菜单，左侧栏常驻九个入口。这样做的代价是入口略多，"
              "好处是治疗师在演示或培训时能直接指到某个页面。")

    section(doc, "3.12", "状态页与错误提示")
    para(doc, "界面里没有白屏，空数据、加载中与失败都有对应显示：")
    steps(doc, [
        "（1）空数据：列表为空时显示一句说明加一个动作入口，例如“还没有处方，去编排一条”。",
        "（2）加载中：骨架占位，不显示转圈动画，避免长时间转圈带来的焦虑。",
        "（3）失败：页面顶部显示一条可关闭的提示，写明原因与建议动作，不用弹窗。",
        "（4）无权限：直接显示“无权查看该来访者”，不显示空白表格。",
        "（5）接口超时：提示稍后重试，并保留当前页面的输入，不清空用户已填内容。",
    ])

    # ══════ 第四章
    chapter(doc, "第四章", "技术特点与创新点")
    section(doc, "4.1", "主要技术特点")
    steps(doc, [
        "（1）接口先行。页面只依赖一个 SomnaApi 接口，Mock 与真实后端两套实现可随时对调；"
        "后端没写完也能先把前端跑通。",
        "（2）单一状态容器。会话状态、编排草稿与智能体对话集中在一个 zustand store，"
        "跨页共享不需要层层传参。",
        "（3）会话状态机独立。idle / running / paused / completed 四种状态与合法迁移"
        "写成独立模块，前后端共用同一套判断，避免两边逻辑漂移。",
        "（4）处方结构化。智能体的输出不是一段话，而是可直接落库、可二次编辑的处方对象，"
        "带理由、置信度与推理轨迹。",
        "（5）音轨自建。全部音轨由代码合成，不依赖第三方素材，既没有版权问题，也可以复现。",
        "（6）证据分级。每条音轨标注助眠证据等级与来源，把“能不能用、能用多久”写成数据。",
        "（7）零组件库。UI、图表与图标自研，减少依赖体积，也让视觉不被第三方默认样式绑住。",
    ])

    section(doc, "4.2", "创新点")
    steps(doc, [
        "（1）把「怎么放」变成可执行的处方。同类产品多是把音频列表交给用户自己播，"
        "本软件把场景、音轨、时长、淡出固化成有序步骤，可以复用、对比与迭代。",
        "（2）内容与逻辑分离。场景与音轨是数据，编排是逻辑；换内容不改代码，"
        "头显端也不需要重新发版。",
        "（3）智能体可质疑。每次推荐都留下推理轨迹与置信度，治疗师可以推翻并手动改，"
        "而不是接受一个黑箱结果。",
        "（4）指标用睡眠医学口径。SOL、SE、TST、HRV 都是通用定义，不自造评分体系，"
        "报告可以直接拿给同行看。",
    ])

    section(doc, "4.3", "智能体的输出契约")
    para(doc, "智能体的产物不是一段自然语言，而是可以落库、可二次编辑的结构化处方。"
              "返回对象含四部分：一句给人看的话、一条推荐（标题、目标、总时长、段落数组、"
              "理由、置信度）、一条推理轨迹、以及可能的安全提示。")
    steps(doc, [
        "（1）段落数组里每一段含场景、音轨、时长、淡出与说明，与编排器的数据结构一致。",
        "（2）理由与推理轨迹同时返回，便于治疗师判断这个推荐有没有依据。",
        "（3）置信度是 0 到 1 的数值，低于阈值时界面会提示“建议人工调整”。",
        "（4）命中高风险表述时先返回安全提示，推荐结果可能为空，此时不应直接开播。",
    ])
    para(doc, "这样设计的直接好处是：推荐结果能一键进编排器、能和历史处方对比、"
              "能在报告里追溯是哪一次推荐产生的，而不是把模型输出当成一段不可执行的话。")

    section(doc, "4.4", "与人工编排的差别")
    para(doc, "不做这套系统时，处方通常写在纸上或用通用文档记。两者的差别如下（见表4-1）：")
    table(doc, "表4-1", "人工编排与本软件的差别",
          ["环节", "人工做法", "本软件"],
          [
              ["处方载体", "文档或口头交代，格式随意", "结构化数据，段落有序、字段固定"],
              ["参数一致性", "凭经验，换人就变", "时长与淡出落库，可复用可对比"],
              ["内容检索", "翻文件夹找素材", "场景库与音景库可筛选、可试听"],
              ["运行中调整", "现场手动找文件", "控制台一键切换并下发到头显"],
              ["结果记录", "事后回忆或另填表", "会话事件与指标自动留存"],
              ["可追溯性", "较难", "每次推荐留有推理轨迹与置信度"],
          ], [3.2, 6.4, 7.8])
    para(doc, "代价是前期要把内容库建起来，且参数需要治疗师与工程一起定。"
              "对于只需要偶尔放一段音乐的场景，这套系统是偏重的；"
              "它的价值在于同一套处方要反复用、多人用、还要对比效果的时候。")

    section(doc, "4.5", "运行与维护")
    para(doc, "服务端是单个 Node 进程，运维面很小，但四件事要固定下来：")
    steps(doc, [
        "（1）进程守护：用 systemd 或 pm2 常驻，异常退出后自动拉起。",
        "（2）日志：输出到文件并按大小轮转，排查时优先看最后一次启动之后的日志。",
        "（3）数据库备份：SQLite 直接复制 db 文件即可，但要在停写或低峰时复制；"
        "切 Postgres 后用标准备份工具。",
        "（4）前端更新：重新 build 覆盖 dist 即可，后端会自动托管新产物，不需要改配置。",
    ])

    section(doc, "4.6", "响应与容量说明")
    para(doc, "下列数值来自配置与实测，供部署方估算资源：")
    steps(doc, [
        "（1）接口响应：本地环境下列表类接口通常在数十毫秒内返回，"
        "智能体推荐因涉及规则运算与可选模型调用，明显更慢。",
        "（2）音轨体积：演示用合成音轨合计约 15MB，试听时按需加载，不一次性下载。",
        "（3）数据库体积：演示数据（4 账号、25 会话、367 条遥测）下为数百 KB 量级，"
        "增长主要来自会话事件与遥测。",
        "（4）前端构建产物：单页应用打包后为数百 KB，首屏加载后切页不再请求资源。",
        "（5）并发：单进程可支撑机构内数十人同时查看；大并发需加反向代理与多实例，"
        "此时会话状态需改为共享存储。",
    ])

    section(doc, "4.7", "产品定位")
    para(doc, "本软件不是给来访者自助使用的 App，而是给治疗师与机构用的编排控制台。"
              "这一定位决定了几处取舍：")
    steps(doc, [
        "（1）不追求开箱即用：内容库需要先建，参数需要治疗师与工程一起定。",
        "（2）不做社交与内容分发：没有分享、没有社区，避免把治疗场景做成内容平台。",
        "（3）界面克制：低饱和、少动效，因为使用者会长时间盯着它。",
        "（4）数据以可导出为先：报告能导出 CSV，便于存档、写论文或交给同行复核。",
    ])
    para(doc, "如果只是偶尔放一段音乐助眠，这套系统是偏重的；它的价值在于同一套处方要反复用、"
              "多人用，并且要对比不同处方的效果。")

    # ══════ 第五章
    chapter(doc, "第五章", "数据模型与接口")
    section(doc, "5.1", "数据模型")
    para(doc, "后端用 Prisma 定义数据模型，共 13 张表（见表5-1）。"
              "本地开发用 SQLite，切 Postgres 只需改一行 provider 配置。")
    table(doc, "表5-1", "数据模型",
          ["模型", "用途", "关键字段"],
          [
              ["User", "账号与档案", "email、passwordHash、role、therapistId、isiScore、psqi"],
              ["Scene", "VR 场景", "unityKey、lightKelvin、fogDensity、motionSpeed、status"],
              ["AudioTrack", "音轨", "unityKey、kind、lengthSec、evidenceLevel、waveform"],
              ["Protocol", "处方", "ownerId、name、goal、source、rationale"],
              ["ProtocolStep", "处方段落", "protocolId、order、sceneId、audioId、durationMin、fadeSec"],
              ["Session", "会话实例", "userId、phase、stepIndex、accumulatedSec、resumedAt"],
              ["SessionEvent", "会话事件", "sessionId、kind、message、at"],
              ["MetricPoint", "按天指标", "userId、date、sol、efficiency、tst、hrv、mood"],
              ["Device", "头显设备", "name、model、platform、status、battery、lastSeen"],
              ["Conversation", "智能体对话", "ownerId、title、updatedAt"],
              ["ConversationMessage", "对话消息", "role、text、safety、recommendation、warnings"],
              ["AgentRun", "智能体运行记录", "request、provider、model、ok、latencyMs、trace、result"],
              ["Telemetry", "头显遥测", "deviceId、sessionId、heartRate、hrv、fps、comfort"],
          ], [4.2, 3.4, 9.0])

    section(doc, "5.2", "接口分组")
    para(doc, "业务接口统一挂在 /api/v1 下，共 30 个路径，按用途分成六组（见表5-2）。"
              "另有一条 WebSocket 通道用于实时下发。")
    table(doc, "表5-2", "接口分组",
          ["分组", "路径前缀", "主要用途"],
          [
              ["认证", "/auth、/patients", "登录后取身份、取名下来访者列表"],
              ["内容", "/scenes、/audio、/protocols", "场景与音轨的读写、处方保存与读取"],
              ["会话", "/sessions、/sessions/active、/sessions/{id}/phase", "开会话、换段、暂停继续、结束"],
              ["会话扩展", "/sessions/{id}/transition、/events、/enter-scene", "手动切换、事件流、进入场景"],
              ["报告", "/reports/summary、/reports/export/*", "指标汇总与 CSV 导出"],
              ["智能体", "/agent/conversations、/agent/recommend、/agent/stream", "对话、推荐、流式返回"],
              ["设备与运维", "/devices、/me、/metrics、/debug/*", "设备注册、当前用户、指标、调试快进"],
          ], [3.0, 7.4, 7.2])

    steps(doc, [
        "（1）序列化统一：日期用 ISO 字符串，数组与对象统一存为 JSON 文本字段，"
        "避免 SQLite 与 Postgres 之间的类型差异。",
        "（2）错误统一：接口失败返回 error.code 与 error.message 两个字段，"
        "code 供程序判断，message 供界面展示，不用 HTTP 状态码去猜业务原因。",
        "（3）越权统一：读他人数据返回 403 而不是 404，便于前端区分“不存在”与“无权看”。",
        "（4）限流统一：被限流时带重试提示头，前端按提示延后重试，不反复打。",
    ])

    section(doc, "5.3", "会话状态机")
    para(doc, "会话只有四个稳定状态：idle（未开始）、running（运行中）、paused（暂停）、"
              "completed（已结束），另外预留 preparing 与 transitioning 两个过渡态，"
              "用于表达头显正在加载场景或正在淡出。")
    steps(doc, [
        "（1）合法迁移集中写在一个模块里，前端与后端调用同一个判断函数。",
        "（2）计时不用“每秒加一”，而是记累计秒数与恢复时刻，暂停时把已用秒数累加，"
        "这样刷页面或断线重连都不会算错。",
        "（3）每次迁移都写一条 SessionEvent，事件流与报告都以它为准。",
    ])

    section(doc, "5.5", "字段与序列化约定")
    para(doc, "跨端协作最容易出问题的是字段口径，这里把几条约定写清楚：")
    steps(doc, [
        "（1）主键用字符串，前缀区分类型（场景 sc、音轨 au、处方 pr、会话 se 等），便于日志检索。",
        "（2）数组字段（目标、标签、波形、推理轨迹）统一存为 JSON 文本，读取时解析，"
        "避免不同数据库的数组类型差异。",
        "（3）时间统一为 ISO 8601 字符串，前端按本地时区展示，不做二次换算。",
        "（4）数值字段保留原始精度：色温为整数开尔文，雾浓度为小数，时长以分钟为单位。",
        "（5）处方段落用 order 字段排序，不依赖插入顺序；改顺序只改 order，不改 id。",
    ])

    section(doc, "5.4", "鉴权与限流")
    para(doc, "登录成功后签发令牌，之后每个请求在请求头里带令牌。令牌有有效期，"
              "过期后接口返回未授权，前端跳回登录页；刷新页面不会丢登录态，令牌存在浏览器本地。")
    steps(doc, [
        "（1）角色分治疗师、来访者、管理员三种，越权访问统一返回 403。",
        "（2）治疗师可见范围由名下关联决定，读取他人数据会被拦住，判断集中在一处。",
        "（3）登录与注册按时间窗口限流，窗口内超过次数返回限流响应头，前端提示稍后再试。",
        "（4）口令以哈希形式存储，不保存明文；弱口令在注册时被拒绝。",
    ])

    section(doc, "5.6", "数据迁移与备份")
    para(doc, "换机器或切数据库时按下列顺序操作，可以做到不丢数据：")
    steps(doc, [
        "（1）先停服务，避免迁移过程中还在写。",
        "（2）本地 SQLite 直接复制 server/prisma 下的 db 文件；附带的 -wal 与 -shm 文件一并复制。",
        "（3）切 Postgres 时把 schema.prisma 的 provider 改成 postgresql，"
        "改 DATABASE_URL，执行 prisma db push 建表。",
        "（4）需要把演示数据带过去时，跑一次 db:seed 重新灌；真实数据应另行导入。",
        "（5）启动后访问 /api/v1/scenes 确认数据在，再看报告页数字是否合理。",
    ])

    section(doc, "5.7", "接口示例")
    para(doc, "以“取场景列表”和“开会话”两条为例，说明请求与响应的形状：")
    steps(doc, [
        "（1）GET /api/v1/scenes，请求头带令牌，响应为数组，每项含 id、name、category、"
        "unityKey、lightKelvin、fogDensity、motionSpeed、status。",
        "（2）POST /api/v1/sessions，请求体含 protocolId 与可选的起始段落，"
        "响应返回会话 id、phase、stepIndex、stepCount 与当前场景音轨。",
        "（3）PATCH /api/v1/sessions/{id}/phase，请求体含目标阶段（pause / resume / complete），"
        "服务端校验迁移是否合法，非法时返回 422 与原因。",
        "（4）失败响应统一为 error.code 与 error.message；前端按 code 决定提示文案。",
    ])

    section(doc, "5.8", "安全与隐私")
    para(doc, "系统处理的是与睡眠健康相关的数据，即使演示数据是虚构的，"
              "接入真实数据时的边界也必须先定清楚：")
    steps(doc, [
        "（1）口令只存哈希，不存明文；接口日志不打印口令与令牌。",
        "（2）令牌有有效期，过期即失效；不提供“永久登录”。",
        "（3）数据按人隔离：治疗师只能看到名下来访者，跨人读取返回 403。",
        "（4）内容库与业务数据分开授权：来访者可读内容库，但不能改。",
        "（5）导出的 CSV 只含指标与时间，不含口令、令牌与内部主键。",
        "（6）部署在机构内网时建议关闭公网访问；用隧道演示后要立即关闭。",
        "（7）本项目代码与演示数据不含任何真实患者信息；接入真实数据前应做合规评估。",
    ])

    # ══════ 第六章
    chapter(doc, "第六章", "典型使用流程")
    section(doc, "6.1", "治疗师：从描述到一条处方")
    steps(doc, [
        "（1）登录后先在概览切换到来访者，确认量表分与历史指标。",
        "（2）进智能体页，用一句话描述当前困难，例如“入睡慢、夜里易醒”。",
        "（3）看返回的处方：段落数量、每段时长、总时长是否合理。",
        "（4）点“应用到编排器”，在时间轴上微调时长与淡出。",
        "（5）补齐处方名称与目标，保存。",
    ])

    section(doc, "6.2", "开播与实时切换")
    steps(doc, [
        "（1）在编排器点“开始会话”，进入实时控制台。",
        "（2）确认头显端已连上 WS，设备页显示在线。",
        "（3）按来访者反馈手动切换场景，切换会立即下发。",
        "（4）需要中断时点暂停，确认计时停止后再恢复。",
        "（5）结束后回到报告页，看本次会话对指标的影响。",
    ])

    section(doc, "6.7", "内容更新流程")
    para(doc, "新增一个场景或一条音轨，按下面的顺序走，避免改一半导致历史会话引用失效：")
    steps(doc, [
        "（1）先在内容库里以草稿状态新增，不对外可见。",
        "（2）补齐参数：场景填色温、雾浓度、运动速度；音轨填类型、时长、证据等级与来源。",
        "（3）在编排器里试排一次，确认时长与淡出合理。",
        "（4）确认无误后把状态改为已发布，头显端下次拉取即可见。",
        "（5）下架一律用状态标记，不物理删除，已有会话仍能引用到它。",
    ])

    section(doc, "6.3", "机构：内容库的维护")
    steps(doc, [
        "（1）治疗师或管理员才可新增/修改场景与音轨，来访者只读。",
        "（2）新增音轨时填写助眠证据等级与来源，证据不足的标为“需谨慎”。",
        "（3）场景参数（色温、雾浓度、运动速度）与头显端约定一致，改后需通知头显侧。",
        "（4）下架场景用状态字段标记，不物理删除，避免历史会话引用失效。",
    ])

    section(doc, "6.4", "五分钟演示流程")
    para(doc, "汇报或验收时按下列顺序走一遍，能覆盖主要亮点且不易翻车：")
    steps(doc, [
        "（1）0:00 登录治疗师账号，概览页说明四个指标卡与来访者切换。",
        "（2）0:50 进智能体，输入一句状态描述，展示返回的处方与推理轨迹。",
        "（3）1:40 点“应用到编排器”，展示时间轴自动生成，再手动改一段时长。",
        "（4）2:30 开播进入实时会话，展示倒计时、手动切换场景与事件流。",
        "（5）3:20 暂停再继续，说明计时为什么不会算错。",
        "（6）3:50 结束会话，回报告页看指标与导出 CSV。",
        "（7）4:30 设备页展示头显在线状态与接入契约。",
    ])
    para(doc, "演示前建议把浏览器窗口设为 1600×900 以上，否则三栏布局会挤；"
              "另外先跑一遍 npm run smoke，确认后端各项自检通过。")

    section(doc, "6.5", "场景与音轨的配对规则")
    para(doc, "编排时场景与音轨不是随便配的，下面几条是团队内部约定，也写进了内容库的标签里：")
    steps(doc, [
        "（1）同类配同类：自然环境场景配环境音，室内场景配低频音景，避免观感与听感冲突。",
        "（2）证据等级优先：入睡阶段优先用证据等级高的音轨；证据不足的只放在放松段。",
        "（3）频率与色温同向：色温偏低的场景配低频音景，保持整体“沉”下去的方向一致。",
        "（4）单段不超过 12 分钟：超过后注意力容易涣散，建议拆成两段换场景。",
    ])

    section(doc, "6.10", "演示数据说明")
    para(doc, "数据库初始化后会灌入一批演示数据，用于把界面填满、让指标有趋势可看。"
              "按当前种子脚本的实际结果：4 个账号（1 名治疗师、2 名来访者、1 个自助注册样本）、"
              "8 个场景、26 条音轨、9 条处方、25 条历史会话、90 条按天指标、367 条设备遥测。")
    para(doc, "这些数据全部由脚本生成，姓名与量表分是虚构的，与任何真实人物无关，"
              "也不来自任何真实患者记录。要换成自己的演示数据，改种子脚本后执行 db:reset 重灌即可，"
              "不要直接改数据库，否则下次重灌会被覆盖。")

    section(doc, "6.9", "角色权限矩阵")
    para(doc, "三类角色能做什么，明确成表比散在代码里更好核对（见表6-1）：")
    table(doc, "表6-1", "角色权限矩阵",
          ["能力", "治疗师", "来访者", "管理员"],
          [
              ["查看自己的档案", "可", "可", "可"],
              ["查看名下/本人指标", "名下全部", "仅本人", "全部"],
              ["查看会话与事件流", "名下全部", "仅本人", "全部"],
              ["新建与修改处方", "可", "不可", "可"],
              ["修改共享内容库", "可", "不可", "可"],
              ["开始/暂停/结束会话", "可", "不可", "可"],
              ["导出报告 CSV", "名下数据", "本人数据", "全部"],
              ["管理设备注册表", "可查看", "不可", "可"],
          ], [5.4, 3.6, 3.4, 3.4])
    para(doc, "矩阵里“可查看”与“可修改”是分开的：设备注册由头显端自动上报，"
              "Web 侧只做展示，避免误删导致设备失联。")

    section(doc, "6.8", "验收走查清单")
    para(doc, "验收时按下列顺序走一遍，能覆盖主要功能与常见故障点：")
    steps(doc, [
        "（1）未登录访问 /composer，应跳回登录页而不是白屏。",
        "（2）用来访者账号登录，确认看不到切换来访者的下拉。",
        "（3）用治疗师账号登录，切换来访者，确认指标与报告随之变化。",
        "（4）智能体输入一句过短描述，确认置信度偏低并提示补充信息。",
        "（5）智能体输入含高风险表述的内容，确认先返回安全提示。",
        "（6）把推荐应用到编排器，确认段落、时长、淡出都被填上。",
        "（7）改一段时长后开播，确认实时页显示的总时长已变。",
        "（8）开播后点暂停，等待数秒再继续，确认已用时间没有跳变。",
        "（9）手动切换一次场景，确认事件流新增一条记录。",
        "（10）结束后回报告页，确认当天数据已更新，并能导出 CSV。",
        "（11）设备页断开一台设备，确认状态变为离线且显示最后在线时间。",
        "（12）在 server 目录跑 npm run smoke，确认 97 项自检全部通过。",
    ])

    section(doc, "6.6", "排障顺序")
    para(doc, "出问题时的排查顺序固定下来，避免东看一处西看一处：")
    steps(doc, [
        "（1）先看页面能不能打开。打不开是静态托管或端口问题，与业务无关。",
        "（2）再看接口能不能返回。访问 /api/v1/scenes，返回 JSON 说明后端与数据库正常。",
        "（3）然后看鉴权。未登录返回 401 属正常；已登录仍 401 说明令牌过期或没带上。",
        "（4）最后看业务错误码。403 是越权，404 是对象不存在，422 是参数不合法。",
        "（5）实时问题单独看 WS：设备页状态、事件流里有没有对应记录。",
    ])

    # ══════ 第七章
    chapter(doc, "第七章", "常见问题与术语")
    section(doc, "7.1", "常见问题")
    for q, a in [
        ("打开页面是空白。", "多为浏览器不支持 WebGL 2 或版本过低。换 Chrome/Edge 100 以上再试。"),
        ("登录后看不到来访者。",
         "来访者账号本身只能看自己；治疗师账号需有 therapistId 关联，"
         "演示账号已带关联，自建账号需在数据库里补。"),
        ("场景预览很卡。", "3D 预览吃 GPU。集成显卡可先关掉泼溅预览，只用静态图确认。"),
        ("音轨试听没声音。", "先看浏览器是否拦截自动播放；点一下播放按钮即解除。"),
        ("切换场景头显没反应。",
         "确认设备已连 WS：设备页状态应为在线；再看事件流里是否有切换记录。"),
        ("报告数字和头显对不上。",
         "报告按天聚合，同一天多次会话取汇总值；单次会话的明细在会话记录里。"),
        ("能不能不用 SQLite。",
         "能。把 Prisma 的 provider 改成 postgresql 并改连接串即可，字段类型已按跨库兼容设计。"),
        ("导出的 CSV 打不开。",
         "文件带 UTF-8 BOM，Excel 可直接打开；若用其它工具，注意按 UTF-8 解析。"),
    ]:
        para(doc, q)
        para(doc, a)

    section(doc, "7.6", "页面清单")
    para(doc, "Web 端共 9 个页面，路由与职责如下（见表7-1），排查时可按路由定位到代码目录。")
    table(doc, "表7-1", "页面清单",
          ["路由", "页面", "职责"],
          [
              ["/", "概览", "指标卡、趋势、最近处方与快捷入口"],
              ["/agent", "智能体", "对话、推荐处方、推理轨迹"],
              ["/scenes", "VR 场景", "场景库浏览、参数查看、加入处方"],
              ["/audio", "音乐与音景", "音轨库、试听、证据等级"],
              ["/composer", "会话编排", "时间轴编辑、处方元信息、保存与开播"],
              ["/live", "实时会话", "运行中控制、手动切换、事件流"],
              ["/metrics", "数据报告", "指标趋势、逐日明细、导出"],
              ["/devices", "设备接入", "设备注册表、接入契约、遥测"],
              ["/settings", "设置", "用户档案、默认偏好、运行环境"],
          ], [2.4, 3.2, 11.0])

    section(doc, "7.2", "术语说明")
    for line in [
        "处方（Protocol）：一条有序的会话编排，由若干段落组成，可保存、复用、对比。",
        "段落（ProtocolStep）：处方中的一段，绑定一个场景、一条音轨、时长与淡出。",
        "会话（Session）：处方的运行时实例，带当前段落、进度与生理值。",
        "SOL：入睡潜伏期，从上床到入睡的分钟数，越小越好。",
        "SE：睡眠效率，实际睡眠时间占卧床时间的比例。",
        "TST：总睡眠时间。",
        "HRV：心率变异性，用于观察放松程度。",
        "证据等级：音轨助眠效果的研究支持程度，分强、中等、有限、不足、需谨慎五档。",
        "泼溅（Gaussian Splatting）：一种三维场景表示方式，本软件用于场景预览。",
        "过渡态：preparing 与 transitioning，表示头显正在加载场景或正在淡出。",
    ]:
        para(doc, line)

    section(doc, "7.3", "已知限制")
    steps(doc, [
        "（1）头显端为程序化占位环境，场景是参数驱动的色温与雾效，尚未接入真实美术资源。",
        "（2）智能体当前以规则引擎为主，接口已为真实大模型预留，"
        "换模型不影响页面与接口契约。",
        "（3）音频为代码合成的循环素材，时长与频谱可控，但不是专业录音棚成品。",
        "（4）指标为演示数据（4 个账号、90 条按天记录），不代表真实临床效果。",
        "（5）本软件不提供诊断结论，也不替代医生的判断；报告中任何数值仅供治疗师参考。",
    ])

    section(doc, "7.7", "术语补充")
    for line in [
        "编排器（Composer）：把场景与音轨按时间顺序组织成处方的页面。",
        "控制台（Live）：会话运行中的操作页面，负责切换、暂停与结束。",
        "证据等级：音轨助眠效果的研究支持程度，五档，见 3.5 节。",
        "推理轨迹：智能体给出推荐时留下的判断步骤，用于可解释性。",
        "置信度：智能体对自己推荐的把握，0 到 1，过低时界面提示人工调整。",
        "遥测（Telemetry）：头显上报的心率、电量、帧率、舒适度等运行数据。",
        "客户端隔离：同一 Wi-Fi 下设备互相不可见的网络策略，会导致局域网访问失败。",
    ]:
        para(doc, line)

    section(doc, "7.9", "常见问题补充")
    for q, a in [
        ("默认端口被占用怎么办。", "改 server/.env 里的 PORT，同时改前端代理目标或 VITE_API_BASE。"),
        ("能否多人同时编辑同一条处方。",
         "当前不支持协同编辑。同一处方同时被两人保存时以最后保存的为准，建议约定由一人维护。"),
        ("处方能复制吗。",
         "可以从已有处方“另存为新处方”，再改名称与段落；直接复制数据库记录会漏掉段落关联。"),
        ("切换 Postgres 后中文乱码。", "确认连接串与库编码为 UTF-8，Prisma 侧无需额外设置。"),
        ("设备一直显示离线。",
         "先看设备是否真的通电联网，再看服务端是否能收到心跳；隧道模式下地址变了设备就找不到。"),
        ("能否导出单个会话的明细。",
         "报告页导出的是按天的指标；单次会话的事件流在实时页可见，暂无单独的导出按钮。"),
    ]:
        para(doc, q)
        para(doc, a)

    section(doc, "7.4", "维护与反馈")
    para(doc, "本说明书与软件同版本发布。若发现描述与实际不符，以应用内为准并反馈，下一版修订。"
              "最容易过期的三类内容：默认配置值、内容库条目数量、接口路径。")
    para(doc, "内容库变动时不需要改说明书正文，但以下两处要同步：表1-1 的功能清单、"
              "以及第三章里提到的场景与音轨条数。数字对不上比描述笼统更容易被追问。")

    section(doc, "7.4", "交付物清单")
    para(doc, "随软件交付的文件与脚本如下（见表7-2）：")
    table(doc, "表7-2", "交付物清单",
          ["文件或目录", "用途"],
          [
              ["package.json / vite.config.ts", "前端依赖与构建配置（含 5183 端口与接口代理）"],
              ["server/package.json", "后端依赖与脚本（db:init、smoke、audio:generate）"],
              ["server/prisma/schema.prisma", "数据模型定义，13 张表"],
              ["server/scripts/smoke.ts", "97 项端到端自检"],
              ["server/scripts/generate-audio.mjs", "音轨合成脚本，产物在 server/public/audio"],
              ["tools/*.mjs", "局域网访问、隧道、停止服务等运维脚本"],
              ["docs/ARCHITECTURE.md", "系统边界与分层说明"],
              ["docs/API-CONTRACT.md", "接口契约，头显端对接必读"],
              ["docs/AUDIO-EVIDENCE.md", "音轨助眠证据等级与来源"],
          ], [6.6, 10.0])

    section(doc, "7.4", "版本与发布说明")
    para(doc, f"本说明书对应 {SOFTWARE_VERSION} 版本，为该软件的首次发表版本，"
              "涵盖第一章至第七章描述的全部功能。文中界面元素名称与应用内文案一致，"
              "便于对照操作；若因版本更新导致文案微调，以应用内显示为准。")
    para(doc, "文中出现的姓名、量表分、会话记录与指标均为虚构的演示数据，与任何真实人物无关，"
              "也不来自任何真实患者数据。后续版本的增补与修复不在本说明书范围内。")

    # ══════ 第八章
    chapter(doc, "第八章", "附录：接口清单")
    para(doc, "接口统一挂在 /api/v1 下，共 30 个路径（见表8-1）。"
              "表中“用途”一栏对应第三章的操作，便于对照。")
    table(doc, "表8-1", "接口清单",
          ["方法", "路径", "用途"],
          [
              ["GET", "/auth/me", "取当前登录身份"],
              ["GET", "/patients", "取名下来访者列表"],
              ["GET", "/scenes", "场景列表"],
              ["GET", "/scenes/{id}", "场景详情"],
              ["POST", "/scenes", "新增场景"],
              ["PUT", "/scenes/{id}", "修改场景"],
              ["GET", "/audio", "音轨列表"],
              ["GET", "/audio/{id}", "音轨详情"],
              ["POST", "/audio", "新增音轨"],
              ["PUT", "/audio/{id}", "修改音轨"],
              ["GET", "/protocols", "处方列表"],
              ["POST", "/protocols", "保存处方"],
              ["GET", "/protocols/{id}", "处方详情（含段落）"],
              ["PUT", "/protocols/{id}", "更新处方与段落"],
              ["POST", "/sessions", "开始会话"],
              ["GET", "/sessions/active", "取当前运行中的会话"],
              ["GET", "/sessions/{id}", "会话详情"],
              ["POST", "/sessions/{id}/phase", "暂停/继续/结束"],
              ["POST", "/sessions/{id}/transition", "手动切换段落"],
              ["POST", "/sessions/{id}/events", "写入事件"],
              ["GET", "/sessions/{id}/events", "事件流"],
              ["POST", "/sessions/enter-scene", "进入指定场景"],
              ["GET", "/metrics", "按天指标"],
              ["GET", "/reports/summary", "报告汇总"],
              ["GET", "/reports/export/metrics.csv", "导出指标 CSV"],
              ["GET", "/reports/export/sessions.csv", "导出会话 CSV"],
              ["GET", "/devices", "设备列表"],
              ["GET", "/me", "当前用户档案"],
              ["POST", "/agent/recommend", "智能体推荐处方"],
              ["POST", "/agent/stream", "智能体流式返回"],
          ], [1.6, 7.0, 8.0])
    para(doc, "另有 3 个智能体对话相关路径（/agent/conversations、/agent/conversations/{id}、"
              "/agent/messages）与 1 条 WebSocket 通道（/ws/vr），合计 34 个接入点。"
              "调试用的快进接口（/debug/sessions/{id}/fast-forward）仅在开启调试开关时可用。")

    # ══════ 第九章
    chapter(doc, "第九章", "附录：数据字典")
    para(doc, "下列字段是排查数据问题时最常用的，字段名与数据库、接口一致（见表9-1）。")
    table(doc, "表9-1", "关键字段说明",
          ["表 / 字段", "类型", "含义"],
          [
              ["User.email / passwordHash", "字符串", "登录邮箱与口令哈希"],
              ["User.role", "字符串", "therapist / patient / admin"],
              ["User.therapistId", "字符串", "来访者所属治疗师，决定可见范围"],
              ["User.isiScore / psqi", "整数", "两份量表的得分，影响推荐起点"],
              ["Scene.lightKelvin", "整数", "色温，开尔文，越低越偏暖"],
              ["Scene.fogDensity / motionSpeed", "小数", "雾浓度与画面运动速度"],
              ["Scene.unityKey", "字符串", "头显侧的寻址键，Web 不托管资源"],
              ["AudioTrack.lengthSec", "整数", "音轨时长（秒）"],
              ["AudioTrack.evidenceLevel", "字符串", "强/中等/有限/不足/需谨慎"],
              ["AudioTrack.waveform", "JSON", "波形采样点，用于前端绘制"],
              ["ProtocolStep.order", "整数", "段落顺序，排序以此为准"],
              ["ProtocolStep.durationMin / fadeSec", "整数", "段落时长（分钟）与淡出（秒）"],
              ["Session.phase", "字符串", "idle / running / paused / completed"],
              ["Session.accumulatedSec", "整数", "已累计使用秒数，暂停时累加"],
              ["Session.resumedAt", "时间", "本次恢复时刻，用于推算已用时间"],
              ["SessionEvent.kind / message", "字符串", "事件类型与一句话说明"],
              ["MetricPoint.date", "字符串", "按天聚合的日期，格式 yyyy-MM-dd"],
              ["MetricPoint.sol / efficiency / tst / hrv", "数值", "四项睡眠指标"],
              ["Device.status / battery", "字符串 / 整数", "设备在线状态与电量"],
              ["AgentRun.trace / result", "JSON", "推理轨迹与结构化处方"],
          ], [5.6, 2.4, 9.6])
    para(doc, "两处刻意的取舍：一是处方段落用 order 排序而不依赖插入顺序，"
              "调整顺序不会改主键；二是会话计时不存“已用秒数增量”，"
              "而存累计值与恢复时刻，刷页面或断线重连都不会算错。")

    # ══════ 第十章
    chapter(doc, "第十章", "附录：自检项分类")
    para(doc, "服务端自带端到端自检脚本，共 97 项检查。按覆盖范围分类如下（见表10-1），"
              "改完代码先跑一遍再上机验，能省掉大量手工回归。")
    table(doc, "表10-1", "自检项分类",
          ["分类", "检查内容", "典型项"],
          [
              ["纯函数", "状态机迁移、计时推算、段落序号边界", "暂停后计时不再走"],
              ["认证", "登录成功/失败、令牌换身份、弱口令拒绝、限流响应头", "错误口令返回 401"],
              ["越权", "跨用户读指标、跨角色改内容库", "跨用户读指标返回 403"],
              ["内容", "场景与音轨的增改查、发布状态", "新增场景后列表可见"],
              ["处方", "保存、读取、段落顺序", "段落按 order 排序"],
              ["会话", "开会话、暂停、继续、结束、切段", "暂停后 phase 为 paused"],
              ["事件", "事件写入与读取", "切段后事件流新增一条"],
              ["报告", "按天聚合、CSV 导出", "导出内容含列名"],
              ["智能体", "推荐结构、置信度范围、风险拦截", "高风险输入先返回安全提示"],
              ["设备与遥测", "设备注册、状态更新、遥测写入", "离线设备显示最后在线时间"],
          ], [3.0, 8.6, 6.0])
    para(doc, "自检脚本用的是真实 HTTP 与 WebSocket 调用，不是单元测试的模拟对象，"
              "所以能发现“接口通了但字段没对上”这类问题。跑之前需要先 db:init，"
              "否则库是空的，部分检查会因缺数据而失败。")
    para(doc, "自检项与说明书章节的对应关系：认证类对应 3.1，内容类对应 3.4 与 3.5，"
              "处方与会话类对应 3.6 与 3.7，报告类对应 3.8，设备类对应 3.9。"
              "验收时若某一类自检项失败，直接翻对应章节核对界面行为，比逐条读代码快。")

    section(doc, "10.2", "自检与章节的对应")
    para(doc, "自检项与说明书章节的对应关系如下（见表10-2），验收时可按类定位：")
    table(doc, "表10-2", "自检分类与章节对应",
          ["自检分类", "对应章节", "核对要点"],
          [
              ["认证", "3.1 登录页", "登录失败提示、令牌过期跳转"],
              ["内容", "3.4 / 3.5", "场景与音轨列表、参数是否与卡片一致"],
              ["处方", "3.6 会话编排", "段落顺序、时长、淡出是否可改可存"],
              ["会话", "3.7 实时会话", "暂停后倒计时冻结、结束后状态为已完成"],
              ["报告", "3.8 数据报告", "指标与逐日明细一致、CSV 可打开"],
              ["智能体", "3.3 智能体", "推荐结构完整、置信度偏低时有提示"],
              ["设备", "3.9 设备接入", "在线状态、最后在线时间、遥测记录"],
              ["越权", "6.9 权限矩阵", "跨来访者读取应被拒绝"],
          ], [3.0, 4.4, 9.6])
    para(doc, "这一节不是功能说明，而是为审查与验收准备的索引：如果哪一类自检项失败，"
              "直接翻对应章节核界面行为，比逐条读代码快。")

    para(doc, "本说明书到此结束。若需核对功能细节，请对照应用内界面操作；"
              "若需核对技术实现，请参阅提交的源程序前三十页与后三十页。"
              "文中所有数值均取自程序默认配置或数据库实测结果，与源代码一致。")

    para(doc, "补充说明：第九章与第十章的两张表（数据字典、自检分类）是为了让审查与验收时"
              "能快速核对“软件确实做到了说明书里写的事”而写的，不属于功能描述；"
              "若后续版本调整了字段或自检范围，这两张表应同步更新。")

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"03-软件说明书-{SOFTWARE_FULL}{SOFTWARE_VERSION}.docx"
    doc.save(str(path))
    return path


def main() -> None:
    print("  已生成 %s" % build().name)


if __name__ == "__main__":
    main()