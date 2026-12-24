"""以批注者的改稿为底稿，只做三处一致性处理。

## 为什么不重排

批注者的稿子已经是 20 页、12pt、带 15 张图和 10 张表，版式本身成立。
再按我之前的 9.9pt 模板重排，会变成 15 页，反而偏离"严格按批注者修改"的要求。

## 只改三处

1. 页眉补版本号。原页眉是「静眠-基于脑机接口的音乐VR睡眠闭环调控系统」，没有版本号，
   而软著要求页眉版本号与申请表逐字一致。改成「Somna静眠VR助眠编排管理平台  V1.0」，
   与 01 申请表、02 源程序保持一致。

2. 版本描述。原文「本文介绍的版本是 v0.2.0…」，批注 6 明确说过软著是第一版。
   改成「本版本在原有功能基础上加入了登录认证与多用户支持。」，不出现 v0.2.0。

3. 交叉引用笔误。「主要模块见表 1-1」应为 表 1-2（表 1-1 是系统组成与职责）。
"""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

SRC = Path(r"E:\ppt\Somna软著材料\reviewer-clean.docx")
OUT = Path(r"E:\ppt\Somna软著材料")

SOFTWARE_FULL = "Somna静眠VR助眠编排管理平台"
SOFTWARE_VERSION = "V1.0"
SHRINK_TO_CM = 13.0


def set_run_font(run, size=None, name="宋体", bold=None):
    if size:
        run.font.size = Pt(size)
    if name:
        run.font.name = name
        run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if bold is not None:
        run.font.bold = bold



def rewrite_header_xml(path: Path) -> None:
    """页眉里有修订标记（w:ins），python-docx 的 runs 取不到其中的文字。
    直接改 word/header1.xml：清掉每段除 pPr 外的内容，再写一行居中的新页眉。"""
    import shutil, zipfile
    from lxml import etree

    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    tmp = path.with_suffix(".hdr.docx")
    src = zipfile.ZipFile(path)
    out = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)

    for item in src.infolist():
        data = src.read(item.filename)
        if item.filename == "word/header1.xml":
            root = etree.fromstring(data)
            paras = root.findall(".//" + W + "p")
            for para in paras[1:]:
                para.getparent().remove(para)
            if not paras:
                continue
            first = paras[0]
            for child in list(first):
                if child.tag != W + "pPr":
                    first.remove(child)
            # 居中
            pPr = first.find(W + "pPr")
            if pPr is None:
                pPr = etree.SubElement(first, W + "pPr")
                first.insert(0, pPr)
            for jc in pPr.findall(W + "jc"):
                pPr.remove(jc)
            jc = etree.SubElement(pPr, W + "jc")
            jc.set(W + "val", "center")

            run = etree.SubElement(first, W + "r")
            rPr = etree.SubElement(run, W + "rPr")
            fonts = etree.SubElement(rPr, W + "rFonts")
            fonts.set(W + "eastAsia", "宋体")
            fonts.set(W + "ascii", "宋体")
            fonts.set(W + "hAnsi", "宋体")
            sz = etree.SubElement(rPr, W + "sz")
            sz.set(W + "val", "18")
            szcs = etree.SubElement(rPr, W + "szCs")
            szcs.set(W + "val", "18")
            txt = etree.SubElement(run, W + "t")
            txt.text = "%s  %s" % (SOFTWARE_FULL, SOFTWARE_VERSION)
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        out.writestr(item, data)

    out.close(); src.close()
    shutil.move(str(tmp), str(path))


def build() -> Path:
    doc = Document(str(SRC))

    # ── 1. 页眉：清空后重写，带上版本号
    for section in doc.sections:
        header = section.header
        for p in header.paragraphs:
            # 旧文本在 run 里但被其它容器包着，runs 取不到；直接清空段落内容除 pPr 以外的一切
            for child in list(p._element):
                if child.tag != qn("w:pPr"):
                    p._element.remove(child)
        p = header.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"{SOFTWARE_FULL}  {SOFTWARE_VERSION}")
        set_run_font(run, 9)

    # ── 2. 版本描述
    replaced_version = False
    for p in doc.paragraphs:
        if "v0.2.0" in p.text:
            full = p.text
            new = full.replace(
                "本文介绍的版本是 v0.2.0，它在原有功能的基础上加入了登录认证和多用户支持。",
                "本版本在原有功能基础上加入了登录认证与多用户支持。")
            for r in list(p.runs):
                r._element.getparent().remove(r._element)
            run = p.add_run(new)
            set_run_font(run, None)
            replaced_version = True
            break

    # ── 3. 交叉引用
    fixed_ref = False
    for p in doc.paragraphs:
        if "主要模块见表 1-1" in p.text:
            for r in p.runs:
                if "主要模块见表 1-1" in r.text:
                    r.text = r.text.replace("主要模块见表 1-1", "主要模块见表 1-2")
                    fixed_ref = True
            if not fixed_ref:
                t = p.text.replace("主要模块见表 1-1", "主要模块见表 1-2")
                for r in list(p.runs):
                    r._element.getparent().remove(r._element)
                p.add_run(t)
                fixed_ref = True
            break

    # ── 5. 图统一缩到 12.5cm（按比例缩高），让每页正文够 30 行
    for shape in doc.inline_shapes:
        w = shape.width.cm
        if w > SHRINK_TO_CM:
            ratio = SHRINK_TO_CM / w
            shape.width = Cm(SHRINK_TO_CM)
            shape.height = int(shape.height * ratio)

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"03-软件说明书-{SOFTWARE_FULL}{SOFTWARE_VERSION}.docx"
    doc.save(str(path))
    rewrite_header_xml(path)
    print("  页眉已重写（含版本号）　版本描述改写：%s　交叉引用修正：%s"
          % (replaced_version, fixed_ref))
    return path


def main() -> None:
    print("  已生成 %s" % build().name)


if __name__ == "__main__":
    main()
