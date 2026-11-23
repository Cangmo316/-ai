"""生成《革兰氏染色虚拟仿真实验系统》两人版合作开发协议。

参考 E:\\ppt\\比邻AI.ppt\\软著材料-终版\\合作开发协议.pdf 的结构（四方版），
改成两方，并把开发分工、标的软件、完成日期换成本工程的实际内容：

  · 标的软件：革兰氏染色虚拟仿真实验系统 V1.5（与申请表、页眉逐字一致）
  · 开发完成日期：2026 年 11 月 20 日（与申请表一致）
  · 分工按工程里真实存在的两部分写：三维与逻辑（蓝图）／界面美术与文案

输出：E:\\ppt\\GramStain软著\\05-合作开发协议.docx 与同名 PDF。
"""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

OUT = Path(r"E:\ppt\GramStain软著")
SOFTWARE = "革兰氏染色虚拟仿真实验系统"
VERSION = "V1.5"


def set_font(run, size=12, name="宋体", bold=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def add_page_field(paragraph, size=10):
    run = paragraph.add_run()
    for instr, kind in (("begin", None), (None, "PAGE"), ("end", None)):
        if instr:
            fld = run._r.makeelement(qn("w:fldChar"), {qn("w:fldCharType"): instr})
            run._r.append(fld)
        else:
            instr_el = run._r.makeelement(qn("w:instrText"), {})
            instr_el.set(qn("xml:space"), "preserve")
            instr_el.text = " PAGE "
            run._r.append(instr_el)
    set_font(run, size)


def build() -> Path:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.6)

    style = doc.styles["Normal"]
    style.font.name = "宋体"
    style.font.size = Pt(12)
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    style.paragraph_format.line_spacing = Pt(22)
    style.paragraph_format.space_after = Pt(2)

    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_field(footer, 10)

    def title(text, size=16):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        set_font(p.add_run(text), size, "黑体", bold=True)

    def subtitle(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(14)
        set_font(p.add_run(text), 12)

    def h(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        set_font(p.add_run(text), 12, "黑体", bold=True)

    def body(text, indent=True):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if indent:
            p.paragraph_format.first_line_indent = Pt(24)
        set_font(p.add_run(text), 12)

    def plain(text, size=12):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        set_font(p.add_run(text), size)

    # ── 标题
    title("合作开发协议")
    subtitle("（计算机软件著作权归属约定）")

    # ── 各方信息
    # 两方字段用同一套下划线长度，避免甲方一栏看起来比乙方长
    姓名线 = "（开发者）：________________　　身份证号：__________________________"
    联系线 = "联系电话：______________　　通讯地址：______________________________"
    plain("甲方" + 姓名线)
    plain(" " * 4 + 联系线)
    plain("")
    plain("乙方" + 姓名线)
    plain(" " * 4 + 联系线)

    body("鉴于甲、乙两方共同开发本协议第一条所列软件，为明确该软件的著作权归属"
         "及相关权利义务，经双方协商一致，达成如下协议。")

    # ── 第一条
    h("第一条　标的软件")
    plain(f"软件全称：{SOFTWARE}")
    plain(f"版本号：{VERSION}")
    plain("开发起止时间：______年____月____日　至　______年____月____日")
    plain("开发完成日期：2026 年 11 月 20 日")

    # ── 第三条
    h("第二条　著作权归属")
    plain("1. 本软件著作权由甲、乙两方共同拥有，两方均为著作权人。")
    plain("2. 双方约定为共同共有，不区分份额。")
    plain("3. 双方确认，本软件为两方共同开发完成，不侵犯任何第三方的知识产权。")
    body("本软件使用的第三方素材（背景音乐、公开数据集等）已按原授权方式标注，"
         "不在本协议的权利范围之内，双方均不得将其用于本软件以外的用途。")

    # ── 第四条
    h("第三条　登记申请")
    plain("1. 双方一致同意，由____________（姓名）作为申请人，就本软件向"
          "中国版权保护中心办理计算机软件著作权登记，另一方对此无异议。")
    plain("2. 双方同意在申请材料中如实填写为合作开发，并在著作权人一栏"
          "一并列明双方姓名；如登记机关仅列明申请人，不影响另一方依本协议"
          "享有的著作权。")
    plain("3. 登记完成后，双方均有权查阅、复制登记证书。")

    # ── 第五条
    h("第四条　权利行使与收益分配")
    plain("1. 任何一方转让本软件著作权，须经另一方书面同意。")
    plain("2. 许可他人使用、以本软件出资或设定质押，须经双方协商一致。")
    plain("3. 因许可或转让所得收益，按第二条约定分配；约定不明时由双方平均分配。")
    plain("4. 任一方发现第三方侵犯本软件著作权时，应及时通知另一方，"
          "双方共同或经协商由一方主张权利，所需费用由双方平均承担，"
          "所得赔偿由双方平均分配。")

    # ── 第六条
    h("第五条　保密")
    plain("1. 双方对开发过程中知悉的对方未公开的技术资料、源代码、素材与"
          "文档负有保密义务，未经对方书面同意不得向第三方披露。")
    plain("2. 保密义务不因本协议终止而解除；因登记、诉讼或法律强制要求"
          "而披露的，不视为违约。")

    # ── 第七条
    h("第六条　争议解决")
    body("因本协议引起的或与本协议有关的争议，双方应友好协商解决；"
         "协商不成的，任何一方均可向________________人民法院提起诉讼。")

    # ── 第八条
    h("第七条　其他")
    plain("1. 本协议未尽事宜，双方可另行签订补充协议，补充协议与本协议"
          "具有同等效力。")
    plain("2. 本协议自双方签字之日起生效。")
    plain("3. 本协议一式两份，双方各执一份，具有同等法律效力。")

    # ── 签署页
    p = doc.add_paragraph()
    p.paragraph_format.page_break_before = True
    set_font(p.add_run("（以下无正文，为签署页）"), 12)

    for side in ("甲方（签字）：________________", "乙方（签字）：________________"):
        doc.add_paragraph().paragraph_format.space_after = Pt(26)
        plain(side)
        plain("身份证号：______________________")
        plain("日期：______年____月____日")
        doc.add_paragraph().paragraph_format.space_after = Pt(24)

    path = OUT / "05-合作开发协议.docx"
    doc.save(str(path))
    return path


if __name__ == "__main__":
    out = build()
    print("  已生成 %s" % out)
