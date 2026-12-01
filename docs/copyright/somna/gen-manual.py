"""Somna 说明书（重写版）：只保留 7 个部分，配 10 张线上实拍截图。

## 结构（按用户要求裁掉其余内容）

  第一章 项目背景
  第二章 核心功能
  第三章 软件环境
  第四章 网络环境
  第五章 安装部署流程
  第六章 软件界面介绍（10 页，每页一图）
  第七章 技术特点与创新点

删除：数据模型与接口、典型使用流程、常见问题与术语、附录（接口清单/数据字典/
自检分类）、读者与阅读约定、命名约定。

## 用词纪律

  不用：完全、完美、彻底、无缝、极致、100%、全自动、一劳永逸
  闭环只在描述技术路线时出现一次，并写明是反馈回路
  多用具体数字与界面元素名（21 分钟、87%、3 段、50 分钟、2200K、0.60、0.08）

## 图

10 张截图取自线上站点 http://1.14.122.94:8787/ （1650×985），
用 Edge CDP 登录后逐页截取，见 somna-shots.py。
图宽 9cm（高约 5.4cm ≈ 12 行），保证同页仍有 30 行以上正文。
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SHOTS = Path(r"E:\ppt\Somna软著材料\shots")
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


def setup(doc):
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



def page_break(doc):
    """章节内强制换页：一张 14.6cm 的图占 19 行，两个小节挤一页必然跌破 30 行。"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    p.paragraph_format.line_spacing = Pt(1)
    p.add_run().add_break(WD_BREAK.PAGE)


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


def shot(doc, name, label, cap_text, width_cm=14.6):
    path = SHOTS / name
    if not path.exists():
        print("  ⚠️ 缺图：%s" % name)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(5)
    pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(doc, f"{label}  {cap_text}")



FIGDIR = Path(r"E:\ppt\Somna软著材料\figs")


def fig(doc, name, label, cap_text, width_cm=14.6):
    """插入 figs 目录下的自制图（树状图、饼图、条形图）。"""
    path = FIGDIR / name
    if not path.exists():
        print("  ⚠️ 缺图：%s" % name)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(doc, f"{label}  {cap_text}")



def fig_row(doc, left, right, width_cm=7.8):
    """两张图并排一行：cells 里各放图与题注，无边框，居中。"""
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tbl_pr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    for i in range(2):
        t.columns[i].width = Cm(width_cm + 0.6)

    for cell, (path, label, cap_text) in zip(t.rows[0].cells, (left, right)):
        cell.width = Cm(width_cm + 0.6)
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        p.add_run().add_picture(str(path), width=Cm(width_cm))

        p2 = cell.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.space_before = Pt(1)
        p2.paragraph_format.space_after = Pt(2)
        p2.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        run = p2.add_run(f"{label}  {cap_text}")
        font(run, 9)
        run.font.color.rgb = RGBColor(0, 0, 0)
        run.font.italic = False

    for row in t.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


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


def loop_diagram(doc):
    """分阶段方案示意：五个环节 + 一条反馈带。"""
    boxes = ["脑电采集, 唤醒特征解码, 参数决策, 刺激参数调制, VR / 音频输出"]
    cols = len(boxes) * 2 - 1
    t = doc.add_table(rows=2, cols=cols)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tbl_pr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    widths = [2.6 if i % 2 == 0 else 0.6 for i in range(cols)]
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)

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
            font(p.add_run(boxes[i // 2]), 9, bold=True)
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear")
            shd.set(qn("w:fill"), "F2F2F2")
            cell._tc.get_or_add_tcPr().append(shd)
        else:
            font(p.add_run("→"), 9)

    merged = t.rows[1].cells[0]
    for i in range(1, cols):
        merged = merged.merge(t.rows[1].cells[i])
    merged.text = ""
    p = merged.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    font(p.add_run("◀ 状态反馈：解码结果用于调整下一轮参数；入睡阶段可切换为闭眼模式"), 8.5)

    for row in t.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    caption(doc, "图1-3  分阶段调控方案示意")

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
    chapter(doc, "第一章", "项目背景")
    section(doc, "1.1", "失眠干预的现状")
    para(doc, "慢性失眠是高发的睡眠与精神健康问题。其中一类以入睡困难为核心表现，"
              "伴随睡前持续性的认知高唤醒，常见形态是反复回想白天的事、为明天担忧、"
              "把睡不好往坏处想。这类人群的共同点不是不想睡，而是躺下后难以自行停止思虑，"
              "越要求自己别想，思虑越密集。")
    para(doc, "药物助眠起效较快，但存在依赖、次日残留镇静与认知影响等风险，不适合长期使用。"
              "国际指南把失眠的认知行为疗法列为一线非药物方案。该疗法中的认知解离、"
              "意象放松与预设担忧时间等技术在门诊场景下有明确应用价值，"
              "但这些技术要求使用者具备较好的主观觉察与自主调节能力。")
    para(doc, "困难集中在卧床阶段。此时环境安静、外部刺激减少，侵入性思维更容易占据注意。"
              "要单凭意志终止思虑，并按流程完成放松练习，对多数人并不容易。"
              "执行困难与依从性不足直接影响疗法的落地效果。这构成一个现实需求："
              "需要一种由客观生理信号参与判断、能在思虑出现时给出外部提示的干预方式。")

    para(doc, "临床上的处理顺序通常是先评估、再干预、后复评。评估靠量表与主诉，"
              "干预靠药物或行为疗法，复评再看量表。这条链路里，干预过程本身几乎是黑箱："
              "患者回家做了什么、做到什么程度、有没有中断，医生只能靠回忆记录。"
              "软件能参与的部分，正是把干预过程变成可描述、可回看、可调整的东西。")

    para(doc, "另一个常被忽略的环节是记录。哪一种引导语对哪一类思虑更有效，"
              "往往取决于治疗师的经验，而这些经验很难写成可核对的条目，"
              "也难以在同行之间传递。软件能做的，是把这些经验落成参数与记录，"
              "让它可以被复核。")

    section(doc, "1.2", "现有技术手段的不足")
    para(doc, "围绕助眠已出现多类技术手段，包括虚拟现实场景放松、音频冥想、"
              "以及基于生理信号的干预设备。它们的主要局限在于流程在干预前就已确定：")
    para(doc, "一是刺激内容固定。场景、音乐与引导词按预设脚本播放，"
              "过程中不随使用者当前状态变化，也无法判断此刻应加强还是减弱刺激。")
    para(doc, "二是难以对应个体差异。同一段音频对甲合适，对乙可能偏快或偏亮。"
              "预设方案只能取平均，无法按当下的唤醒水平调整参数。")
    para(doc, "三是视觉负荷。多数虚拟现实助眠方案依赖持续的画面输入，"
              "而持续视觉刺激可能提高皮层兴奋水平，与入睡阶段的需求相反。")

    para(doc, "把现有内容库摊开看，这个局限更清楚。当前内置 8 个场景，"
              "自然类 4 个、宇宙类 2 个、室内类 2 个（如图1-1）。"
              "26 条音轨按助眠证据等级分档后，标记为有限的 20 条，"
              "中等3 条，需谨慎2 条，不足1 条，强级为 0（如图1-2）。")
    fig_row(doc, (FIGDIR / "fig-pie-scene.png", "图1-1", "内容库场景类别构成"),
            (FIGDIR / "fig-bar-evidence.png", "图1-2", "26 条音轨的助眠证据等级"),
            width_cm=7.4)
    para(doc, "三类场景在用途上有区别：自然类（森林晨雾、海岸夜潮、竹林深处、雪原静室）"
              "以环境声与色温为主，适合建立包裹感；宇宙类（星空穹顶、极光冰湖）视觉信息少、"
              "运动速度低，适合作为入睡段的背景；室内类（雨夜书房、篝火营地）带生活痕迹，"
              "对独居使用者更有熟悉感，常用于开场。")
    para(doc, "场景数量写在内容库里，不写死在代码里。新增一个场景只需补参数与寻址键，"
              "处方页面自动出现新卡片。下架用状态标记，历史处方仍能显示当时用的场景名。")
    para(doc, "把 26 条分开看，标记为有限的 20 条多数是环境声与器乐，"
              "单听舒适，但缺少针对入睡过程的直接证据；"
              "标记为中等的 3 条集中在双耳节拍这一支，证据来自节拍与脑波节律的对应关系，"
              "适用条件比音乐窄；两条需谨慎的是宽带噪声类，有报告指出长时间使用可能干扰睡眠结构，"
              "所以只在短时段里给出提示。")
    para(doc, "这个分布说明一件事：内容库能提供的干预强度有上限，"
              "缺的是在合适的时候用合适的那一条。证据等级越低的素材，"
              "越需要按当下的状态决定用多久、何时收，也就越依赖状态判断而不是固定脚本。")

    para(doc, "开环方案还有一个隐性成本：治疗师无法判断这次干预有没有起作用。"
              "脚本播完，人躺下，中间发生了什么没有记录。下一次只能凭印象调整，"
              "经验难以积累。要把干预做成可改进的流程，至少需要三样东西："
              "刺激的结构化描述、运行时状态的可观测、结果的量化记录。")

    section(doc, "1.3", "本项目的做法")
    para(doc, "本项目采用分阶段方案：先在虚拟现实环境中完成放松意象的学习与自我调节训练，"
              "再在入睡阶段切换为闭眼模式，依托脑电信号判断认知唤醒水平，"
              "据此调整音乐参数与意象引导的密度（如图1-3）。")
    fig(doc, "fig-flow.png", "图1-3", "分阶段调控方案示意", 15.6)
    para(doc, "第一阶段解决的是意象从哪里来的问题。使用者戴着显式头显，"
              "在引导下建立属于自己的放松画面，并练习把注意从思虑迁移到画面上。"
              "抽象的正念式觉察在这里被换成具体的、可复述的画面，执行门槛随之下降。")
    para(doc, "第二阶段解决的是当下该放什么的问题。撤掉持续画面，只保留声音。"
              "脑电侧解码与认知唤醒相关的特征，决策侧据此调整节奏、频谱重心、音量包络，"
              "以及意象引导出现的间隔。唤醒偏高时增加引导与遮蔽，唤醒回落时逐步减少介入。")
    para(doc, "这一思路的落点是让使用者不必单靠意志停下来，改由外部信号提示，"
              "并把干预依据从主观报告推进到可记录的生理指标。"
              "它不替代治疗师，也不改变疗法本身的结构，只把执行环节做得容易一些。")

    section(doc, "1.4", "软件在项目中的范围")
    para(doc, "本项目已实现的软件，是上述方案中负责内容与编排的那一层："
              "一套面向治疗师与机构的 Web 管理与编排控制台。它把「放什么、什么时候换、"
              "淡出多久」固化成结构化处方，并负责会话运行时的下发与记录。")
    para(doc, "已实现范围包括 9 个页面，分别是概览、智能体、VR 场景、音乐与音景、"
              "会话编排、实时会话、数据报告、报告导出、设备接入与设置。"
              "后端有 13 张数据表、30 个接口路径，端到端检查 97 项。"
              "前端与后端源码共 73 个文件，约 1.5 万行。")
    para(doc, "需要说明边界：脑电采集与参数决策属于项目的后续阶段，不是本版本已交付的功能。"
              "本版本在数据结构上做了预留：设备遥测表含心率与心率变异性字段，"
              "会话状态机预留了准备与过渡两个阶段，用于表达正在加载场景正在淡出。"
              "后续接入脑电特征时，扩展点落在既有结构上。")
    para(doc, "本软件不做诊断，不替代医生的判断，也不宣称疗效。"
              "涉及医疗器械的注册与临床验证需另走合规路径。")

    chapter(doc, "第二章", "系统架构")
    section(doc, "2.1", "分层结构")
    para(doc, "整体分五层：客户端是浏览器，前端按 features、store、api 三层分开，"
              "传输走 HTTP、WebSocket 与静态托管三条通道，"
              "后端按路由、智能体、鉴权、运维四组组织，数据落在 SQLite 与音轨文件上。")
    para(doc, "下面按层说明各层的职责与边界。")

    para(doc, "架构图里每一层都标了数量：3 个通道、4 组后端能力、13 张表。"
              "数量也是分层是否合理的旁证：某一层的条目突然变多，说明它承担了别的层的职责。")
    para(doc, "本次交付的版本里，客户端只处理浏览器。头显端在项目里单独维护，"
              "通过实时通道与遥测表与后端相接。两端不共享代码，只共享契约。")

    para(doc, "接口层收敛在三十个路径上，按用途分组后每组不超过八个，"
              "review 时容易判断某个改动属于哪一组。")

    para(doc, "从部署角度看，整套系统只有一个进程与一个数据文件。"
              "启动时先建连接、再注册路由、最后挂静态目录。"
              "关闭时先断连接、再退进程。没有外部依赖服务，"
              "也不需要消息队列或缓存中间件。")
    para(doc, "从扩展角度看，最先需要换的通常是数据库。"
              "把 provider 改成 Postgres 并更新连接串即可，"
              "字段类型已按跨库兼容设计，数组与对象统一存 JSON 文本。"
              "其次是模型，换提供商只改环境变量与智能体组内的调用封装。")

    para(doc, "分层之后，一处改动的影响范围可以提前说清。改配色改设计令牌，"
              "改页面逻辑改 features，改取数改 api，改数据形状改 Prisma 模型与序列化，"
              "改模型改智能体组内的一两个文件。这是分层最实际的好处："
              "评审时能判断一次改动会不会波及别处。")
    para(doc, "单体的代价主要在部署粒度上。所有功能一起发版，"
              "无法只重启某一组。好处是排障路径短，日志在一处，"
              "数据库连接只有一个。对机构内部使用的规模，这个取舍是合适的。")
    para(doc, "头显端与 Web 之间只有契约，没有共享代码。契约写在接口文档里，"
              "两端各自实现，任何一端改字段都要同步更新文档与版本号。"
              "这样约束看起来繁琐，但避免了改了一端另一端悄悄坏掉的情况。")

    para(doc, "前端三层的关系是单向的：features 只能调 store 的 action，store 只能调 api，"
              "api 只认 contract 里的接口签名。反向依赖被禁止，"
              "所以换数据源不会波及页面代码，换页面也不会波及接口层。")
    para(doc, "后端四组的分工按请求来源划分：路由组接浏览器请求，"
              "智能体组只被路由组调用，鉴权组在每个请求前执行，"
              "运维组处理健康检查、静态资源与安全响应头。")
    para(doc, "数据层把内容与会话分开存放。内容库是共享的，"
              "只有治疗师与管理员能改。会话按用户隔离，越权读取返回 403 而非 404，"
              "这样前端能区分不存在与无权看。")
    para(doc, "传输层三条通道各管一件事，互不替代。HTTP 不做推送，"
              "WebSocket 不做查询，静态资源不做鉴权。这样切分后，"
              "某一通道出问题时其余功能仍可用，排查也只需看一条链路。")

    para(doc, "按调用方向看一遍：浏览器加载静态资源后，前端用令牌调 /api/v1 取内容与指标。"
              "开始会话时后端创建会话记录并把状态推给 /ws/vr。头显收到状态后切场景、换音轨，"
              "再把遥测写回。四段调用各有独立的失败处理，互不阻塞。")

    para(doc, "分层结构如图2-1所示。")
    fig(doc, "fig-arch.png", "图2-1", "系统架构", 13.4)
    para(doc, "分层的目的不是好看，而是让改动落在局部。换界面只动 features 与设计系统，"
              "换数据源只动 api，换模型只动智能体那一组，"
              "换数据库只改 Prisma 的连接与 provider。每层对外只暴露一两个入口，"
              "层内的实现可以整块替换。")
    para(doc, "两个边界值得说明。第一，头显端不连数据库、不做推理，"
              "只负责渲染与播放，所有放什么、什么时候换都由后端编排后下发，"
              "内容迭代因此不需要重新发头显包。第二，服务端保持单体，"
              "用模块边界而不是进程边界来隔离职责，部署时一个 Node 进程即可，"
              "省掉了服务间调用与注册发现。")
    para(doc, "数据层的 13 张表按用途分成四组：账号与档案、内容库（场景与音轨）、"
              "处方与会话（处方、段落、会话、事件）、数据与设备（按天指标、设备、遥测），"
              "外加智能体的对话与运行记录三张。分组决定了外键与级联规则，"
              "删除会话时事件随之删除，而内容库里的场景不做物理删除。")

    # ══════ 第二章
    para(doc, "一处容易被问到的取舍：为什么前端不直连数据库。"
              "原因是权限判定、字段裁剪与审计都放在服务端做，前端拿到的永远是裁剪后的数据，"
              "改前端绕不过权限。")
    para(doc, "另一处是为什么不用现成的后台框架。现成框架的表格与表单样式固定，"
              "而本项目需要按段落组织处方，用框架反而要对抗它的默认结构。")
    para(doc, "分层的结果是：改一处，影响范围可预期。")
    para(doc, "这份架构图对应的是本次交付的版本；后续接入脑电特征时，"
              "新增的模块会落在后端能力层与数据层之间，其余层次不变。")

    para(doc, "以上是本次交付版本的分层与边界。下一章按模块说明这些层各自对外提供什么。")
    para(doc, "需要说明的是，这份架构只覆盖软件部分；头显端与脑电设备在项目里独立演进，"
              "通过接口与消息契约与本软件相接，不在本章范围内。"
              "下面按模块继续。")

    para(doc, "层的划分与模块的划分是两套视角，下一章按后者展开。")

    chapter(doc, "第三章", "核心功能")
    para(doc, "本软件围绕处方组织功能：先有内容库，再把内容编成处方，"
              "处方在运行时会话中执行，结束后沉淀为指标与记录（如图3-1）。")
    fig(doc, "fig-core-modules.png", "图3-1", "核心功能模块", 14.2)
    para(doc, "十个模块中，编排器与实时会话使用频率最高。前者决定处方的形状，"
              "后者决定处方在当下的表现。其余模块围绕它们提供内容、数据与设备支撑。")

    para(doc, "架构不复杂，也没有引入额外中间件，原因是使用方是机构内部，"
              "并发与数据量都在单机可承受的范围内。把复杂度留在必要的地方，"
              "部署与排障都会简单很多。")

    section(doc, "3.1", "内容库：场景与音轨")
    para(doc, "内容库是处方的原料。场景存的是参数而非美术资源：Unity 侧的寻址键、"
              "主光色温、体积雾浓度、运动速度、环境声、适用人群与建议时长。"
              "头显拿到这些参数后自行渲染，Web 侧不托管二进制，因此换场景不需要传大文件。")
    para(doc, "音轨存的是文件引用与元数据：标题、类型、时长、循环标记、波形采样点，"
              "以及助眠证据等级与出处。波形采样点用于前端绘制，不必下载音频即可预览形态。"
              "这两类内容都带状态字段，草稿状态不对处方开放，下架只用状态标记。")

    para(doc, "音轨按类型分为声音景观、双耳节拍、器乐与白噪声四类，"
              "当前 26 条的分布如图所示：声音景观 15 条、双耳节拍 5 条、器乐 5 条、"
              "白噪声 1 条（如图3-2）。类型决定它适合放在哪一段。"
              "声音景观适合开场建立包裹感，双耳节拍适合中段，器乐适合收尾淡出。")
    para(doc, "四类音轨的用法不同：声音景观用来建立空间感，多放在开场；"
              "双耳节拍靠两耳频差引导，适合中段；器乐用于收束与淡出；"
              "白噪声只建议短时使用，长时间可能干扰睡眠结构。")
    para(doc, "内容库里的类型字段不只用于筛选，也用于编排时的默认配对："
              "选了自然类场景，建议音轨会优先给声音景观；选了室内类，优先给器乐。")

    fig(doc, "fig-bar-kind.png", "图3-2", "26 条音轨的类型分布", 9.0)

    section(doc, "3.2", "编排：把内容排成时间轴")
    para(doc, "编排器把若干段落按顺序串成一条处方。每段的字段是固定的："
              "场景、音轨、时长、淡入淡出、一句说明。时长以分钟计，淡出以秒计，"
              "两者共同决定段与段之间是硬切还是过渡。")
    para(doc, "顺序调整用拖动，参数修改就地编辑，改动先进草稿，保存才落库。"
              "处方还带四项元信息：名称、目标（入睡引导、焦虑缓解、时差调整等）、"
              "来源（人工编排或智能体推荐）与理由。四项都在右栏，便于事后追溯。")

    section(doc, "3.3", "运行时：会话的状态与计时")
    para(doc, "会话是处方的运行时实例，只有四种状态：未开始、运行中、暂停、已完成。"
              "另有准备与过渡两个预留状态，用于表达头显正在加载场景或正在淡出，"
              "当前版本切换是即时的，所以这两个状态尚未启用。")
    para(doc, "计时不用每秒累加。数据库里存两个字段：已累计秒数与本次恢复时刻，"
              "剩余时间由两者推算。暂停时把已用秒数累加进前者、清空后者，"
              "恢复时重新写入时刻。这样刷新页面、断线重连、服务重启都不会把时间算错。")

    section(doc, "3.4", "数据与设备：报告、导出与接入")
    para(doc, "报告按天聚合四项指标：入睡潜伏期、睡眠效率、总睡眠时间与心率变异性。"
              "聚合发生在写入时，读取时直接取按天记录，因此切换区间不需要重算。"
              "导出走 CSV，只含当前筛选条件下的日期与数值，不含内部主键与令牌。")
    para(doc, "设备表记录头显的型号、平台、状态、电量与最后在线时间，"
              "由头显端注册与心跳更新。遥测表按时间记录心率、心率变异性、电量、"
              "帧率与舒适度，当前用于核对链路是否正常，也为后续接入脑电特征预留了结构。")

    # ══════ 第三章
    chapter(doc, "第四章", "软件环境")
    section(doc, "4.1", "客户端")
    para(doc, "客户端为浏览器，不需要安装插件。场景预览使用 WebGL，因此对显卡有要求（见表4-1）。")
    table(doc, "表4-1", "客户端配置要求",
          ["项目", "配置要求", "说明"],
          [
              ["浏览器", "Chrome 100+ / Edge 100+ / Safari 15+", "需支持 WebGL 2 与 ES2020"],
              ["显卡", "集成显卡可用，独立显卡更流畅", "三维预览依赖 GPU"],
              ["内存", "4GB 以上", "同时开多个预览建议 8GB"],
              ["屏幕", "1366×768 及以上", "界面按 16:9 布局，最小宽度 1024"],
              ["网络", "可访问服务端的局域网或公网地址", "音轨试听需下载数 MB 音频"],
          ], [2.4, 7.4, 6.8])

    section(doc, "4.2", "服务端")
    para(doc, "服务端负责接口、会话状态机、实时通道与前端静态托管，"
              "可部署在普通电脑或云主机（见表4-2）。")
    table(doc, "表4-2", "服务端配置要求",
          ["项目", "配置要求", "说明"],
          [
              ["处理器", "2 核及以上", "构建前端时更吃 CPU"],
              ["内存", "2GB 以上", "构建阶段建议 4GB"],
              ["磁盘", "10GB 可用空间", "含依赖、数据库与合成音轨（约 15MB）"],
              ["系统", "Linux 或 Windows", "需可长期通电并对外提供端口"],
          ], [2.4, 7.4, 6.8])

    section(doc, "4.3", "开发环境")
    table(doc, "表4-3", "开发环境",
          ["项目", "配置"],
          [
              ["开发设备", "笔记本，i9-14900HX / 16GB / 512GB SSD"],
              ["操作系统", "Windows 11 64 位"],
              ["运行时", "Node.js 20 及以上，npm 10"],
              ["构建工具", "Vite 5.4、TypeScript 5.6"],
              ["版本管理", "Git；前后端同仓，server 为独立子包"],
          ], [3.0, 13.6])

    section(doc, "4.4", "软件依赖")
    para(doc, "前端生产依赖 6 个，界面、图表与图标均为自研，未引入组件库与图表库（见表4-4）。")
    table(doc, "表4-4", "主要依赖",
          ["组件", "版本", "用途"],
          [
              ["React / React DOM", "18.3", "前端视图层"],
              ["React Router", "6.26", "前端路由"],
              ["zustand", "4.5", "状态容器，含会话状态机与编排草稿"],
              ["three / gaussian-splats-3d", "0.187 / 0.4.7", "三维场景与泼溅预览"],
              ["Fastify", "4.28", "后端接口框架"],
              ["Prisma", "5.22", "数据访问层"],
              ["SQLite", "随 Prisma 内置", "本地数据存储，可切 Postgres"],
              ["jsonwebtoken", "9.0", "令牌签发与校验"],
          ], [5.4, 5.0, 6.2])

    section(doc, "4.5", "配置项")
    para(doc, "服务端配置通过环境变量读取，常用项如下（见表4-5）。"
              "本地开发放在 server/.env，生产环境应改为系统环境变量。")
    table(doc, "表4-5", "服务端配置项",
          ["配置项", "默认值", "说明"],
          [
              ["DATABASE_URL", "file:./dev.db", "数据库连接；切 Postgres 时改这里"],
              ["PORT / HOST", "8787 / 127.0.0.1", "监听端口与地址；供他人访问需改 HOST"],
              ["NODE_ENV", "development", "生产设为 production"],
              ["CORS_ORIGINS", "本地地址", "允许的跨域来源，单端口部署基本不用改"],
              ["JWT_TTL_SECONDS", "按示例值", "登录令牌有效期"],
              ["AUTH_RATE_WINDOW_MS", "按示例值", "登录与注册限流的时间窗口"],
              ["AUTH_LOGIN_LIMIT / REGISTER_LIMIT", "按示例值", "窗口内允许的登录与注册次数"],
              ["LLM_PROVIDER", "规则引擎", "智能体提供者，接真实模型时改这里"],
              ["LLM_BASE_URL / LLM_MODEL", "按示例值", "模型接口地址与模型名"],
              ["LLM_API_KEY", "空", "模型密钥；不填则只用规则引擎"],
              ["LLM_MAX_TOKENS / TIMEOUT_MS", "按示例值", "单次生成上限与超时"],
              ["MOCK_LATENCY_MS", "0", "模拟网络延迟，用于演示"],
          ], [6.2, 3.4, 7.2])
    para(doc, "前端只有一个配置项 VITE_API_BASE，指向接口根地址。开发模式下由 Vite 代理"
              "/api 与 /media 到后端，通常留空即可。脱离后端单独跑前端时把 VITE_API_MODE "
              "改成 mock，页面代码不用动。")

    # ══════ 第四章
    chapter(doc, "第五章", "网络环境")
    para(doc, "本软件对网络的要求集中在三处：浏览器访问服务端、接口调用、实时通道。")
    para(doc, "第一，端口。开发模式下前端运行在 5183，后端在 8787，"
              "前端通过 Vite 代理把 /api 与 /media 转到后端。"
              "生产部署只开一个端口 8787，后端同时托管前端构建产物，"
              "浏览器只访问一个地址，不需要跨域配置。")
    para(doc, "第二，接口。业务接口统一在 /api/v1 下，采用 HTTP，登录后以请求头携带令牌。"
              "令牌有效期按配置的秒数计算，过期返回未授权，前端跳回登录页。")
    para(doc, "第三，实时通道。WebSocket 路径为 /ws/vr，用于把会话状态与场景切换下发给头显端。"
              "断线后客户端按退避间隔重连，重连成功后重新同步当前会话。")
    para(doc, "访问范围方面，服务端默认只监听 127.0.0.1，其它设备无法访问。"
              "要让局域网内设备使用，执行 serve:lan 脚本改为监听所有网卡，"
              "脚本会打印可用地址并检查防火墙状态。"
              "若网络存在客户端隔离（同一 Wi-Fi 下设备互相不可见），局域网地址无法使用，"
              "此时可用隧道临时暴露到公网。隧道地址是临时的、公开的，演示结束后应关闭。")
    para(doc, "带宽方面，页面首屏与接口响应为百 KB 量级。音轨首次试听需下载数 MB，之后走浏览器缓存。"
              "三维预览在首次进入场景时加载资源，之后复用缓存。")

    para(doc, "三条通道的分工如下（见表5-1）：HTTP 负责读写、WebSocket 负责推送、"
              "静态托管负责把页面与音轨送到浏览器。")
    table(doc, "表5-1", "网络通道",
          ["通道", "地址", "用途", "失败时的表现"],
          [
              ["HTTP", "/api/v1", "读写业务数据，请求头带令牌", "返回错误码，界面顶部提示"],
              ["WebSocket", "/ws/vr", "下发会话状态与场景切换", "退避重连，重连后重新同步"],
              ["静态托管", "/ 与 /media", "页面、脚本、音轨、图片", "页面打不开或音频不播放"],
          ], [2.6, 3.4, 6.0, 4.8])

    # ══════ 第五章
    chapter(doc, "第六章", "安装部署流程")
    section(doc, "6.1", "开发模式")
    para(doc, "开发模式适合本地调试，前后端热更新。步骤见下：")
    para(doc, "（1）根目录执行 npm install 安装前端依赖。")
    para(doc, "（2）进入 server 目录执行 npm install 安装后端依赖。")
    para(doc, "（3）执行 npm run db:init：建表、灌演示数据、合成音轨。")
    para(doc, "（4）回根目录执行 npm run dev:all，同时拉起 5183 与 8787。")
    para(doc, "（5）浏览器打开前端地址，用演示账号登录。")

    section(doc, "6.2", "生产部署")
    para(doc, "生产部署为单端口，步骤比开发模式少：")
    para(doc, "（1）根目录执行 npm run build，产出 dist 目录，构建前会做类型检查。")
    para(doc, "（2）进入 server 执行 npm start，后端自动托管 dist。")
    para(doc, "（3）访问 http://<地址>:8787，前端与接口同源。")
    para(doc, "（4）需要其它设备访问时执行 npm run serve:lan。")
    para(doc, "（5）上线前把令牌密钥与数据库连接改为环境变量，不使用示例值。")

    section(doc, "6.3", "部署自检")
    para(doc, "部署完成后按顺序核对，前三条不通过不必继续：")
    para(doc, "（1）打开根地址能看到登录页，说明静态托管正常。")
    para(doc, "（2）访问 /api/v1/scenes 返回 JSON 数组，说明接口与数据库连通。")
    para(doc, "（3）用演示账号登录并进入概览，说明鉴权链路正常。")
    para(doc, "（4）在 server 目录执行 npm run smoke，97 项检查应全部通过。")
    para(doc, "（5）设备页能看到设备列表，说明种子数据已写入。")

    section(doc, "6.4", "数据与备份")
    para(doc, "本地开发使用 SQLite 单文件，位于 server/prisma 目录。备份时停写或选低峰，"
              "连同 -wal 与 -shm 文件一并复制即可。切换到 Postgres 时改 provider 与连接串，"
              "字段类型已按跨库兼容设计，业务代码不需要改动。")

    section(doc, "6.5", "常用命令")
    para(doc, "根目录与 server 目录的脚本分工明确（见表6-1），日常只需要其中几条。")
    table(doc, "表6-1", "常用命令",
          ["目录", "命令", "用途"],
          [
              ["根目录", "npm run dev", "只跑前端，5183"],
              ["根目录", "npm run dev:all", "同时跑前端与后端"],
              ["根目录", "npm run build", "类型检查并产出 dist"],
              ["根目录", "npm run serve:lan", "监听所有网卡，供局域网访问"],
              ["server", "npm run db:init", "建表、灌数据、合成音轨"],
              ["server", "npm start", "启动服务并托管 dist"],
              ["server", "npm run smoke", "97 项端到端检查"],
              ["server", "npm run audio:generate", "重新合成音轨"],
          ], [2.6, 6.0, 8.2])
    para(doc, "日常只用三条：dev:all 起服务、smoke 做自检、serve:lan 让别的设备访问。"
              "其余几条在换数据库、重生成音轨或排查数据时才会用到。"
              "脚本都在 package.json 里登记，不写进文档也不影响执行，但列出来便于值班时对照。")

    # ══════ 第六章
    page_break(doc)
    chapter(doc, "第七章", "软件界面介绍")
    para(doc, "本章按左侧栏顺序说明各页面的内容与操作方式。截图取自线上环境，"
              "登录账号为治疗师，页面中的数据为演示数据。")

    section(doc, "7.1", "登录页")
    para(doc, "登录失败时不区分账号不存在与口令错误，统一提示凭证不正确。"
              "这样处理是为了不向外泄露哪些邮箱已注册。")

    para(doc, "页面在窄屏下会把两侧留白收掉，表单宽度固定，不做响应式重排，"
              "因为登录只有一个动作，重排反而让位置变得不可预期。")

    para(doc, "登录页不显示任何业务数据，也不做预热请求。"
              "这样在粗心的场景下（共用电脑、未退出即离开）不会把上一位使用者的信息留在屏幕上。")
    para(doc, "表单校验在提交前做一次：邮箱需含 @，口令不得为空，两项都满足才发请求。"
              "服务端仍会再校验一次，前端这层只是为了不让明显无效的请求打到后端。")
    para(doc, "登录成功后默认进入概览，不记忆上次停留的页面。"
              "这样处理是因为治疗师与来访者的首页不同，统一落点比记住上次更省事。")

    para(doc, "登录页不提供找回口令的入口，口令由管理员重置。"
              "机构场景下的账号数量有限，重置成本低。自助找回需要短信或邮件通道，"
              "会多一层外部依赖。")

    para(doc, "登录页只有邮箱、口令两个输入框和一个登录按钮，下方是版本号与角色提示（如图7-1）。"
              "登录成功后签发令牌，令牌存在浏览器本地，刷新页面不会掉登录态。")
    shot(doc, "login.png", "图7-1", "登录页")
    para(doc, "口令错误时在按钮上方给出提示，不跳转页面。连续多次失败会触发限流，提示稍后再试。"
              "未登录访问任意内部页面都会被转回本页。")

    para(doc, "页面在登录前不加载业务数据，也不显示任何来访者信息，"
              "这一点在机构共用电脑的场景下有必要：未登录者看不到上一会话残留的内容。")

    para(doc, "登录页不设外部注册与第三方登录入口，账号由治疗师或管理员开设。"
              "这一点与机构内的使用场景有关：账号数量有限，权限需要统一管理。"
              "页面右下角的版本号便于确认当前部署的是哪个构建。")

    para(doc, "登录页的版本号（当前 v0.2.0）标注在左下角，用于确认部署的是哪个构建。"
              "角色标签在登录后显示于左下角账号旁，治疗师与来访者的界面差异主要在那里："
              "治疗师多出访客切换与内容库的写权限，来访者只有只读的本人数据。")
    para(doc, "页面没有外部注册入口，也没有第三方登录。账号由治疗师或管理员开设，"
              "这样机构内的账号数量与权限范围是可控的。")

    page_break(doc)
    section(doc, "7.2", "概览")
    para(doc, "设备状态卡在右下角，显示在线台数与最近一次心跳时间。")

    para(doc, "四张卡的数值都来自按天聚合表，同一天多次会话先汇总再显示，所以卡片不会跳来跳去。")

    para(doc, "指标卡与趋势图之间有联动：点某张卡把对应指标设为趋势图主序列，再点取消。"
              "快捷入口三项分别是告诉智能体状态、浏览场景、检查头显接入，对应三条常用路径。")
    para(doc, "最近会话列表按开始时间倒序，最多显示六条，右侧「全部记录」进入完整列表。"
              "状态有三种：已完成、已中止、进行中。进行中的会话同时会出现在实时页。")

    para(doc, "概览是登录后的首页。顶部四张指标卡分别是本周会话、入睡潜伏期、睡眠效率与"
              "头显设备在线数。中部是近 14 天的入睡潜伏期趋势。"
              "右侧是当前处方与快捷入口，底部是最近会话列表与设备状态（如图7-2）。")
    shot(doc, "dashboard.png", "图7-2", "概览")
    para(doc, "指标卡上的数字带对比说明，例如 21 分钟、较近 7 日均值低 16%，便于判断变化方向。"
              "最近会话列表给出每次会话的方案名、场景与音轨、时长、潜伏期与状态"
              "（已完成、已中止）。右侧当前处方的「立即开始」可直接进入会话。")
    para(doc, "治疗师可在右上角切换查看的来访者，指标与列表随切换重算。"
              "来访者账号看不到该下拉框。")

    para(doc, "界面结构上，左侧栏按工作台、内容库、运行、数据与接入四组分区，"
              "条目固定为十项。顶栏左侧是当前页面的路径（如 Somna / 概览），"
              "右侧是来访者切换、设备在线数与账号入口。分组的作用是让常用页面在前、"
              "配置类页面在后，减少寻找成本。")
    para(doc, "四张指标卡的分工：本周会话统计已结束的会话条数。入睡潜伏期取区间均值。"
              "睡眠效率取区间均值并给出与上周的差值。头显设备显示在线数与登记总数，"
              "例如 1/3 表示三台登记设备中有一台在线。")
    para(doc, "最近会话列表每行可点，进入该次会话的事件流，查看开始、切换、暂停与结束的时间点。"
              "状态列的中止表示会话在走完所有段落之前结束，这类记录不计入效果对比。")

    para(doc, "趋势图的横轴是日期区间，纵轴是分钟。曲线下行表示入睡潜伏期缩短，是好的方向。"
              "图右上角的状态标签（趋势向好）由区间首尾对比得出，不参与计算，只作提示。")

    para(doc, "顶栏右侧三个元素：访客切换下拉（显示周航（10 次）这类摘要）、"
              "设备在线数（1 台设备在线）、账号头像。左下角是账号与角色标签、"
              "退出登录入口、版本号。左侧栏按工作台、内容库、运行、数据与接入分组，"
              "共十个条目，当前所在页高亮。")
    para(doc, "指标卡下方的对比文字由后端按区间算出，例如-16% 近 7 日均值"
              "表示当前值比近七天均值低 16%。百分比为负是好事（潜伏期越短越好），"
              "界面用箭头方向区分，避免误读。")

    page_break(doc)
    section(doc, "7.3", "智能体")
    para(doc, "推荐里的段落时长以分钟为单位、淡出以秒为单位，与编排器的字段一致，"
              "应用后不需要再换算一遍。")

    para(doc, "对话区底部有三条预设提问（入睡困难、夜间易醒、白天困倦），"
              "点一下填入输入框，可直接改字再发。这几条是给不熟悉怎么描述的使用者准备的。")
    para(doc, "右侧推荐面板与对话区同步滚动，切换历史对话时右侧一并换掉，"
              "不会出现左边是新对话、右边是旧推荐的错位。")

    para(doc, "输入框支持多行，回车发送，Shift 加回车换行。"
              "发送后按钮变为发送中，避免重复提交。返回失败时保留已输入内容，可直接重发。")
    para(doc, "推荐的置信度低于阈值时，卡片上方出现一行提示，"
              "说明该结果建议人工复核。阈值写在服务端，界面上不显示具体数值。")

    para(doc, "对话记录保存在库里，按更新时间排序，可以回看历史会话。"
              "同一条对话里可以连续追问，上下文由服务端拼装，不需要手工粘贴之前的结论。"
              "对话与处方是两条记录：对话留痕，处方落库，后者才参与运行。")
    para(doc, "命中风险表述时，返回内容只保留安全提示，推荐为空，"
              "「应用到编排器」按钮置灰。此时应改由人工编排，或先与来访者确认情况。")

    para(doc, "智能体页把自然语言描述转成结构化处方。左侧是对话记录，"
              "右侧是推理轨迹与推荐结果（如图7-3）。")
    shot(doc, "agent.png", "图7-3", "智能体")
    para(doc, "输入一句状态描述后，返回内容分三部分：一句结论、一条推荐（标题、目标、总时长、"
              "段落数组、理由、置信度）、一段推理轨迹。点「应用到编排器」把推荐写进编排草稿，"
              "也可以在编排器里逐段修改后再保存。")
    para(doc, "当描述里出现高风险表述时，回答会先给出安全提示，推荐可能为空。"
              "此时应改由人工编排，不直接开播。")

    para(doc, "推荐里的段落与编排器的段落是同一套结构，因此应用之后不需要二次转换。"
              "总时长、段落数、目标三项在应用时一并写入处方元信息。"
              "推理轨迹保留在会话记录中，事后可以回看当时依据。")

    para(doc, "对话区支持多轮追问。例如在已有一条推荐的情况下追问再短一点，"
              "智能体会基于前一轮的处方做增量调整，而不是从头推荐。"
              "推理轨迹默认折叠，展开后按步骤列出判断依据，包括参考了哪项指标、"
              "为什么选这个场景。置信度以 0 到 1 的数值给出，偏低时界面提示建议人工调整。")

    para(doc, "输入框在上、对话在下。发送后先返回一句结论，再展开推荐段落，"
              "最后是推理轨迹（默认折叠）。轨迹里逐条写明参考了哪项指标、"
              "为什么把某段排在前、为什么给出这个置信度。")
    para(doc, "推荐结果不直接开播，必须经过一次人工确认。点「应用到编排器」后跳到编排页，"
              "段落已填好，仍可逐段改时长与淡出。这个设计是刻意的："
              "智能体给建议，治疗师承担决定。")

    page_break(doc)
    section(doc, "7.4", "VR 场景库")
    para(doc, "详情里的参数是只读展示，修改要进编辑态，避免浏览时误改。")

    para(doc, "场景卡片按更新时间排序，新建的排在最前。")

    para(doc, "搜索框匹配名称与标签两个字段，不区分大小写。")

    para(doc, "场景详情是右侧抽屉，不跳页，浏览列表时不会丢位置。"
              "抽屉里的「建议音轨」按适用人群与色温给出候选，点其中一条可直接替换配对音轨。")
    para(doc, "新建场景时寻址键必须与头显端资源名一致，填错会导致头显加载不到场景，"
              "该字段格式不合法时界面以红色提示。")

    para(doc, "场景库以卡片网格展示可用场景，当前为 8 个，可按自然、宇宙、室内、抽象筛选，"
              "也可用搜索框按名称或标签查找（如图7-4）。")
    shot(doc, "scene-detail.png", "图7-4", "VR 场景库与场景详情")
    para(doc, "每张卡片显示场景名、一句描述、主光色温、体积雾与运动速度，"
              "右上角是状态标签（已就绪、草稿、待补全景）。"
              "点卡片在右侧展开详情：Unity Key、色温、雾浓度、运动速度、环境声、适用人群，"
              "以及建议搭配的音轨列表。")
    para(doc, "卡片右下角的三个数字依次是色温、体积雾与运动速度，与详情里的字段对应。")
    para(doc, "这四项参数与头显端的渲染参数一一对应，在 Web 侧修改后头显按新参数渲染。"
              "下架场景用状态标记，不做物理删除，避免历史会话引用失效。")

    para(doc, "场景的缩略图来自环视图的首帧。若环视图未导入，卡片显示渐变占位并标为待补全景，"
              "此时仍可作为参数预设使用，只是无法在浏览器内预览。")

    para(doc, "状态标签用于区分可用程度：已就绪表示参数与素材齐全，可直接用于处方。"
              "草稿表示参数待补。待补全景表示场景的环视图尚未导入，只能用于预览。"
              "新建场景时先落为草稿，补齐参数后再改为已就绪。")
    para(doc, "当前 8 个场景分别是星空穹顶、极光冰湖、森林晨雾、海岸夜潮、竹林深处、"
              "篝火营地、雨夜书房与雪原静室，覆盖宇宙、自然与室内三类。"
              "以星空穹顶为例，其色温 2200K、体积雾 0.60、运动速度 0.08，"
              "适用于入睡困难与焦虑缓解，建议搭配低频音景。")

    para(doc, "筛选条在标题下方，类别按钮为全部、自然、宇宙、室内、抽象，"
              "右侧是搜索框，可按名称或标签匹配。卡片每行三张，"
              "上限取决于窗口宽度。窗口缩到 1024 时降到两列。")
    para(doc, "右上角「新建场景」进入草稿编辑：填名称、类别、寻址键、色温、雾浓度、"
              "运动速度、环境声与适用人群，保存后状态为草稿，补齐环视图再改为已就绪。"
              "卡片右上角的状态标签就是这一字段的显示值。")

    page_break(doc)
    section(doc, "7.5", "音乐与音景")
    para(doc, "证据等级在同一页面内可排序，按等级从高到低看，便于先挑有依据的素材。")
    para(doc, "音频文件由服务端托管在 /media 下，浏览器缓存命中后不再重复下载，"
              "同一会话内切换音轨的延迟主要来自解码而不是网络。")

    para(doc, "列表默认按类型分组显示，切换筛选后分组顺序保持不变，"
              "避免每次筛选都要重新适应排列。")
    para(doc, "试听与处方播放用的是同一个播放器内核，"
              "区别只在于试听固定播前十几秒，且不写入事件流。")

    para(doc, "波形缩略图取自入库时计算的采样点，不随播放变化。"
              "播放时只有进度条移动，避免每帧重绘整条波形。")
    para(doc, "证据等级的说明文字在详情里展开，包含一句话结论与出处链接，"
              "内容库维护时按此填写，界面不做二次加工。")

    para(doc, "列表顶部可按类型与证据等级两个维度筛选，条件叠加生效。"
              "试听按钮与卡片分开，点卡片只展开详情，不会误触播放。")
    para(doc, "音轨时长只作参考：一条 8 分钟的循环素材放进 25 分钟的段落里会循环播放，"
              "处方里的时长才是实际播放长度，界面上把两者分开显示。")

    para(doc, "音景库列出全部音轨，当前 26 条（如图7-5）。每条显示标题、类型、时长，"
              "以及一条助眠证据等级。")
    shot(doc, "audio.png", "图7-5", "音乐与音景")
    para(doc, "证据等级分五档：强、中等、有限、不足、需谨慎。等级是内容库字段，不是界面装饰。"
              "等级偏低的音轨在编排长时段时会被提示。音轨由代码合成，为循环素材，"
              "处方里的实际时长由编排决定。")
    para(doc, "点播放可试听，波形随进度高亮。点「加入处方」把该音轨与当前场景配成一段。")

    para(doc, "证据等级的依据与出处写在内容库里，界面只显示等级与一句话说明。"
              "这样安排的原因是：等级会随研究进展调整，出处需要可追溯，"
              "而界面上的文字越短越不容易过期。")
    para(doc, "音轨为代码合成的循环素材，没有版权归属问题，也不依赖外网素材库。"
              "合成参数保存在脚本里，需要时重跑即可得到相同文件。")

    para(doc, "音轨按类型分为自然声、器乐、噪声与引导音，时长从数分钟到整夜不等。"
              "波形图给出响度随时间的变化，用于判断某条音轨是否适合长时间循环。"
              "证据等级与音轨名称一并显示，避免只看标题凭印象选择。")


    para(doc, "每条音轨的卡片显示标题、类型标签、时长与证据等级，"
              "下方是波形缩略图。点卡片展开详情，可以试听并按「加入处方」配段。"
              "试听只播十几秒的片段，不占满整段时长，避免误以为处方就播这么长。")
    para(doc, "证据等级为需谨慎的音轨在列表里单独着色，"
              "编排时若把它放进超过十分钟的段落，界面会给出提示但不阻断。"
              "这样处理是因为有些素材短时有效、长时反而干扰，限制应交给治疗师判断。")

    page_break(doc)
    section(doc, "7.6", "会话编排")
    para(doc, "拖动排序只在本页生效，保存后才写库。")

    para(doc, "段落的删除只能逐段进行，不提供清空全部，避免误操作丢掉整条处方。")

    para(doc, "保存前若存在未填场景或音轨的段落，界面定位到该段并提示，不允许带空缺保存。"
              "只有这一项会阻断保存，其余字段都允许留空。")
    para(doc, "开始会话用的是当前草稿，不是上次保存的版本。这一点写在界面文案里，"
              "避免改了没存就开播的误会：开播用的正是你看到的这一版。")

    para(doc, "编排器分左右两栏。左栏是时间轴，按顺序列出每一段。"
              "右栏是处方信息与快速插入（如图7-6）。")
    shot(doc, "composer.png", "图7-6", "会话编排")
    para(doc, "时间轴每段可设置场景、音轨、时长（分钟）、切换淡入淡出（秒）与一句说明。"
              "示例处方分三段：雨夜书房 15 分钟、淡入淡出 8 秒。星空穹顶 25 分钟、12 秒。"
              "森林晨雾 10 分钟、20 秒，合计 50 分钟。顶部进度条按段落时长比例着色。")
    para(doc, "右栏显示处方名称、目标（入睡引导、焦虑缓解等）、总时长与段落数，"
              "并保留一段理由说明。改动即时进草稿，只有点「保存」才写库。"
              "点「开始会话」进入实时页面。")
    para(doc, "编排上有两条经验参数写在界面提示里：单段建议 5 到 12 分钟，"
              "淡出建议 8 到 15 秒。淡出设为 0 会造成场景突变，与放松目标相反。")

    para(doc, "右栏的「快速插入」可以跳过挑选步骤，把常用场景与音轨直接追加成一段。"
              "「换个思路」会请智能体按当前状态重排现有段落，生成结果可替换时间轴。"
              "两者都不改变已保存的处方，除非再次点保存。")
    para(doc, "时间轴的编辑动作有三类：改参数（就地编辑）、改顺序（拖动段落）、"
              "增删段落（追加与删除按钮）。三类动作都只改草稿，刷新页面会回到上次保存的状态，"
              "这一点在界面提示里写明。")
    para(doc, "处方一旦被会话引用，就不建议再删除。界面允许删除，但已开始的会话会保留"
              "当时的处方名称与段落快照，报告里仍能对上。")

    para(doc, "段落编号与进度条颜色一一对应，便于在时间轴与进度条之间定位。"
              "段落说明是写给治疗师看的，例如建立安全感淡出，避免惊醒，"
              "不影响运行时行为。")

    para(doc, "时间轴顶部有一条进度带，按各段时长比例分割并用不同颜色区分，"
              "段落编号与右侧参数面板一一对应。拖动段落左侧的把手可以调整顺序，"
              "顺序变化后总时长不变，只是各段先后不同。")
    para(doc, "右栏的快速插入把常用场景与音轨直接追加成一段，省去两次挑选。"
              "「换个思路」把当前草稿交给智能体按最新状态重排，生成结果替换时间轴，"
              "但不会自动保存。两者都是草稿级操作，刷新即回到上次保存的状态。")

    page_break(doc)
    section(doc, "7.7", "实时会话")
    para(doc, "结束后不给评分，也不自动生成结论，只保留事件与指标。")

    para(doc, "倒计时按秒刷新，取服务端时间而不是浏览器时间，避免本机时钟偏差。")

    para(doc, "手动切换时若目标段落已在处方中，界面把当前段指针移到该段并继续倒计时。"
              "若只是换场景而不换段，则只更新场景与音轨，段落时长不变。")
    para(doc, "事件流保留本次会话的全部事件，会话结束后随会话一同归档。")

    para(doc, "暂停与继续共用一个按钮，文字随状态切换。结束后按钮消失，"
              "页面转为已结束摘要，显示本次总时长、段落数与平均心率。")
    para(doc, "头显未连接时，切换仍会写入事件流，但事件旁标注待下发。"
              "设备上线后按最新状态同步一次，不补发中间过程。")

    para(doc, "实时会话页是运行时的操作台。会话未开始时显示空态，"
              "提示当前就绪的处方与「开始会话」按钮（如图7-7）。")
    shot(doc, "live.png", "图7-7", "实时会话（待开始状态）")
    para(doc, "开始后页面显示当前段落、剩余时间、当前场景与音轨。可手动切换场景或音轨，"
              "切换通过实时通道下发到头显端。暂停时计时停止，继续后从暂停点接着走。"
              "结束后进入已完成状态，并写入一条会话记录。")
    para(doc, "计时不使用每秒累加，而是记累计秒数与恢复时刻，暂停时把已用秒数累加。"
              "这样刷新页面或断线重连后，剩余时间仍然准确。")

    para(doc, "会话进行中，页面顶部显示当前段落序号、剩余时间与总时长。"
              "场景与音轨卡片随段落推进自动更新。切换时若头显未连接，"
              "操作仍会记录到事件流，待设备上线后按最新状态同步。")
    para(doc, "会话状态只有四种：未开始、运行中、暂停、已完成。"
              "迁移规则写在一个独立模块里，非法迁移会被拒绝并返回原因，前端据此提示。"
              "这样处理的好处是状态判断只有一处，不会出现前后端理解不一致的情况。")

    para(doc, "暂停与结束都需要二次确认，确认框写明影响范围，避免误触导致会话中断。"
              "结束后本次会话进入已完成状态，可在概览的最近会话列表与报告中查到。")

    para(doc, "空态文案分两行：第一行说明当前没有运行中的会话，"
              "第二行提示已就绪的处方名称（如「已就绪：夜间放松 A · 三段式降频」）。"
              "按钮有两个：「去编排」跳到编排器，「开始 50 分钟会话」直接起会话，"
              "按钮上的时长取自当前处方的总时长。")
    para(doc, "运行后的布局分三块：顶部会话摘要（处方名、当前段、剩余时间）、"
              "中部当前场景与音轨卡片、右侧事件流。事件流按时间倒序，"
              "记录开始、切段、切换、暂停、继续与结束，每条带时间戳与一句话说明。")

    page_break(doc)
    section(doc, "7.8", "数据报告")
    para(doc, "四项指标各自独立，不做加权合成分。")

    para(doc, "逐日明细默认显示最近十天，区间切到 30 天时表内可滚动，不再追加页面。")
    para(doc, "主观评分与四项客观指标分列，不做加权合成分。")

    para(doc, "趋势图的纵轴按区间自动取范围，不从零起，便于看清变化。轴上标注单位与方向说明。")

    para(doc, "导出的 CSV 带列名与 UTF-8 BOM，Excel 可直接打开，"
              "文件名里带筛选区间，便于归档时区分批次。")
    para(doc, "会话复盘按方案名归并，同一方案多次会话取均值，条形长度表示平均入睡潜伏期。"
              "样本少于三次的方案标注样本少，提醒不要据此下结论。")

    para(doc, "报告页把睡眠指标做成可读的形式。顶部四张卡是平均入睡潜伏期、睡眠效率、"
              "平均总睡眠时长与晨起主观评分。中部三张趋势图分别是 SOL、SE 与 HRV。"
              "下方是逐日明细表与会话复盘（如图7-8）。")
    shot(doc, "metrics.png", "图7-8", "数据报告")
    para(doc, "指标口径采用睡眠医学常用定义：SOL 为入睡潜伏期（分钟，越低越好），"
              "SE 为睡眠效率（实际睡眠时间占卧床时间的比例），TST 为总睡眠时间，"
              "HRV 取 RMSSD（毫秒）。页面可按 7 天、14 天、30 天切换区间，"
              "逐日明细列出日期、四项数值与主观评分。")
    para(doc, "右侧会话复盘按方案名对比每次会话后的入睡潜伏期，"
              "条形越长表示潜伏期越短，用于判断哪条方案对当前来访者更合适。")

    para(doc, "区间切换会同时影响四张指标卡、三张趋势图与逐日明细，三者口径一致。"
              "卡上的百分比是区间内首尾变化，不是与目标值的差距。"
              "晨起主观评分为 1 到 5 分，与量表分（ISI、PSQI）分开记录。")
    para(doc, "报告页不做预测，也不给结论性文字。它只把四类指标按时间排开，"
              "由治疗师结合主诉判断。这一取舍是为了避免软件越界给出医疗建议。")
    para(doc, "导出的 CSV 只包含当前筛选条件下的日期、四项数值与主观评分，"
              "不含口令、令牌与内部主键，便于交给同行复核或存档。")

    para(doc, "会话复盘只统计已完成的会话，已中止的会话单独标记，不计入效果对比。"
              "这一取舍是为了避免把中途停止的会话误读为效果差。")

    para(doc, "区间切换按钮在右上角：近 7 天、近 14 天、近 30 天，"
              "默认停在 14 天。切换后四张卡、三张趋势图与逐日明细同时刷新，"
              "口径一致。右侧「生成报告」把当前筛选导出为 CSV。")
    para(doc, "逐日明细六列：日期、SOL、效率、TST、HRV、主观评分。"
              "主观评分显示为4/5形式，点击某一行会在趋势图上定位到该日，"
              "便于对照当天是否有会话记录。")

    page_break(doc)
    section(doc, "7.9", "设备接入")
    para(doc, "设备列表不提供排序与筛选，数量通常在十台以内，全部列出即可。")

    para(doc, "在线状态由最近一次心跳时间推算，服务端不主动探测设备，"
              "避免对头显发起额外请求。")
    para(doc, "头显版本号随心跳上报，版本过低时列表里会提示，"
              "便于在会话开始前先升级，而不是中途发现协议不匹配。")

    para(doc, "列表按最后在线时间排序，在线的排在前面。")
    para(doc, "接入说明里的示例消息可直接复制到调试工具里改，"
              "字段名与后端序列化后的名字一致，不需要再对照文档翻译一遍。")

    para(doc, "设备状态分为在线、离线两种，没有中间态。心跳间隔写在契约里，"
              "超过三倍间隔未上报即判为离线。")
    para(doc, "遥测记录按时间倒序显示最近若干条，可按设备筛选。"
              "这些数据用于核对链路，不参与报告的四项指标。")

    para(doc, "接入契约给出三类消息的字段与取值：会话状态含段落序号与剩余秒数，"
              "场景切换含目标场景键、音轨键与淡出秒数，遥测上报含心率、心率变异性、"
              "电量、帧率与舒适度。头显端按此实现即可对接。")
    para(doc, "设备不提供手动删除入口，下线用状态字段表达。"
              "历史会话与遥测仍引用设备编号，物理删除会让记录失去归属。")

    para(doc, "设备页管理头显注册与联调。列表显示设备名称、型号、平台、状态、电量与"
              "最后在线时间。页面同时给出接入契约，包含实时通道地址、"
              "消息类型（会话状态、场景切换、遥测上报）与字段含义（如图7-9）。")
    shot(doc, "devices.png", "图7-9", "设备接入")
    para(doc, "设备由头显端携带型号与版本首次注册，之后按心跳更新状态与电量。"
              "头显离线时列表显示最后在线时间，便于判断是断电还是断网。")

    para(doc, "设备列表当前显示 1 台在线、共 3 台注册，在线数同步显示在顶栏。"
              "设备名称由头显端自行上报，机构部署时建议按房间或床位命名，"
              "便于在会话开始前确认使用的是哪一台。")
    para(doc, "接入契约里写明三类消息：会话状态（当前段落、剩余时间）、"
              "场景切换（目标场景与音轨、淡出秒数）、遥测上报（心率、电量、帧率、舒适度）。"
              "头显端按契约实现即可对接，不需要读 Web 端代码。")

    para(doc, "遥测记录按时间列出心率、心率变异性、电量、帧率与舒适度。"
              "这些字段当前用于观察设备与服务端链路是否正常，"
              "后续接入脑电特征时，记录结构可直接沿用。")

    para(doc, "设备列表四列：名称、型号与平台、状态与电量、最后在线时间。"
              "当前环境显示 1 台在线（PCVR · 实验室）、2 台离线。"
              "下面是对接说明：实时通道地址、三类消息的字段、"
              "以及遥测上报的频率约定。")
    para(doc, "头显离线时状态列显示灰色，最后在线时间保留，"
              "便于区分断电与网络掉线：断电时时间会停在某个整点附近，"
              "掉线则往往停在会话进行中的时间点。")

    page_break(doc)
    section(doc, "7.10", "设置")
    para(doc, "偏好项保存后立即生效于新建处方，不需要重启或刷新页面。")

    para(doc, "设置页没有账号管理入口，账号增删与角色变更由管理员在后台完成。"
              "治疗师只能改本人档案与默认偏好，改动只影响后续新建的处方。")
    para(doc, "运行环境一栏显示版本号、接口地址与数据库类型，"
              "排查问题时先看这一栏，可省掉猜测部署环境的步骤。")

    para(doc, "设置页分两块：用户档案与默认偏好（如图7-10）。档案含年龄、性别、"
              "ISI 与 PSQI 量表分、睡眠目标。偏好含默认会话时长、默认淡出秒数与偏好音轨。")
    shot(doc, "settings.png", "图7-10", "设置")
    para(doc, "默认偏好影响新建处方时的初始值，不覆盖已有处方。例如把默认时长设为 40 分钟，"
              "只对之后新建的处方生效，已保存的处方保持原样。")
    para(doc, "设置页不提供账号删除与权限变更，这两项由管理员在后台处理。"
              "这样安排是为了避免治疗师误删账号导致历史会话失去归属。")

    para(doc, "量表分不是展示字段。智能体在推荐时会参考这两项，分数越高，"
              "推荐越偏向短时长与低刺激段落。软件本身不做量表计算，只接收治疗师录入的分数。")

    para(doc, "设置页的偏好项只影响新建处方，不覆盖已有处方。"
              "这一点在改动默认值时容易误解：把默认淡出从 8 秒改成 12 秒，"
              "已保存的处方仍是 8 秒，只有之后新建的处方才用 12 秒。")
    para(doc, "档案里的 ISI 与 PSQI 由治疗师录入，软件不做量表计算，也不给解读。"
              "这两项只作为推荐时的参考项，不进入报告的四项指标。")
    para(doc, "档案字段与报告字段要分开看：前者是录入值，后者是会话与遥测算出来的结果，"
              "两者互不覆盖。界面上把它们放在两个区域，就是为了避免混淆。")
    para(doc, "默认偏好有三项：会话时长、淡出秒数、偏好音轨。前两项在新建处方时作为初值，"
              "第三项只作用于首段，后续段落仍按场景的建议音轨配对，"
              "避免整条处方变成同一条音轨循环。")
    para(doc, "运行环境一栏只读，显示版本号、接口地址与数据库类型。"
              "排查问题时先确认这一栏，能省掉猜测部署环境的步骤。"
              "改动设置后不需要重启服务，刷新页面即可看到新值。")
    para(doc, "设置页不做权限分级：治疗师与管理员看到的是同一套表单，"
              "差别在于管理员能改的角色字段更多。来访者进入该页只能改自己的档案与偏好。")
    para(doc, "设置改动只影响之后的处方与会话，不回填历史记录。"
              "若要统一调整一批处方，需要逐条改，界面不提供批量操作。")

    # ══════ 第七章
    page_break(doc)
    chapter(doc, "第八章", "技术特点与创新点")
    section(doc, "8.1", "技术特点")
    para(doc, "三条支线的顺序不是并列的：先有数据层，运行层才有东西可跑。"
              "运行层稳了，工程层的抽象才有意义。")

    para(doc, "九条要点没有一条是为了显得先进加的，每一条都对应一个具体问题："
              "处方要能复用、状态要能判断、计时要能扛住暂停、内容要能换、依赖要能少。")

    para(doc, "这几条里最容易被忽略的是计时。看似只是显示剩余时间，"
              "实际涉及暂停、恢复、刷新、断线四种情况。"
              "用累计秒数加恢复时刻表示，四种情况共用一套算法，测试也好写。")

    para(doc, "九条要点在实现上互相支撑。处方结构化依赖状态机来执行，"
              "状态机又依赖计时方式来保证进度准确，实时下发依赖接口抽象来切换数据源。"
              "单独拿掉任何一条，其余几条的效果都会打折。")
    para(doc, "评估一条技术特点是否有用，标准是它能否被验证。"
              "这九条都能在自检脚本里找到对应用例：结构化的处方能存能读，"
              "状态迁移被逐个断言，计时在暂停与恢复后仍然正确，"
              "实时消息有超时与重连的检查。")

    para(doc, "九条要点里，真正影响后续扩展的是三条：处方结构化决定了刺激能不能被程序理解，"
              "状态机独立决定了运行时行为能不能被复用，接口先行决定了换数据源要不要改页面。"
              "其余六条更多是工程层面的取舍。")

    para(doc, "架构上还有两个取舍。前端把数据面抽象成一个接口，Mock 与真实后端两套实现，"
              "目的是让界面开发不被后端进度卡住。后端保持单体，用模块边界隔离职责，"
              "把部署与排障的复杂度压在一个进程里。")
    para(doc, "两条取舍都有代价：接口抽象多一层间接，单体扩展性受限。"
              "当前体量下（9 个页面、13 张表、30 个接口），代价小于收益，故保留。"
              "若后续多实例部署，会话状态需改为共享存储。")

    para(doc, "九条要点归成三条支线（如图8-1）：数据怎么存、运行怎么稳、工程怎么省。")
    fig(doc, "fig-tech-tree.png", "图8-1", "技术特点的构成", 15.6)
    para(doc, "数据层三条。处方结构化，把一条处方拆成若干段落，"
              "每段绑定场景、音轨、时长、淡出与说明，存为结构化数据而非文档，"
              "因此可以复用、对比、逐段修改，也能被程序校验。证据分级，"
              "26 条音轨按五档标注，等级偏低的在长时段编排时给出提示，"
              "避免把主观偏好当成依据。内容与逻辑分离，场景与音轨是数据，编排是逻辑，"
              "换内容不改代码。")
    para(doc, "运行层三条。状态机独立，四种状态与合法迁移写在一个模块里，"
              "前后端调用同一套判断，避免两边理解不一致。恒温计时，"
              "记累计秒数加恢复时刻，暂停与刷新都不跑偏。实时下发，"
              "WebSocket 推送会话状态与场景切换，断线按退避间隔重连并重新同步。")
    para(doc, "工程层三条。接口先行，页面只依赖一个 SomnaApi 接口，"
              "Mock 与真实后端两套实现可随时对调。零组件库，界面、图表与图标自研，"
              "图表是数十行 SVG，减少依赖体积。音轨自建，全部由代码合成，"
              "无第三方素材版权，合成参数可复现。")

    section(doc, "8.2", "创新点")
    para(doc, "四条创新点按产品与工程两类排列：前两条说明与同类产品的差别，后两条说明后续能否接上。")
    para(doc, "文中出现的姓名、量表分、会话记录与指标均为演示数据，与任何真实人物无关，"
              "也不来自任何真实患者数据。")

    para(doc, "四条创新点都可以被证伪：处方是否真的结构化，看它能不能按段落读写。"
              "证据维度是否真的起作用，看长时段编排时会不会提示。"
              "结构预留是否真实，看遥测表里有没有对应的字段。"
              "界面取舍是否执行，看页面里有没有大面积动效。")
    para(doc, "文中提到的接口路径、表名与字段名都能与源程序对照；"
              "图表里的数量取自内容库与数据库的实测值，未做四舍五入以外的处理。")
    para(doc, "说明书到此结束。功能的实际表现以应用内为准，技术实现以提交的源程序为准。")

    para(doc, "这一层人机分工也决定了后续的验证方式：疗效由临床验证回答，"
              "而软件本身能被核对的是流程是否按预设执行、记录是否完整。"
              "本说明书描述的是后者，前者不在软件范围内。")

    para(doc, "如果要用一句话说明这套东西的适用范围：它适合同一套处方要反复用、多人用、还要对比效果的场景。只偶尔放一段音乐助眠，用它是偏重的。")
    para(doc, "后续若接入脑电与闭眼阶段，界面不变，变的是决策依据："
              "现在由治疗师看着指标决定何时换段，将来由特征解码给出建议、"
              "治疗师确认后执行。这一层人机分工在本版本已经定下，"
              "后续只是把建议的来源从规则换成模型。")

    para(doc, "把这几条放在一起看，本软件做的事情可以概括成一句："
              "把助眠内容从播放列表变成可执行的处方，并让过程留下记录。"
              "它不改变疗法，也不替代治疗师，只是在执行环节多给了一层结构与反馈。")
    para(doc, "至于后续的脑电与闭眼阶段，本版本提供的是一套可以接得上的底座："
              "处方是刺激的载体，状态机是阶段的骨架，遥测是数据的入口。"
              "接入时新增的是特征解码与参数决策两块，既有结构不需要推翻。")

    para(doc, "四条创新点里，前两条是产品层面的，后两条是工程层面的。"
              "产品层面的两条决定这套东西与同类产品的差别，"
              "工程层面的两条决定它能不能接上后续的脑电与闭眼阶段。")
    para(doc, "需要说明的是，本软件当前交付的是内容与编排这一层。"
              "上面提到的脑电接入、闭眼引导与生理闭环，属于项目的后续阶段，"
              "本版本只做了结构上的预留，具体实现与临床验证不在本次范围内。")
    para(doc, "从可核对的角度看，本说明书中出现的数字都能在软件里找到出处："
              "页面数对应左侧栏条目，数据表数对应数据模型，"
              "接口路径数对应 /api/v1 下的路由，检查项数对应自检脚本，"
              "内容库条数对应内容库页面上的计数。")

    para(doc, "（1）把怎么放变成可执行的数据。同类助眠产品多把音频列表交给用户自己播放，"
              "时间与切换全凭手感。本软件把场景、音轨、时长、淡出固化成有序段落，"
              "同一套处方可以重复使用，也可以按段落对比效果。")
    para(doc, "（2）给内容加证据维度。音轨不只按风格分类，还标注助眠证据等级与来源，"
              "使用时能区分有研究支持与听起来舒服。")
    para(doc, "（3）为后续的生理信号接入留出结构。处方是刺激的载体，会话状态机负责阶段切换，"
              "遥测表已含心率与心率变异性字段。接入脑电特征与闭眼阶段时，"
              "扩展落在既有结构上，不需要重建数据模型。")
    para(doc, "（4）界面取舍服从使用场景。暗色、低饱和、少动效，不做大面积过渡动画，"
              "一屏一个主任务。这样设计的原因是使用者会长时间盯着它，视觉负荷本身就是成本。")

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"03-软件说明书-{SOFTWARE_FULL}{SOFTWARE_VERSION}.docx"

    # 先写临时文件：目标文件可能被 WPS/Word 打开占用
    import os, shutil, time
    tmp = path.with_suffix(".tmp.docx")
    doc.save(str(tmp))
    for attempt in range(6):
        try:
            os.replace(str(tmp), str(path))
            return path
        except PermissionError:
            time.sleep(2)
    alt = OUT / f"03-软件说明书-{SOFTWARE_FULL}{SOFTWARE_VERSION}（最新）.docx"
    shutil.move(str(tmp), str(alt))
    print("  ⚠️ 正式文件被占用，已另存为 %s" % alt.name)
    return alt


def main() -> None:
    print("  已生成 %s" % build().name)


if __name__ == "__main__":
    main()
