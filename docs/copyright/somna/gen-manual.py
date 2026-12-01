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
  「闭环」只在描述技术路线时出现一次，并写明是反馈回路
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
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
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


def shot(doc, name, label, cap_text, width_cm=9.0):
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
    boxes = ["脑电采集「, 」唤醒特征解码「, 」参数决策「, 」刺激参数调制「, 」VR / 音频输出"]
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
    caption(doc, "图1-1  分阶段调控方案示意")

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

    section(doc, "1.2", "现有技术手段的不足")
    para(doc, "围绕助眠已出现多类技术手段，包括虚拟现实场景放松、音频冥想、"
              "以及基于生理信号的干预设备。它们的主要局限在于流程在干预前就已确定：")
    para(doc, "一是刺激内容固定。场景、音乐与引导词按预设脚本播放，"
              "过程中不随使用者当前状态变化，也无法判断此刻应加强还是减弱刺激。")
    para(doc, "二是难以对应个体差异。同一段音频对甲合适，对乙可能偏快或偏亮。"
              "预设方案只能取平均，无法按当下的唤醒水平调整参数。")
    para(doc, "三是视觉负荷。多数虚拟现实助眠方案依赖持续的画面输入，"
              "而持续视觉刺激可能提高皮层兴奋水平，与入睡阶段的需求相反。")

    section(doc, "1.3", "本项目的做法")
    para(doc, "本项目采用分阶段方案：先在虚拟现实环境中完成放松意象的学习与自我调节训练，"
              "再在入睡阶段切换为闭眼模式，依托脑电信号判断认知唤醒水平，"
              "据此调整音乐参数与意象引导的密度（如图1-1）。")
    loop_diagram(doc)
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
              "会话状态机预留了准备与过渡两个阶段，用于表达「正在加载场景」「正在淡出」。"
              "后续接入脑电特征时，扩展点落在既有结构上。")
    para(doc, "本软件不做诊断，不替代医生的判断，也不宣称疗效。"
              "涉及医疗器械的注册与临床验证需另走合规路径。")

    # ══════ 第二章
    chapter(doc, "第二章", "核心功能")
    para(doc, "本软件围绕处方组织功能：先有内容库，再把内容编成处方，"
              "处方在运行时会话中执行，结束后沉淀为指标与记录（见表2-1）。")
    table(doc, "表2-1", "核心功能模块",
          ["序号", "模块", "功能说明"],
          [
              [1, "登录与权限", "邮箱口令登录，签发令牌；分治疗师、来访者、管理员三种角色，"
                             "治疗师只可见名下来访者的会话与指标"],
              [2, "概览", "今日状态、四项指标卡、入睡潜伏期趋势、当前处方、最近会话、"
                        "快捷入口与设备状态"],
              [3, "智能体", "输入状态描述，返回一句话结论与结构化处方（段落、时长、淡出、"
                         "理由、置信度），可一键应用到编排器，并保留推理轨迹"],
              [4, "VR 场景库", "浏览 8 个场景，查看 Unity Key、主光色温、体积雾、"
                            "运动速度、环境声与适用人群。支持新建与改状态"],
              [5, "音乐与音景", "26 条音轨，标注类型、时长、助眠证据等级；支持试听与波形预览"],
              [6, "会话编排", "时间轴增删改与排序，逐段设置场景、音轨、时长、淡入淡出与说明；"
                            "处方元信息与保存"],
              [7, "实时会话", "显示当前段落与进度，手动切换场景与音轨、暂停、继续、结束；"
                            "事件流按时间记录"],
              [8, "数据报告", "SOL、SE、TST、HRV 四项指标的趋势与逐日明细，"
                            "方案维度效果对比，按区间筛选"],
              [9, "报告导出", "按当前筛选导出 CSV，用于归档或外部分析"],
              [10, "设备接入", "头显注册表、在线状态、电量与最后在线时间；接入契约与遥测记录"],
          ],
          [1.4, 2.6, 12.6])
    para(doc, "十个模块中，编排器与实时会话使用频率最高。前者决定处方的形状，"
              "后者决定处方在当下的表现。其余模块围绕它们提供内容、数据与设备支撑。")

    # ══════ 第三章
    chapter(doc, "第三章", "软件环境")
    section(doc, "3.1", "客户端")
    para(doc, "客户端为浏览器，不需要安装插件。场景预览使用 WebGL，因此对显卡有要求（见表3-1）。")
    table(doc, "表3-1", "客户端配置要求",
          ["项目", "配置要求", "说明"],
          [
              ["浏览器", "Chrome 100+ / Edge 100+ / Safari 15+", "需支持 WebGL 2 与 ES2020"],
              ["显卡", "集成显卡可用，独立显卡更流畅", "三维预览依赖 GPU"],
              ["内存", "4GB 以上", "同时开多个预览建议 8GB"],
              ["屏幕", "1366×768 及以上", "界面按 16:9 布局，最小宽度 1024"],
              ["网络", "可访问服务端的局域网或公网地址", "音轨试听需下载数 MB 音频"],
          ], [2.4, 7.4, 6.8])

    section(doc, "3.2", "服务端")
    para(doc, "服务端负责接口、会话状态机、实时通道与前端静态托管，"
              "可部署在普通电脑或云主机（见表3-2）。")
    table(doc, "表3-2", "服务端配置要求",
          ["项目", "配置要求", "说明"],
          [
              ["处理器", "2 核及以上", "构建前端时更吃 CPU"],
              ["内存", "2GB 以上", "构建阶段建议 4GB"],
              ["磁盘", "10GB 可用空间", "含依赖、数据库与合成音轨（约 15MB）"],
              ["系统", "Linux 或 Windows", "需可长期通电并对外提供端口"],
          ], [2.4, 7.4, 6.8])

    section(doc, "3.3", "开发环境")
    table(doc, "表3-3", "开发环境",
          ["项目", "配置"],
          [
              ["开发设备", "笔记本，i9-14900HX / 16GB / 512GB SSD"],
              ["操作系统", "Windows 11 64 位"],
              ["运行时", "Node.js 20 及以上，npm 10"],
              ["构建工具", "Vite 5.4、TypeScript 5.6"],
              ["版本管理", "Git；前后端同仓，server 为独立子包"],
          ], [3.0, 13.6])

    section(doc, "3.4", "软件依赖")
    para(doc, "前端生产依赖 6 个，界面、图表与图标均为自研，未引入组件库与图表库（见表3-4）。")
    table(doc, "表3-4", "主要依赖",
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

    # ══════ 第四章
    chapter(doc, "第四章", "网络环境")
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

    # ══════ 第五章
    chapter(doc, "第五章", "安装部署流程")
    section(doc, "5.1", "开发模式")
    para(doc, "开发模式适合本地调试，前后端热更新。步骤见下：")
    para(doc, "（1）根目录执行 npm install 安装前端依赖。")
    para(doc, "（2）进入 server 目录执行 npm install 安装后端依赖。")
    para(doc, "（3）执行 npm run db:init：建表、灌演示数据、合成音轨。")
    para(doc, "（4）回根目录执行 npm run dev:all，同时拉起 5183 与 8787。")
    para(doc, "（5）浏览器打开前端地址，用演示账号登录。")

    section(doc, "5.2", "生产部署")
    para(doc, "生产部署为单端口，步骤比开发模式少：")
    para(doc, "（1）根目录执行 npm run build，产出 dist 目录，构建前会做类型检查。")
    para(doc, "（2）进入 server 执行 npm start，后端自动托管 dist。")
    para(doc, "（3）访问 http://<地址>:8787，前端与接口同源。")
    para(doc, "（4）需要其它设备访问时执行 npm run serve:lan。")
    para(doc, "（5）上线前把令牌密钥与数据库连接改为环境变量，不使用示例值。")

    section(doc, "5.3", "部署自检")
    para(doc, "部署完成后按顺序核对，前三条不通过不必继续：")
    para(doc, "（1）打开根地址能看到登录页，说明静态托管正常。")
    para(doc, "（2）访问 /api/v1/scenes 返回 JSON 数组，说明接口与数据库连通。")
    para(doc, "（3）用演示账号登录并进入概览，说明鉴权链路正常。")
    para(doc, "（4）在 server 目录执行 npm run smoke，97 项检查应全部通过。")
    para(doc, "（5）设备页能看到设备列表，说明种子数据已写入。")

    section(doc, "5.4", "数据与备份")
    para(doc, "本地开发使用 SQLite 单文件，位于 server/prisma 目录。备份时停写或选低峰，"
              "连同 -wal 与 -shm 文件一并复制即可。切换到 Postgres 时改 provider 与连接串，"
              "字段类型已按跨库兼容设计，业务代码不需要改动。")

    # ══════ 第六章
    chapter(doc, "第六章", "软件界面介绍")
    para(doc, "本章按左侧栏顺序说明各页面的内容与操作方式。截图取自线上环境，"
              "登录账号为治疗师，页面中的数据为演示数据。")

    section(doc, "6.1", "登录页")
    para(doc, "登录页只有邮箱、口令两个输入框和一个登录按钮，下方是版本号与角色提示（如图6-1）。"
              "登录成功后签发令牌，令牌存在浏览器本地，刷新页面不会掉登录态。")
    shot(doc, "login.png", "图6-1", "登录页")
    para(doc, "口令错误时在按钮上方给出提示，不跳转页面。连续多次失败会触发限流，提示稍后再试。"
              "未登录访问任意内部页面都会被转回本页。")

    para(doc, "页面在登录前不加载业务数据，也不显示任何来访者信息，"
              "这一点在机构共用电脑的场景下有必要：未登录者看不到上一会话残留的内容。")

    para(doc, "登录页不设外部注册与第三方登录入口，账号由治疗师或管理员开设。"
              "这一点与机构内的使用场景有关：账号数量有限，权限需要统一管理。"
              "页面右下角的版本号便于确认当前部署的是哪个构建。")

    section(doc, "6.2", "概览")
    para(doc, "概览是登录后的首页。顶部四张指标卡分别是本周会话、入睡潜伏期、睡眠效率与"
              "头显设备在线数。中部是近 14 天的入睡潜伏期趋势。"
              "右侧是当前处方与快捷入口，底部是最近会话列表与设备状态（如图6-2）。")
    shot(doc, "dashboard.png", "图6-2", "概览")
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

    section(doc, "6.3", "智能体")
    para(doc, "智能体页把自然语言描述转成结构化处方。左侧是对话记录，"
              "右侧是推理轨迹与推荐结果（如图6-3）。")
    shot(doc, "agent.png", "图6-3", "智能体")
    para(doc, "输入一句状态描述后，返回内容分三部分：一句结论、一条推荐（标题、目标、总时长、"
              "段落数组、理由、置信度）、一段推理轨迹。点「应用到编排器」把推荐写进编排草稿，"
              "也可以在编排器里逐段修改后再保存。")
    para(doc, "当描述里出现高风险表述时，回答会先给出安全提示，推荐可能为空。"
              "此时应改由人工编排，不直接开播。")

    para(doc, "推荐里的段落与编排器的段落是同一套结构，因此应用之后不需要二次转换。"
              "总时长、段落数、目标三项在应用时一并写入处方元信息。"
              "推理轨迹保留在会话记录中，事后可以回看当时依据。")

    para(doc, "对话区支持多轮追问。例如在已有一条推荐的情况下追问「再短一点」，"
              "智能体会基于前一轮的处方做增量调整，而不是从头推荐。"
              "推理轨迹默认折叠，展开后按步骤列出判断依据，包括参考了哪项指标、"
              "为什么选这个场景。置信度以 0 到 1 的数值给出，偏低时界面提示建议人工调整。")

    section(doc, "6.4", "VR 场景库")
    para(doc, "场景库以卡片网格展示可用场景，当前为 8 个，可按自然、宇宙、室内、抽象筛选，"
              "也可用搜索框按名称或标签查找（如图6-4）。")
    shot(doc, "scene-detail.png", "图6-4", "VR 场景库与场景详情")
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

    section(doc, "6.5", "音乐与音景")
    para(doc, "音景库列出全部音轨，当前 26 条（如图6-5）。每条显示标题、类型、时长，"
              "以及一条助眠证据等级。")
    shot(doc, "audio.png", "图6-5", "音乐与音景")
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

    section(doc, "6.6", "会话编排")
    para(doc, "编排器分左右两栏。左栏是时间轴，按顺序列出每一段。"
              "右栏是处方信息与快速插入（如图6-6）。")
    shot(doc, "composer.png", "图6-6", "会话编排")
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
              "段落说明是写给治疗师看的，例如「建立安全感」「淡出，避免惊醒」，"
              "不影响运行时行为。")

    section(doc, "6.7", "实时会话")
    para(doc, "实时会话页是运行时的操作台。会话未开始时显示空态，"
              "提示当前就绪的处方与「开始会话」按钮（如图6-7）。")
    shot(doc, "live.png", "图6-7", "实时会话（待开始状态）")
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

    section(doc, "6.8", "数据报告")
    para(doc, "报告页把睡眠指标做成可读的形式。顶部四张卡是平均入睡潜伏期、睡眠效率、"
              "平均总睡眠时长与晨起主观评分。中部三张趋势图分别是 SOL、SE 与 HRV。"
              "下方是逐日明细表与会话复盘（如图6-8）。")
    shot(doc, "metrics.png", "图6-8", "数据报告")
    para(doc, "指标口径采用睡眠医学常用定义：SOL 为入睡潜伏期（分钟，越低越好），"
              "SE 为睡眠效率（实际睡眠时间占卧床时间的比例），TST 为总睡眠时间，"
              "HRV 取 RMSSD（毫秒）。页面可按 7 天、14 天、30 天切换区间，"
              "逐日明细列出日期、四项数值与主观评分。")
    para(doc, "右侧「会话复盘」按方案名对比每次会话后的入睡潜伏期，"
              "条形越长表示潜伏期越短，用于判断哪条方案对当前来访者更合适。")

    para(doc, "区间切换会同时影响四张指标卡、三张趋势图与逐日明细，三者口径一致。"
              "卡上的百分比是区间内首尾变化，不是与目标值的差距。"
              "晨起主观评分为 1 到 5 分，与量表分（ISI、PSQI）分开记录。")
    para(doc, "报告页不做预测，也不给结论性文字。它只把四类指标按时间排开，"
              "由治疗师结合主诉判断。这一取舍是为了避免软件越界给出医疗建议。")
    para(doc, "导出的 CSV 只包含当前筛选条件下的日期、四项数值与主观评分，"
              "不含口令、令牌与内部主键，便于交给同行复核或存档。")

    para(doc, "会话复盘只统计已完成的会话，已中止的会话单独标记，不计入效果对比。"
              "这一取舍是为了避免把中途停止的会话误读为「效果差」。")

    section(doc, "6.9", "设备接入")
    para(doc, "设备页管理头显注册与联调。列表显示设备名称、型号、平台、状态、电量与"
              "最后在线时间。页面同时给出接入契约，包含实时通道地址、"
              "消息类型（会话状态、场景切换、遥测上报）与字段含义（如图6-9）。")
    shot(doc, "devices.png", "图6-9", "设备接入")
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

    section(doc, "6.10", "设置")
    para(doc, "设置页分两块：用户档案与默认偏好（如图6-10）。档案含年龄、性别、"
              "ISI 与 PSQI 量表分、睡眠目标。偏好含默认会话时长、默认淡出秒数与偏好音轨。")
    shot(doc, "settings.png", "图6-10", "设置")
    para(doc, "默认偏好影响新建处方时的初始值，不覆盖已有处方。例如把默认时长设为 40 分钟，"
              "只对之后新建的处方生效，已保存的处方保持原样。")
    para(doc, "设置页不提供账号删除与权限变更，这两项由管理员在后台处理。"
              "这样安排是为了避免治疗师误删账号导致历史会话失去归属。")

    para(doc, "量表分不是展示字段。智能体在推荐时会参考这两项，分数越高，"
              "推荐越偏向短时长与低刺激段落。软件本身不做量表计算，只接收治疗师录入的分数。")

    # ══════ 第七章
    chapter(doc, "第七章", "技术特点与创新点")
    section(doc, "7.1", "技术特点")
    para(doc, "（1）处方结构化。一条处方由若干段落组成，每段绑定场景、音轨、时长、淡出与说明，"
              "存为结构化数据而非文档。这样处方可以复用、对比、按段修改，也能被程序校验。")
    para(doc, "（2）状态机独立。会话的 idle、running、paused、completed 四种状态与合法迁移"
              "写在一个独立模块里，前端与后端调用同一套判断，避免两边逻辑漂移。"
              "计时采用累计秒数加恢复时刻的方式，暂停与刷新都不影响剩余时间。")
    para(doc, "（3）接口先行。页面只依赖一个 SomnaApi 接口，Mock 与真实后端两套实现可随时对调。"
              "后端未就绪时，前端可用内存实现跑通全部页面。后端就绪后只改环境变量。")
    para(doc, "（4）内容与逻辑分离。场景与音轨是数据，编排是逻辑。换内容不改代码，"
              "头显端也不需要重新发版。场景参数与头显渲染参数一一对应，改完即生效。")
    para(doc, "（5）音轨自建。全部音轨由代码合成，为循环素材，不依赖第三方音乐版权。"
              "合成脚本可重跑，参数可复现。每条音轨标注助眠证据等级与来源，"
              "等级偏低的在长时段编排时会被提示。")
    para(doc, "（6）零组件库与零图表库。界面、图表与图标自研，图表是数十行 SVG，"
              "减少依赖体积，也让视觉风格不受第三方默认样式影响。")

    section(doc, "7.2", "创新点")
    para(doc, "（1）把「怎么放」变成可执行的数据。同类助眠产品多把音频列表交给用户自己播放，"
              "时间与切换全凭手感。本软件把场景、音轨、时长、淡出固化成有序段落，"
              "同一套处方可以重复使用，也可以按段落对比效果。")
    para(doc, "（2）给内容加证据维度。音轨不只按风格分类，还标注助眠证据等级与来源，"
              "使用时能区分「有研究支持」与「听起来舒服」，避免把主观偏好当成依据。")
    para(doc, "（3）为后续的生理信号接入留出结构。处方是刺激的载体，会话状态机负责阶段切换，"
              "遥测表已含心率与心率变异性字段。接入脑电特征与闭眼阶段时，"
              "扩展落在既有结构上，不需要重建数据模型。")
    para(doc, "（4）界面取舍服从使用场景。暗色、低饱和、少动效，不做大面积过渡动画。"
              "一屏一个主任务。这样设计的原因是使用者会长时间盯着它，视觉负荷本身就是成本。")

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"03-软件说明书-{SOFTWARE_FULL}{SOFTWARE_VERSION}.docx"
    doc.save(str(path))
    return path


def main() -> None:
    print("  已生成 %s" % build().name)


if __name__ == "__main__":
    main()
