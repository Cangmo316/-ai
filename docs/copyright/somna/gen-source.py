"""生成 Somna 静眠 Web 平台源程序材料（60 页，前 30 + 后 30）。

## 两个必须处理的坑

1. **长行折行会让每页行数失控**。仓库里最长一行 249 个"单位"
   （中文按 2、ASCII 按 1 计），7pt 时要 872pt，而 A4 去掉 1.5cm 边距只有 510pt。
   直接排会被 Word 自动折行，某页可能只剩 49 行，"每页不少于 50 行"就不成立。
   做法：先在程序里按 130 单位硬折行，物理行固定下来，Word 就不会再折。

2. **行距必须刚好让一页放 50 行**。可用高度 29.7−2.0−1.5 = 26.2cm = 742.7pt，
   50 行 → 每行 14.85pt。设成 13pt 会挤进 56 行，页数掉到 54，对不上"前后各 30 页"。

## 采集口径

  采集：src/**.ts(x)、server/src/**.ts、tools/**.mjs
  排除：node_modules、dist、.buildtmp、_splat_preview、public（合成音频）、
        scene-images（图片素材）、docs
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(r"C:\Users\余云飞\unity\somna")
OUT = Path(r"E:\ppt\Somna软著材料")

SOFTWARE_FULL = "Somna静眠VR助眠编排管理平台"
SOFTWARE_VERSION = "V1.0"

INCLUDE_DIRS = ("src", "server/src", "tools")
EXTS = {".ts", ".tsx", ".mjs", ".js"}
EXCLUDE_PARTS = {
    "node_modules", "dist", "build", ".buildtmp", "_splat_preview",
    "public", "scene-images", "docs", ".git", "coverage",
}

LINES_PER_PAGE = 50
FRONT_PAGES = 30
BACK_PAGES = 30
MAX_UNITS = 130        # 130×3.5pt ≈ 455pt，留出余量确保不折行
LINE_PT = 14.7         # 50×14.7=735 ≤ 742.7，51 行放不下 → 每页正好 50 行


def units(text: str) -> int:
    return sum(2 if ord(ch) > 0x2E7F else 1 for ch in text)


def hard_wrap(line: str, limit: int = MAX_UNITS) -> list[str]:
    """按显示宽度硬折行，超宽的地方切开，保证 Word 侧不再折。"""
    line = line.replace("\t", "    ").rstrip()
    if not line:
        return [""]
    if units(line) <= limit:
        return [line]
    out, buf, width = [], [], 0
    for ch in line:
        w = 2 if ord(ch) > 0x2E7F else 1
        if width + w > limit:
            out.append("".join(buf))
            buf, width = ["    "], 4          # 续行缩进 4 空格，便于辨认
        buf.append(ch)
        width += w
    if buf:
        out.append("".join(buf))
    return out


def collect() -> list[tuple[str, list[str]]]:
    files: list[tuple[str, list[str]]] = []
    for d in INCLUDE_DIRS:
        base = ROOT / d
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file() or p.suffix not in EXTS:
                continue
            if any(part in EXCLUDE_PARTS for part in p.parts):
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if not text.strip():
                continue
            rel = p.relative_to(ROOT).as_posix()
            physical: list[str] = []
            for raw in text.splitlines():
                physical.extend(hard_wrap(raw))
            files.append((rel, physical))
    return files


def page_setup(doc: Document) -> None:
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.top_margin, s.bottom_margin = Cm(2.0), Cm(1.5)
    s.left_margin, s.right_margin = Cm(1.5), Cm(1.5)

    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal.font.size = Pt(7)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    pf = normal.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(LINE_PT)

    hp = s.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = hp.add_run(f"{SOFTWARE_FULL}{SOFTWARE_VERSION}")
    run.font.size = Pt(9)
    run.font.name = "宋体"

    fp = s.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run()
    for tag, attrs in (("w:fldChar", {"w:fldCharType": "begin"}),
                       ("w:instrText", None),
                       ("w:fldChar", {"w:fldCharType": "end"})):
        el = OxmlElement(tag)
        for k, v in (attrs or {}).items():
            el.set(qn(k), v)
        if tag == "w:instrText":
            el.set(qn("xml:space"), "preserve")
            el.text = " PAGE "
        r._r.append(el)
    r.font.size = Pt(9)


def build() -> tuple[Path, int, int]:
    files = collect()
    flat: list[str] = []
    for rel, lines in files:
        flat.append(f"// ===== {rel} =====")
        flat.extend(lines)

    total_lines = len(flat)
    total_pages = (total_lines + LINES_PER_PAGE - 1) // LINES_PER_PAGE

    need = (FRONT_PAGES + BACK_PAGES) * LINES_PER_PAGE
    if total_lines > need:
        front = flat[: FRONT_PAGES * LINES_PER_PAGE]
        back = flat[-BACK_PAGES * LINES_PER_PAGE:]
    else:
        front, back = flat, []

    doc = Document()
    page_setup(doc)

    def emit(lines: list[str]) -> None:
        for line in lines:
            p = doc.add_paragraph()
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            p.paragraph_format.line_spacing = Pt(LINE_PT)
            run = p.add_run(line if line.strip() else " ")
            run.font.size = Pt(7)
            run.font.name = "宋体"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

    emit(front)
    if back:
        # 两段之间不插说明行：一行说明会把 3000 行顶成 3001 行、页数变 61
        emit(back)

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"02-源程序-{SOFTWARE_FULL}{SOFTWARE_VERSION}.docx"
    doc.save(str(path))
    return path, total_lines, total_pages


def main() -> None:
    path, lines, pages = build()
    files = collect()
    print("  代码文件：%d 个" % len(files))
    print("  折行后总行数：%d 行，折合 %d 页（提交前 %d 页 + 后 %d 页）" % (
        lines, pages, FRONT_PAGES, BACK_PAGES))
    print("  已生成 %s" % path.name)


if __name__ == "__main__":
    main()
