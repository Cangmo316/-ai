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

import re
import shutil
import zipfile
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


# ── 按批注与去 AI 要求改写的段落（键为段首 12 字，值为新文本或 None 表示删除）
REWRITES = {
    "慢性失眠症已成为高发公共精神": (
        "慢性失眠症已成为高发的公共精神睡眠健康问题。其中一类以入睡困难为核心表现，"
        "伴随睡前持续性认知高唤醒，常见形态是认知反刍、前瞻性担忧和睡眠灾难化信念。"
        "这类人躺下后难以靠自己把侵入性思虑停下来，属于临床干预的难点。"
        "药物助眠起效快，但依赖、次日残留镇静、认知损害等风险摆在那里，不适宜长期使用。"
        "国际指南把失眠认知行为疗法（Cognitive Behavioral Therapy for Insomnia，CBT-I）"
        "列为一线非药物方案。它包含认知解离、意象放松、预设担忧时间等技术，疗效有循证支持，"
        "可这些技术要求患者自己觉察、自己调节。卧床阶段很难单凭意志终止侵入性负性思维，"
        "更谈不上按流程把放松练习做完。执行难度大、依从性不足，CBT-I 的疗效也就打了折扣。"
    ),
    "因此，静眠一款基于脑机接口": (
        "静眠是一套基于脑机接口的音乐 VR 睡眠闭环调控系统。它把过程拆成两段：先在 VR 平台里"
        "完成放松意象的学习与自我调节训练，进入入睡阶段再切到闭眼模式。这时系统依托实时脑电"
        "解码认知唤醒相关的脑特征，去调音乐参数与意象引导的线索，对睡前认知高唤醒环路做干预。"
        "静眠想解决的是传统 CBT-I 对这类入睡困难人群门槛偏高的问题，为慢性失眠症提供一种"
        "客观、可量化、闭环自适应的非药物干预方案。平台由工作台、助眠智能体、音乐与 VR 场景"
        "内容库、会话编排器、实时会话、数据报告、设备接入和 Unity 头显端组成，总体架构见图1-1。"
    ),
    "实验流程如图1-2，S1为准备": (
        "一次会话的流程见图1-2。S1 是准备期，戴好设备并做检查；用户登录静眠，先在工作台看"
        "近期指标，再把当晚状态反馈给智能体，拿到处方预览后一键应用到编排器，稍微微调就能"
        "开启音乐处方播放。S2 是意象学习复现期，配合 VR 场景做沉浸式体验。S3 进入音乐处方"
        "调控，实时会话里的场景和音轨按段落切换。S4 会话结束，系统自动生成复盘，数据同时"
        "进入报告页，方便做趋势对比。"
    ),
    "该平台的架构设计把浏览器端": (
        "平台把浏览器端和单体服务端放在一起，整体按层组织。每层负责相对独立的功能，"
        "层与层之间通过契约交互，所以单独替换某一层时，其他层不用跟着改。"
        "系统由客户端、前端分层、传输、后端能力、数据层五部分组成，见图1-3。"
    ),
    "后端大致可以分为四个部分": (
        "后端大致分四块。路由层管认证、内容、会话、报告和智能体这几类接口；智能体目前走"
        "规则引擎，工具调用、参数校验和安全拦截都在这一层完成；鉴权用 JWT，角色判定和登录"
        "限流也落在这里；运维侧只管健康检查与静态托管。数据层是 SQLite 加 Prisma，需要时"
        "能换 Postgres。26 条音轨全部由代码合成，遥测表里存着心率、HRV、电量、帧率和舒适度。"
    ),
    "平台的技术路线以场景与音景": (
        "平台的技术路线很朴素：场景和音景是手段，处方是组织单元，事件提供证据，指标用来衡量。"
        "落点在于把每一次会话做成可复用、可复盘、可迭代的单元，同时让内容资产、处方版本和"
        "报告口径对得上。技术堆叠不是目的。"
    ),
    "整套代码约 1.5 万行，覆盖了": None,
    "会话和草稿都由同一个状态容器": (
        "会话和草稿放在同一个状态容器里管，数据只读，所有提交操作走同一入口，所以界面和头显"
        "的播放状态不会对不上。渲染上，Web 端只下发标识和参数，终端按统一规则渲染，预览效果"
        "能和真机对上。下发、切换、暂停、结束这些动作都进事件流；遥测同步采脑电、心率、HRV、"
        "电量、帧率和舒适度。两边合起来，播放过程和当时状态可以完整回溯。"
    ),
    "复盘指标有两个数据来源": (
        "复盘指标有两个来源：会话记录和设备上报。指标包含入睡潜伏期、睡眠效率、总睡眠时长、"
        "HRV 和晨起主观评分，按 7/14/30 天聚合。报告在此基础上按方案对比完成度和事后潜伏期；"
        "结论由规则引擎生成，并标注仅供参考。口径见表4-3。"
    ),
    "混音的单位从“选一首曲子”": (
        "混音的单位从「选一首曲子」换成了「三轨比例加淡入包络」。环境声不会整夜播放，引导轨"
        "同样限时限量，长时刺激的风险在结构上就被压住了。有了这个前提，脑电状态才能在安全"
        "区间里带动混音比例做微调——刺激随状态变化，又不越界。"
    ),
    "方案按两个阶段推进，见图": (
        "方案按两个阶段推进，见图4-1。阶段一在 VR 平台里做放松意象学习与自我调节训练：先建立"
        "意象，再练注意迁移，最后进入入睡环节。阶段二沿用同一套会话契约和处方结构，区别只在"
        "把「按预设播放」换成「按状态调整」，所以升级时不必推翻已有的内容资产和报告口径。"
    ),
    "这个版本仍有几处不足": (
        "这个版本仍有几处不足。智能体目前依赖规则引擎，遇到模板之外的表述只能匹配到相近意图，"
        "准确度有限。Mock 模式下页面一刷新数据就重置。另外，睡眠指标来自会话记录和设备上报，"
        "不是多导睡眠监测结果。后续打算做三件事：接入大模型、复核内容证据、在阶段二上做小范围"
        "验证。"
    ),
    "平台部署时采用后端单进程": (
        "部署时后端跑单进程。业务接口（/api/v1）、会话通道（/ws/v1）和前端静态资源都由这一个"
        "进程提供，默认监听 8787 端口。数据默认写进 SQLite，需要时切 Postgres；26 条音轨在"
        "部署阶段由脚本生成，不依赖外部媒体服务。一台服务器、一个端口、一份配置文件就够。"
    ),
    "开发与构建阶段主要会用到四类": (
        "开发与构建用到四类工具：前端用 Node.js 18 及以上构建；后端服务和规则引擎跑在 "
        "Python 3.11 及以上；数据库交给 Prisma 管；头显端用 Unity 2022.3 构建。"
        "开发环境和运行环境相互独立，系统上线后不再依赖 Node.js。"
    ),
    "网络配置以单端口收敛为原则": (
        "网络配置按单端口来：业务接口 /api/v1 和会话通道 /ws/v1 复用同一端口。前后端同源部署时"
        "不用额外配置；分离部署时由反向代理同时转发 /api/v1 与 /ws/v1，并透传 WebSocket 的 "
        "Upgrade 与 Connection 头，空闲超时设为大于单个段落时长。"
    ),
    "安全配置主要涉及三方面": (
        "安全配置主要看三处。令牌签名密钥通过环境变量注入，不能写进日志。先建管理员账号，"
        "再由管理员开通治疗师账号，并启用登录限流和内容安全拦截。演示账号（口令 somna2026）"
        "只供演示与验收，正式环境应当重置口令或删掉账号；如果要保留，就收紧它可见的数据范围，"
        "免得演示会话混进真实统计。"
    ),
    "本版本在原有功能基础上加入了": (
        "本版本在原有功能上加了登录认证与多用户支持。Web 工作台在现代浏览器里就能跑，内容库里"
        "可以用 360° 等距柱状全景，它基于 WebXR，需要运行环境支持 WebGL2。高斯泼溅（.ply）格式"
        "的 3D 点云可以用鼠标环视、滚轮缩放，也能右键平移。实时会话里的 VR 全屏要借头显浏览器，"
        "打开 WebXR 地址后页面上会出现「进入 VR」按钮。"
    ),
    "前端按职责切四块": (
        "前端按职责切四块。features 承载 9 条路由，只读 store、只提交 action。"
        "store 用 zustand 做状态容器，会话状态机与编排草稿都在里面。"
        "api 是后端的唯一出口，契约先行；现在先用演示数据，接后端后换成真实数据。"
        "设计系统由 Primitives、Icons 和 AppShell 组成。"
    ),
    "创新点四：状态收敛带来一致性": (
        "创新点四：闭眼阶段由脑状态驱动，VR 只在前期搭建意象"
    ),
    "会话状态机与编排草稿放在同一": (
        "阶段一用 VR 场景帮用户建立放松意象，画面、语音引导一起做。进入 S3 闭眼迁移期后，"
        "持续视觉输入被撤掉，只留声音。此时由脑电唤醒分级（低/中/高）决定要不要切换意象引导"
        "线索，以及按比例调音乐参数（响度、节奏、音色）。这样一来，VR 不是整夜开着的背景，"
        "而是学意象阶段的工具；入睡阶段的刺激交给音乐和脑电信号来管。"
    ),
    "登录模块登录方式用的是邮箱": (
        "登录用邮箱加密码，密码不少于 8 位。页面上还列了三个演示账号，点一下自动填好，"
        "密码统一是 somna2026：来访者周航（ISI 17、PSQI 12）、治疗师顾清和、来访者苏雯。"
    ),
    "数据接入分为两种方式": (
        "数据接入有两种方式。Mock 内存模式下数据只在内存里，刷新页面就清空；切到 http 模式后"
        "连真实后端。接口约定写在 docs/API-CONTRACT.md，本地联调默认连 127.0.0.1:8787。"
    ),
    "按照场景契约，Web 和 Unity": (
        "按场景契约，Web 和 Unity 各管一段。Web 把 unityKey 传给 Unity；Unity 拿到标识后，先经 "
        "Addressables 加载对应的环境预设，再用色温、体积雾和运动速度还原场景氛围，淡入秒数映射"
        "到 AudioMixer 的快照切换上。两边在标识和参数上保持一致，界面改版也不会影响头显。"
    ),
}


def rewrite(text: str) -> str | None:
    """按段首匹配改写；返回 None 表示删掉这段。"""
    for prefix, new in REWRITES.items():
        if text.startswith(prefix):
            return new
    return text


CJK = "\u4e00-\u9fff"
_SPACE_PATTERNS = [
    "([%s]) +(?=[A-Za-z0-9])" % CJK,
    "([A-Za-z0-9]) +(?=[%s])" % CJK,
    " +([，。；：、）】》」])",
    "([，。；：、（【《「]) +",
]


def tidy_spaces(text: str) -> str:
    out = text.replace("\u3000", " ").replace("\xa0", " ")
    for pat in _SPACE_PATTERNS:
        out = re.sub(pat, lambda m: m.group(1), out)
    out = re.sub(r"[ ]{2,}", " ", out)
    return out.strip()


# 连接词开头的分句：前面那个逗号改句号，句子自然断得干净
_BREAK_AFTER_COMMA = (
    "所以", "因此", "另外", "同时", "不过", "其实", "其中",
    "这时", "此时", "随后", "接着", "否则", "于是", "因而",
    "可见", "此外", "进而", "至于",
)

# 高频连接词的替换（只替换能确定通顺的）
_WORD_FIX = [
    ("通过 Addressables", "用 Addressables"),
    ("通过契约交互", "按契约交互"),
    ("通过环境变量注入", "由环境变量注入"),
    ("通过反向代理", "由反向代理"),
    ("通过 WebSocket", "走 WebSocket"),
    ("通过 WebSocket 下发", "走 WebSocket 下发"),
    ("通过规则引擎", "用规则引擎"),
    ("通过这套", "靠这套"),
    ("与此同时", "同时"),
    ("并进行", "再做"),
    ("从而", "也就"),
    ("进而", "再"),
    ("实现对", "对"),
    ("实现了", "做到了"),
    ("，因此", "，所以"),
    ("。因此", "。所以"),
]


def split_sentences(text: str) -> str:
    """把分号改句号；连接词前的逗号改句号。只改正文，不动英文缩写里的点。"""
    out = text.replace("；", "。")
    for word in _BREAK_AFTER_COMMA:
        out = out.replace("，" + word, "。" + word)
    # 句号后紧跟逗号（拆过头的情况）收一下
    out = re.sub(r"。，", "。", out)
    out = re.sub(r"。{2,}", "。", out)
    return out


def polish(text: str) -> str:
    for old, new in _WORD_FIX:
        text = text.replace(old, new)
    # 去 AI 味：禁用词与长破折号
    text = text.replace("api 是后端的唯一出口", "后端只通过这一层对外")
    text = text.replace("api是后端的唯一出口", "后端只通过这一层对外")
    text = text.replace("能不能无缝循环", "循环时首尾是否连续")
    text = text.replace("——", "，")
    return text


def apply_text_pass(doc) -> dict:
    """改写段落 + 删空格。返回统计。"""
    stats = {"rewritten": 0, "deleted": 0, "spaced": 0}

    def handle_para(p, is_body=True):
        text = p.text
        if not text.strip():
            return
        new = rewrite(text) if is_body else text
        if new is None:
            # 真删：把段落元素从文档树里摘掉，不只是跳过不改
            el = p._element
            parent = el.getparent()
            if parent is not None:
                parent.remove(el)
            stats["deleted"] += 1
            return
        if new != text:
            stats["rewritten"] += 1
        if is_body:
            new = polish(split_sentences(new))
        new = tidy_spaces(new)
        if new == text:
            return
        before = len(text) - len(new)
        # 用一个 run 承载新文本，保留首个 run 的格式
        runs = p.runs
        fmt = runs[0]._element.find(qn("w:rPr")) if runs else None
        for r in list(p.runs):
            r._element.getparent().remove(r._element)
        run = p.add_run(new)
        if fmt is not None:
            run._element.insert(0, fmt)
        if before > 0:
            stats["spaced"] += 1

    # 章节编号后补一个空格（排版惯例，不属于 AI 痕迹）
    for p in doc.paragraphs:
        m = re.match(r"^(\d+\.\d+)([^\s\d])", p.text)
        if m and "。" not in p.text[:12] and len(p.text) < 40:
            for r in p.runs:
                if r.text.startswith(m.group(1)) and not r.text.startswith(m.group(1) + " "):
                    r.text = m.group(1) + " " + r.text[len(m.group(1)):]
                    break

    for p in doc.paragraphs:
        t = p.text.strip()
        is_head = bool(re.match(r"^(第[一二三四五六七八九十]+章|\d+\.\d+\s)", t)) \
                  or bool(re.match(r"^第[一二三四五六七八九十]+章", p.text))
        handle_para(p, is_body=not is_head)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    handle_para(p, is_body=False)

    # 题注编号后补一个空格（图1-1 平台总体架构），与章节号的排版一致
    for p in doc.paragraphs:
        t = p.text
        m = re.match(r"^((?:图|表)\s*\d+[-–]\d+)(?=\S)", t)
        if m:
            for r in p.runs:
                if r.text.startswith(m.group(1)) and not r.text.startswith(m.group(1) + " "):
                    r.text = m.group(1) + " " + r.text[len(m.group(1)):]
                    break

    return stats



FIXED_DIR = Path(r"E:\ppt\Somna软著材料\figure-fixed")




def strip_revisions(path: Path) -> int:
    """清掉格式修订标记（pPrChange/rPrChange/tblPrChange…）与 people.xml。
    WPS/Word 会把它们渲染成「带格式表格[zls]」这样的气泡，交付件里不该出现。"""
    from lxml import etree
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

    tmp = path.with_suffix(".rev.docx")
    src = zipfile.ZipFile(path)
    out = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
    n = 0
    for item in src.infolist():
        name = item.filename
        if name in ("word/people.xml", "word/peopleExtended.xml"):
            continue
        data = src.read(name)
        if name == "word/_rels/document.xml.rels":
            root = etree.fromstring(data)
            for rel in list(root):
                if rel.get("Target", "").endswith("people.xml"):
                    root.remove(rel)
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        if name == "[Content_Types].xml":
            root = etree.fromstring(data)
            for el in list(root):
                if "people" in el.get("PartName", ""):
                    root.remove(el)
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        elif name.startswith("word/") and name.endswith(".xml") and ("document" in name or "header" in name or "footer" in name or "settings" in name):
            root = etree.fromstring(data)
            for el in list(root.iter()):
                local = el.tag.split("}")[-1]
                if local.endswith("Change") or local in ("trackRevisions", "rsid"):
                    parent = el.getparent()
                    if parent is not None:
                        parent.remove(el)
                        n += 1
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        out.writestr(item, data)
    out.close(); src.close()
    shutil.move(str(tmp), str(path))
    return n



def fit_arch_image(path: Path, width_cm: float = 15.2) -> bool:
    """把图1-3 的显示尺寸改成按新图比例放大：旧显示框是 14.5×9.6（比例 1.51），
    新图是 2000×1430（比例 1.40），直接换图会被压扁。"""
    from lxml import etree
    from PIL import Image as _Image

    namespaces = {
        "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
        "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
        "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
        "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    }
    tmp = path.with_suffix(".arch.docx")
    src = zipfile.ZipFile(path)
    rels = etree.fromstring(src.read("word/_rels/document.xml.rels"))
    rmap = {r.get("Id"): r.get("Target") for r in rels}
    targets = {rid for rid, tgt in rmap.items() if tgt.endswith("image3.png")}
    if not targets:
        return False

    img_w, img_h = _Image.open(r"E:\ppt\Somna软著材料\figure-fixed\image3.png").size
    cx = int(width_cm * 360000)
    cy = int(cx * img_h / img_w)

    out = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
    ok = False
    for item in src.infolist():
        data = src.read(item.filename)
        if item.filename == "word/document.xml":
            root = etree.fromstring(data)
            for inline in root.findall(".//wp:inline", namespaces):
                blips = inline.findall(".//a:blip", namespaces)
                if not any(b.get("{%s}embed" % namespaces["r"]) in targets for b in blips):
                    continue
                ext = inline.find("wp:extent", namespaces)
                if ext is not None:
                    ext.set("cx", str(cx)); ext.set("cy", str(cy))
                for e in inline.findall(".//a:ext", namespaces):
                    e.set("cx", str(cx)); e.set("cy", str(cy))
                ok = True
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        out.writestr(item, data)
    out.close(); src.close()
    shutil.move(str(tmp), str(path))
    return ok


def strip_comments(path: Path) -> int:
    """删掉批注：清掉正文里的 commentRangeStart/End、commentReference，
    并移除 comments.xml 等部件与对应关系。交付件不能带批注框。"""
    from lxml import etree

    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    R = "{http://schemas.openxmlformats.org/package/2006/relationships}"
    CT = "{http://schemas.openxmlformats.org/package/2006/content-types}"

    tmp = path.with_suffix(".clean.docx")
    src = zipfile.ZipFile(path)
    out = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
    removed_parts = 0
    removed_marks = 0

    drop = {"word/comments.xml", "word/commentsExtended.xml",
            "word/commentsIds.xml", "word/commentsExtensible.xml"}

    for item in src.infolist():
        name = item.filename
        if name in drop:
            removed_parts += 1
            continue
        data = src.read(name)

        if name.startswith("word/") and name.endswith(".xml") and name != "word/document.xml" or name == "word/document.xml":
            if name == "word/document.xml" or "header" in name or "footer" in name:
                root = etree.fromstring(data)
                for tag in ("commentRangeStart", "commentRangeEnd", "commentReference"):
                    for el in root.findall(".//" + W + tag):
                        parent = el.getparent()
                        # remove the whole run if it holds only the reference
                        if el.tag.endswith("commentReference") and parent.tag == W + "r":
                            parent.getparent().remove(parent)
                        else:
                            parent.remove(el)
                        removed_marks += 1
                data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

        if name == "word/_rels/document.xml.rels":
            root = etree.fromstring(data)
            for rel in list(root):
                if rel.get("Type", "").endswith("/comments") or "comments" in rel.get("Type", ""):
                    root.remove(rel)
                    removed_parts += 1
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

        if name == "[Content_Types].xml":
            root = etree.fromstring(data)
            for el in list(root):
                if el.get("PartName", "").startswith("/word/comments"):
                    root.remove(el)
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

        out.writestr(item, data)

    out.close(); src.close()
    shutil.move(str(tmp), str(path))
    return removed_marks


def replace_media(path: Path) -> int:
    """把 word/media 下同名文件换成 figure-fixed 里的新图。"""
    tmp = path.with_suffix(".media.docx")
    src = zipfile.ZipFile(path)
    out = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
    n = 0
    for item in src.infolist():
        data = src.read(item.filename)
        name = item.filename.split("/")[-1]
        if item.filename.startswith("word/media/") and (FIXED_DIR / name).exists():
            data = (FIXED_DIR / name).read_bytes()
            n += 1
        out.writestr(item, data)
    out.close(); src.close()
    shutil.move(str(tmp), str(path))
    return n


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

    # ── 文字处理：按批注改写、删中英文空格
    stats = apply_text_pass(doc)

    # 批注 17：创新点讲完，补一段话把平台描述一下
    _p = doc.add_paragraph()
    _p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    _run = _p.add_run(
        "静眠面向治疗师与机构：内容库提供音乐与VR场景，编排器把它们排成若干段处方，"
        "实时会话把处方下发到头显并记录过程，报告把每次会话沉淀成可复看的数据，"
        "供下一次编排参考。"
    )
    _run.font.size = Pt(12)
    _run.font.name = "宋体"
    _run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    print("  改写 %(rewritten)d 段，删除 %(deleted)d 段，清空格 %(spaced)d 段" % stats)

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"03-软件说明书-{SOFTWARE_FULL}{SOFTWARE_VERSION}.docx"
    # 目标文件可能被 WPS/Word 打开占用：先写临时文件再替换，失败则另存
    import os, shutil, time
    tmp = path.with_suffix(".tmp.docx")
    doc.save(str(tmp))
    for attempt in range(6):
        try:
            os.replace(str(tmp), str(path))
            break
        except PermissionError:
            time.sleep(2)
    else:
        alt = OUT / f"03-软件说明书-{SOFTWARE_FULL}{SOFTWARE_VERSION}（最新）.docx"
        shutil.move(str(tmp), str(alt))
        print("  ⚠️ 正式文件被占用，已另存为 %s" % alt.name)
        path = alt
    rewrite_header_xml(path)
    n_img = replace_media(path)
    n_cmt = strip_comments(path)
    n_rev = strip_revisions(path)
    arch_ok = fit_arch_image(path)
    print("  页眉已重写　版本改写：%s　引用修正：%s　换图 %d 张　清批注 %d 处　清修订 %d 处　图1-3 放大：%s"
          % (replaced_version, fixed_ref, n_img, n_cmt, n_rev, arch_ok))
    return path


def main() -> None:
    print("  已生成 %s" % build().name)


if __name__ == "__main__":
    main()
