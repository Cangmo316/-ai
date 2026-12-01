"""生成 Somna 静眠的软著申请表（填写内容）与材料清单。

## 与比邻AI那份的区别

  · 这是 Web 平台，环境字段写浏览器与 Node 服务端，不写 Android
  · 源程序量 15091 行（73 个文件，已排除 node_modules / dist / 素材）
  · 环境字段同样受 50 字节限制，附字节数
  · 材料清单按官方要求逐条对照，与比邻AI那份同一套口径

## 硬性约束

线上表单「开发与运行环境」几个输入框限 50 字节（UTF-8 下一个汉字 3 字节，
约 16 个汉字），脚本对每个值做断言，超了就报错，避免提交时才被截断。
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

OUT = Path(r"E:\ppt\Somna软著材料")

SOFTWARE_FULL = "Somna静眠VR助眠编排管理平台"
SOFTWARE_SHORT = "Somna静眠"
SOFTWARE_VERSION = "V1.0"
CODE_LINES = 15091
CODE_FILES = 73


def font(run, size, name="宋体", bold=False):
    run.font.size = Pt(size)
    run.font.name = name
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def base_document(title: str, subtitle: str) -> Document:
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.top_margin, s.bottom_margin = Cm(2.2), Cm(2.0)
    s.left_margin, s.right_margin = Cm(2.4), Cm(2.2)

    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal.font.size = Pt(10.5)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    pf = normal.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    font(p.add_run(title), 16, "黑体", bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    font(p.add_run(subtitle), 10.5)
    return doc


def heading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    font(p.add_run(text), 11.5, "黑体", bold=True)


def body(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.space_after = Pt(4)
    font(p.add_run(text), 10.5)


def step(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(21)
    p.paragraph_format.space_after = Pt(2)
    font(p.add_run(text), 10.5)


def note(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Pt(21)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run("※ " + text)
    font(run, 9)


def table(doc, rows, widths=(4.2, 11.8), header=None):
    t = doc.add_table(rows=0, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tbl_pr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)

    for label, value in rows:
        cells = t.add_row().cells
        for i, text in enumerate((label, value)):
            cells[i].width = Cm(widths[i])
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(str(text))
            font(run, 9.5, bold=(i == 0))

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)
    return t


def make_form() -> Path:
    doc = base_document("计算机软件著作权登记申请表", "填写内容参考，照此录入线上系统")

    heading(doc, "一、软件基本信息")
    table(doc, [
        ("软件全称", SOFTWARE_FULL),
        ("软件简称", SOFTWARE_SHORT),
        ("版本号", SOFTWARE_VERSION),
        ("软件作品说明", "原创软件，非修改他人软件"),
        ("软件分类", "应用软件 → 医疗健康 / 康复训练行业应用"),
        ("开发方式", "单独开发"),
        ("权利取得方式", "原始取得"),
        ("权利范围", "全部权利"),
        ("开发完成日期", "【填写：实际完成日期】"),
        ("首次发表日期", "未发表"),
        ("是否已发表", "否（如后续部署到机构或对外演示，应改为“已发表”并填日期）"),
    ])
    note(doc, "软件全称中不宜出现“中国”“国家”“国际”等字样；名称与版本号须与源程序页眉、"
              "说明书页眉逐字一致，否则会被要求补正。")

    heading(doc, "二、著作权人信息")
    table(doc, [
        ("名称（姓名）", "【填写：个人身份证姓名，或单位营业执照全称】"),
        ("证件类型", "【填写：居民身份证 / 营业执照】"),
        ("证件号码", "【填写：身份证号或统一社会信用代码】"),
        ("国籍 / 省份", "中国 / 【填写省份】"),
        ("通信地址", "【填写：可收件的详细地址】"),
        ("邮政编码", "【填写】"),
        ("联系人", "【填写】"),
        ("联系电话", "【填写手机号】"),
        ("电子邮箱", "【填写常用邮箱，补正通知会发这里】"),
    ])
    note(doc, "个人申请须为完全民事行为能力人；单位申请须与营业执照名称完全一致，并加盖公章。")

    heading(doc, "三、开发与运行环境")
    env_rows = [
        ("开发的硬件环境", "i9-14900HX/16GB/512GB",
         "处理器 i9-14900HX、内存 16GB、固态硬盘 512GB"),
        ("运行的硬件环境", "2核2G服务器；浏览器客户端",
         "服务端 2 核 CPU / 2GB 内存 / 10GB 磁盘；客户端为普通 PC 或笔记本，"
         "显卡支持 WebGL 2（3D 预览用）"),
        ("开发该软件的操作系统", "Windows 11 64位", "Windows 11 64 位"),
        ("软件开发环境 / 开发工具", "Vite;TypeScript;Node.js 20;Git",
         "Vite 5.4、TypeScript 5.6、Node.js 20、Visual Studio Code、Git"),
        ("该软件的运行平台 / 操作系统", "Chrome 100+;Edge 100+;Safari 15+",
         "服务端：Linux / Windows；客户端：Chrome 100+、Edge 100+、Safari 15+ 等现代浏览器"),
        ("软件运行支撑环境 / 支持软件", "Node.js 20;SQLite 3;Prisma 5.2",
         "Node.js 20 及以上；Fastify 4.28、Prisma 5.22、SQLite 3（可切 Postgres）、"
         "React 18.3、Vite 5.4"),
        ("编程语言", "TypeScript;React", "TypeScript、React（TSX）、CSS"),
        ("源程序量", f"{CODE_LINES}行",
         f"{CODE_LINES} 行（{CODE_FILES} 个代码文件，不含第三方库与素材）"),
    ]

    for field, value, _full in env_rows:
        size = len(value.encode("utf-8"))
        if size > 50:
            raise SystemExit("字段「%s」占 %d 字节，超过 50 字节：%s" % (field, size, value))

    tbl = doc.add_table(rows=0, cols=3)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl_pr = tbl._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    for i, w in enumerate((4.0, 7.2, 2.4)):
        tbl.columns[i].width = Cm(w)

    for field, value, _full in env_rows:
        cells = tbl.add_row().cells
        for i, w in enumerate((4.0, 7.2, 2.4)):
            cells[i].width = Cm(w)
        size = len(value.encode("utf-8"))
        for i, text in enumerate((field, value, "%d 字节" % size)):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            font(p.add_run(text), 9, bold=(i == 0))

    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    note(doc, "线上表单这几项限 50 字节。一个汉字占 3 字节，50 字节约 16 个汉字。"
              "上表右列的填写值都压到了 50 字节以内，可直接照抄。")
    note(doc, "源程序量按纯数字填（15091），不要加千分位逗号。")

    heading(doc, "四、开发目的、面向领域与主要功能")
    text_rows = [
        ("开发目的（50 字版）",
         "为治疗师提供 VR 助眠处方的编排、运行与效果管理工具，"
         "把内容组织从个人经验变成可复用的数据。",
         "推荐（若表单提示限 50 字，用这一行）"),
        ("开发目的（50 字节版）", "为治疗师提供VR助眠处方编排", "兜底（限 50 字节时用）"),
        ("面向领域", "睡眠健康与数字疗法领域", ""),
        ("主要功能（100 字版）",
         "场景与音景内容库；时间轴编排处方；智能体按状态推荐处方；"
         "实时切换场景与暂停；会话事件与指标报告；设备注册与遥测；"
         "角色权限与数据隔离。",
         "限制较宽时用这一行"),
        ("主要功能（50 字节版）", "编排处方、实时控制、指标报告", "最严限制时用这一行"),
        ("技术特点（100 字版）",
         "处方结构化落库；会话状态机前后端共用；场景音轨证据分级；"
         "智能体推荐带推理轨迹与置信度；恒温计时抗刷新；接口先行可换数据源。",
         "限制较宽时用这一行"),
        ("技术特点（50 字节版）", "结构化处方、状态机、证据分级", "最严限制时用这一行"),
    ]

    for field, value, _hint in text_rows:
        if "50 字版" in field:
            if len(value) > 50:
                raise SystemExit("字段「%s」%d 字，超过 50 字" % (field, len(value)))
        elif "50 字节版" in field:
            if len(value.encode("utf-8")) > 50:
                raise SystemExit("字段「%s」%d 字节，超过 50 字节" % (field, len(value.encode("utf-8"))))

    tbl2 = doc.add_table(rows=0, cols=3)
    tbl2.style = "Table Grid"
    tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl2.autofit = False
    tbl2_pr = tbl2._tbl.tblPr
    layout2 = OxmlElement("w:tblLayout")
    layout2.set(qn("w:type"), "fixed")
    tbl2_pr.append(layout2)
    for i, w in enumerate((3.6, 9.6, 3.0)):
        tbl2.columns[i].width = Cm(w)

    for field, value, hint in text_rows:
        cells = tbl2.add_row().cells
        for i, w in enumerate((3.6, 9.6, 3.0)):
            cells[i].width = Cm(w)
        unit = ("%d 字" % len(value)) if "50 字版" in field else ("%d 字节" % len(value.encode("utf-8")))
        for i, text in enumerate((field, value, "%s｜%s" % (unit, hint))):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            font(p.add_run(text), 9, bold=(i == 0))
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

    heading(doc, "四之一、详细版：供写说明书使用，不要填入表单")
    body(doc, "【开发目的·详细】")
    body(doc, "失眠干预里最容易被忽略的是“怎么放”。放松训练不是放段音乐就行，"
              "什么时候换场景、停留多久、淡出几秒，这些参数决定了体验是“被带着放松”"
              "还是“被晾在那儿”。现实中这些参数散在各人的经验里，没有沉淀成数据，"
              "换一位治疗师效果就变。本软件把这些参数固化成可保存、可复用、可对比的处方，"
              "并让会话运行过程可控制、结果可量化。")
    body(doc, "【面向领域·详细】")
    body(doc, "睡眠健康与数字疗法领域，适用于医院睡眠门诊、心理科、康复机构，"
              "以及高校与研究机构的助眠干预实验。")

    path = OUT / "01-软件著作权登记申请表（填写内容）.docx"
    doc.save(str(path))
    return path


def make_checklist() -> Path:
    doc = base_document("软件著作权申请材料清单与办理说明", SOFTWARE_FULL)

    heading(doc, "一、官方要求与本目录材料的对照")
    body(doc, "下表左边是官方的原话，右边是这份材料实际做到的程度。写“实测”的，"
              "都是打开 Word 数过页数与每页行数的。")
    table(doc, [
        ("程序每页不少于 50 行", "实测 60 页，逐页 50 行 ｜ 达标"),
        ("文档每页不少于 30 行", "实测 19 页，逐页 30–93 行 ｜ 达标"),
        ("前、后各连续 30 页", "源码 15091 行折合 302 页，按规则提交前 30 + 后 30 ｜ 达标"),
        ("不到 60 页的全交", "说明书 19 页，整本提交 ｜ 达标"),
        ("页眉版本号与申请表一致", "两份页眉均为“Somna静眠VR助眠编排管理平台 V1.0” ｜ 达标"),
        ("有无 V 以申请表为准", "申请表填 V1.0，页眉同样带 V ｜ 一致"),
        ("签章页在线打印、不得改格式", "签章页由系统生成打印，本目录 01 仅供录入对照 ｜ 待你操作"),
    ])

    heading(doc, "二、需要提交的材料")
    table(doc, [
        ("1. 申请表", "线上填报后打印申请确认签章页，签章并扫描上传。填写内容照 01 文件。"),
        ("2. 源程序", "02 文件（docx 与 pdf），共 60 页，每页 50 行，页眉带版本号。"),
        ("3. 软件说明书", "03 文件，共 19 页，7 章，9 张表、15 张图（10 张线上截图 + 5 张自制图表），每页不少于 30 行。"),
        ("4. 身份证明", "个人：身份证正反面；单位：营业执照副本（加盖公章）。"),
        ("5. 其他", "合作开发需合作协议；委托开发需委托合同；本软件为单独开发，一般无需。"),
    ])

    heading(doc, "三、源程序的 60 页规则")
    body(doc, f"本软件自有代码 {CODE_LINES} 行（{CODE_FILES} 个文件），按每页 50 行折合约 302 页，"
              "超过 60 页上限，因此提交前 30 页与后 30 页，共 3000 行。")
    body(doc, "注意不要在文档里插入“此处省略若干页”之类的说明行：一行说明会把 3000 行顶成 3001 行，"
              "页数变 61，反而不符合“各 30 页”。省略的事实写在本清单里即可。")
    note(doc, "统计口径：已排除 node_modules、dist、素材目录与文档；"
              "第三方库（react、three、fastify、prisma 等）本来就不在采集范围，不会混入。")

    heading(doc, "四、办理流程")
    table(doc, [
        ("1. 注册", "中国版权保护中心官网注册并实名认证。"),
        ("2. 填报", "选择“计算机软件著作权登记”，按 01 文件逐项录入。"),
        ("3. 上传", "源程序 PDF、说明书 PDF、身份证明、签章页扫描件。"),
        ("4. 提交与缴费", "按系统提示完成。"),
        ("5. 审查", "以形式审查为主；有瑕疵会下发补正通知。"),
    ])

    heading(doc, "五、办理前必须确认的三件事")
    for item in [
        "著作权人写谁：个人还是单位。写学校或单位时，作品的著作权归属需能解释清楚"
        "（职务作品需任职证明），否则后续维权会受影响。",
        "是否已经发表：已部署到机构、已对外演示、已上线的，都属于已发表，需填“已发表”"
        "及首次发表日期。填“未发表”与实际不符，会影响权利稳定性。",
        "软件名称是否可用：不得含“中国”“国家”“国际”等字样；与已有商标冲突不影响登记，"
        "但商用需另做商标检索。",
    ]:
        step(doc, "· " + item)

    heading(doc, "六、本目录文件说明")
    table(doc, [
        ("01-申请表（填写内容）.docx / .pdf", "照此录入线上系统"),
        ("02-源程序-……V1.0.docx / .pdf", "源程序 60 页，可直接打印或上传"),
        ("03-软件说明书-……V1.0.docx / .pdf", "说明书 19 页，7 章，15 张图"),
        ("04-材料清单与办理说明.docx / .pdf", "本文件"),
    ])
    note(doc, "如需改软件名称、版本号或换图，请修改生成脚本后重新输出。"
              "手工改 docx 容易破坏“每页 50 行 / 每页 30 行”的版式，版式一破，页数就不对了。")

    path = OUT / "04-软件著作权申请材料清单与办理说明.docx"
    doc.save(str(path))
    return path


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    print("  申请表 → %s" % make_form().name)
    print("  清单   → %s" % make_checklist().name)


if __name__ == "__main__":
    main()
