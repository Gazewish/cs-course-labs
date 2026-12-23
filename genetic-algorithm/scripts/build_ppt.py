from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

BASE_DIR = Path(r"D:\Antigravity\遗传算法实验")
FIG_DIR = BASE_DIR / "figures"
OUT_PPTX = BASE_DIR / "遗传算法实验汇报_全4课时.pptx"

# Cohesive Academic-Tech Palette
C_NAVY = RGBColor(27, 54, 93)
C_DARK_NAVY = RGBColor(15, 29, 54)
C_TEAL = RGBColor(13, 148, 136)
C_LIGHT_TEAL = RGBColor(204, 251, 241)
C_BLUE = RGBColor(37, 99, 235)
C_LIGHT_BLUE = RGBColor(219, 234, 254)
C_RED = RGBColor(220, 38, 38)
C_LIGHT_RED = RGBColor(254, 226, 226)
C_AMBER = RGBColor(217, 119, 6)
C_LIGHT_AMBER = RGBColor(254, 243, 199)
C_PURPLE = RGBColor(124, 58, 237)
C_BG = RGBColor(248, 250, 252)
C_WHITE = RGBColor(255, 255, 255)
C_TEXT = RGBColor(30, 41, 59)
C_MUTED = RGBColor(100, 116, 139)
C_BORDER = RGBColor(203, 213, 225)

FONT_CN = "微软雅黑"
FONT_CODE = "Consolas"
TOTAL_SLIDES = 14


def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill=None, line=None, line_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        sh.adjustments[0] = 0.06
    if fill is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    else:
        sh.fill.background()
    if line is not None:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    return sh


def add_textbox(slide, x, y, w, h, text="", size=14, bold=False, color=C_TEXT, align=PP_ALIGN.LEFT, font_name=FONT_CN, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=13.5, color=C_TEXT, space_after=6):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.2
        if isinstance(item, tuple):
            lead, body = item
            r1 = p.add_run()
            r1.text = lead
            r1.font.name = FONT_CN
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = C_NAVY
            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT_CN
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = item
            r.font.name = FONT_CN
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tb


def add_picture_fit(slide, img_path: Path, box_x, box_y, box_w, box_h):
    """Fit image inside bounding box while preserving exact aspect ratio."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = box_w / box_h
    if ratio >= box_ratio:
        w = box_w
        h = box_w / ratio
    else:
        h = box_h
        w = box_h * ratio
    x = box_x + (box_w - w) / 2
    y = box_y + (box_h - h) / 2
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_header(slide, tag, tag_color, title, subtitle, page_num):
    set_bg(slide, C_BG)
    # Top accent bar
    add_rect(slide, 0, 0, 13.333, 0.08, fill=C_NAVY)
    add_rect(slide, 0, 0, 3.4, 0.08, fill=tag_color)
    # White header band
    add_rect(slide, 0, 0.08, 13.333, 1.02, fill=C_WHITE)
    add_rect(slide, 0, 1.10, 13.333, 0.015, fill=C_BORDER)
    # Tag pill
    pill = add_rect(slide, 0.45, 0.22, 1.48, 0.34, fill=tag_color, rounded=True)
    pill.adjustments[0] = 0.45
    add_textbox(slide, 0.45, 0.22, 1.48, 0.34, tag, size=11, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    # Title & subtitle
    add_textbox(slide, 2.08, 0.16, 9.8, 0.48, title, size=23, bold=True, color=C_NAVY)
    add_textbox(slide, 2.08, 0.64, 9.8, 0.36, subtitle, size=12, color=C_MUTED)
    # Page indicator
    add_textbox(slide, 12.0, 0.30, 0.9, 0.4, f"{page_num:02d} / {TOTAL_SLIDES:02d}", size=12, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT)
    # Subtle footer
    add_textbox(slide, 0.45, 7.16, 8.0, 0.26, "人工智能导论 · 遗传算法实验汇报（NetLogo 7.0.4）", size=9.5, color=C_MUTED)


def add_table(slide, x, y, w, h, headers, rows, font_size=11, col_widths=None, highlight_last=False):
    shape = slide.shapes.add_table(1 + len(rows), len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)
    for j, htxt in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_CN
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for i, rdata in enumerate(rows):
        is_last = highlight_last and (i == len(rows) - 1)
        for j, val in enumerate(rdata):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            if is_last:
                cell.fill.fore_color.rgb = C_LIGHT_TEAL
            else:
                cell.fill.fore_color.rgb = C_WHITE if i % 2 == 0 else RGBColor(241, 245, 249)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_CN
            r.font.size = Pt(font_size)
            r.font.bold = (j == 0 or is_last)
            if "未收敛" in str(val):
                r.font.color.rgb = C_RED
                r.font.bold = True
            elif is_last:
                r.font.color.rgb = C_NAVY
            else:
                r.font.color.rgb = C_TEXT
    return tbl


def set_notes(slide, text):
    notes = slide.notes_slide
    notes.notes_text_frame.text = text


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Cover
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_bg(s, C_DARK_NAVY)
    # Decorative geometric accent bands
    add_rect(s, 0, 0, 0.22, 7.5, fill=C_TEAL)
    add_rect(s, 9.6, 0, 3.733, 7.5, fill=C_NAVY)
    add_rect(s, 9.6, 0, 0.04, 7.5, fill=C_TEAL)

    # Course badge
    badge = add_rect(s, 0.9, 0.95, 3.25, 0.44, fill=C_TEAL, rounded=True)
    badge.adjustments[0] = 0.45
    add_textbox(s, 0.9, 0.95, 3.25, 0.44, "人工智能导论 · 实验三综合汇报", size=13, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Main Title
    add_textbox(s, 0.88, 1.75, 8.4, 1.15, "遗传算法实验汇报", size=46, bold=True, color=C_WHITE)
    add_textbox(s, 0.88, 2.88, 8.4, 0.72, "—— 从随机中筛出好的（第 1～4 课时全流程实测）", size=22, bold=True, color=RGBColor(94, 234, 212))
    add_rect(s, 0.9, 3.72, 2.2, 0.06, fill=C_AMBER)

    add_textbox(
        s, 0.9, 4.05, 8.2, 1.0,
        "基于 NetLogo 7.0.4 平台完整复现与拓展：\n猴子敲键盘 → 编码与适应度分离 → 三大算子控参 → 20 城市 TSP 调参优化",
        size=15, color=RGBColor(203, 213, 225)
    )

    # Presenter info block
    add_rect(s, 0.9, 5.45, 7.8, 1.25, fill=RGBColor(22, 42, 74), line=RGBColor(51, 78, 118), line_pt=1.0, rounded=True)
    add_textbox(s, 1.15, 5.62, 7.3, 0.95, "汇报人 / 小组：______________________    学号：______________\n实验平台：NetLogo 7.0.4（BehaviorSpace 真实批量实测）    日期：2026 年 11 月", size=13.5, color=RGBColor(226, 232, 240))

    # Right column: 4-lesson highlight pills
    cards_cover = [
        ("01", "进化直觉", "L=28 仅需 113 代\n破解 10^40 穷举", C_BLUE),
        ("02", "编码与适应度", "A/B/C 三项全改造\n主循环零改动", C_TEAL),
        ("03", "三大核心算子", "变异率 U 型规律\n利用与探索平衡", C_AMBER),
        ("04", "TSP 调参挑战", "最优路径 127.47\n优于参考值 131", C_RED),
    ]
    cy = 1.05
    for num, ttl, desc, col in cards_cover:
        add_rect(s, 10.05, cy, 2.85, 1.28, fill=RGBColor(22, 42, 74), line=col, line_pt=1.5, rounded=True)
        nb = add_rect(s, 10.22, cy + 0.18, 0.56, 0.42, fill=col, rounded=True)
        nb.adjustments[0] = 0.25
        add_textbox(s, 10.22, cy + 0.18, 0.56, 0.42, num, size=14, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s, 10.90, cy + 0.16, 1.85, 0.42, ttl, size=15, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s, 10.22, cy + 0.66, 2.55, 0.56, desc, size=11.5, color=RGBColor(203, 213, 225))
        cy += 1.48

    set_notes(s, "各位老师、同学大家好！今天我汇报《人工智能导论》实验三——遗传算法全 4 课时的完整实验成果。我们基于 NetLogo 7.0.4 平台完成了全部 5 个模型搭建与 20 组 BehaviorSpace 批量实验，围绕“从随机中筛出好的”这条主线，依次完成猴子敲键盘进化验证、适应度函数三项改造、三大算子控制变量分析，以及 20 城市旅行商问题调参挑战。")

    # =========================================================================
    # SLIDE 2: Overview & 4-Lesson Roadmap
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "实验总览", C_NAVY, "四课时递进主线与实验产出全景", "从零基础直觉建立到复杂组合优化实战，全部结论基于 NetLogo 7.0.4 真实运行数据", 2)

    roadmap = [
        ("第 1 课时", "进化直觉：猴子敲键盘", C_BLUE,
         [("模型搭建：", "补全 3 处关键填空并修复控件冲突"),
          ("核心实验：", "目标串长度 L=2/5/11/28 对比"),
          ("核心发现：", "搜索空间暴涨 10^37 倍，收敛仅近线性增至 113 代"),
          ("产出：", "实验记录表（一）+ 思考题 1/2")]),
        ("第 2 课时", "编码与适应度函数分离", C_TEAL,
         [("换目标验证：", "合法串收敛 vs 含数字串卡死 10/14"),
          ("三项改造：", "A 回文串 / B 5A3E / C 位置加权全实测"),
          ("核心发现：", "主循环进化框架不变，换适应度即解新问题"),
          ("产出：", "3 套改造模型 + 完整对比记录")]),
        ("第 3 课时", "三大算子与控制变量实验", C_AMBER,
         [("流程标注：", "① 选择 ② 交叉 ③ 变异 + 精英保留"),
          ("控参实验：", "变异率 / 交叉率 / 种群规模三组对照"),
          ("核心发现：", "变异率呈 U 型曲线，两端失灵揭示利用与探索权衡"),
          ("产出：", "实验记录表（二）（三）（四）")]),
        ("第 4 课时", "综合实践：20 城市 TSP", C_RED,
         [("专属编码：", "20 城排列编码 + OX 顺序交叉 + 交换变异"),
          ("三轮调参：", "种群 → 变异 → 交叉逐轮寻优再组合"),
          ("突破成果：", "最优闭环 127.47（优于参考值 131），降幅 10.3%"),
          ("产出：", "调参记录表 + 半页报告 + 1 分钟汇报")]),
    ]

    x_start = 0.45
    card_w = 2.96
    gap = 0.20
    for i, (lesson, ttl, col, bullets) in enumerate(roadmap):
        cx = x_start + i * (card_w + gap)
        add_rect(s, cx, 1.40, card_w, 4.45, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
        add_rect(s, cx, 1.40, card_w, 0.62, fill=col, rounded=False)
        add_textbox(s, cx + 0.14, 1.46, card_w - 0.28, 0.26, lesson, size=11, bold=True, color=RGBColor(240, 253, 250))
        add_textbox(s, cx + 0.14, 1.69, card_w - 0.28, 0.30, ttl, size=14, bold=True, color=C_WHITE)
        add_bullets(s, cx + 0.12, 2.15, card_w - 0.24, 3.55, bullets, size=12.2, space_after=9)

    # Bottom summary banner
    add_rect(s, 0.45, 6.08, 12.43, 0.92, fill=C_NAVY, rounded=True)
    stats = [
        ("5 个", "完整可运行 .nlogox 模型"),
        ("20 组", "BehaviorSpace 批量实验"),
        ("113.0 代", "28 位目标串平均收敛代数"),
        ("127.47", "20 城 TSP 无交叉最优闭环"),
    ]
    sw = 12.43 / 4
    for i, (big, sub) in enumerate(stats):
        sx = 0.45 + i * sw
        if i > 0:
            add_rect(s, sx, 6.24, 0.015, 0.60, fill=RGBColor(71, 85, 105))
        add_textbox(s, sx + 0.15, 6.13, sw - 0.3, 0.44, big, size=22, bold=True, color=RGBColor(94, 234, 212), align=PP_ALIGN.CENTER)
        add_textbox(s, sx + 0.15, 6.58, sw - 0.3, 0.34, sub, size=11, color=RGBColor(226, 232, 240), align=PP_ALIGN.CENTER)

    set_notes(s, "这张总览图展示了 4 个课时的递进逻辑：第 1 课时建立“选择+交叉+变异”的进化直觉；第 2 课时把问题定义从算法框架里剥离出来，理解编码与适应度分离；第 3 课时通过控制变量定量分析参数如何影响利用与探索的平衡；第 4 课时迁移到经典的旅行商组合优化问题，通过三轮调参拿到 127.47 的全局无交叉最优路线。")

    # =========================================================================
    # SLIDE 3: Lesson 1 - Problem Setup & 3 Code Blanks
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "第 1 课时", C_BLUE, "猴子敲键盘模型：从天文穷举到百代收敛", "搭建 Simple GA 模型、完成 3 处关键代码填空并修正 NetLogo 控件变量冲突", 3)

    # Left: Dramatic Comparison Card
    add_rect(s, 0.45, 1.38, 5.15, 5.55, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_textbox(s, 0.68, 1.54, 4.7, 0.42, "为什么遗传算法能打败随机穷举？", size=17, bold=True, color=C_NAVY)

    # Brute force box
    add_rect(s, 0.68, 2.04, 4.7, 1.32, fill=C_LIGHT_RED, line=C_RED, line_pt=1.2, rounded=True)
    add_textbox(s, 0.85, 2.12, 4.4, 0.28, "纯随机盲搜（猴子乱敲 28 位目标串）", size=11.5, bold=True, color=C_RED)
    add_textbox(s, 0.85, 2.44, 4.4, 0.44, "27^28 ≈ 1.2 × 10^40 种可能", size=17.5, bold=True, color=C_RED)
    add_textbox(s, 0.85, 2.94, 4.4, 0.34, "即使每秒试 10 亿次，宇宙年龄内也几乎不可能碰中", size=11, color=C_TEXT)

    # GA box
    add_rect(s, 0.68, 3.52, 4.7, 1.40, fill=C_LIGHT_TEAL, line=C_TEAL, line_pt=1.2, rounded=True)
    add_textbox(s, 0.85, 3.60, 4.4, 0.28, "Simple GA（pop=100, mut=0.01, cross=0.7）", size=11.5, bold=True, color=C_TEAL)
    add_textbox(s, 0.85, 3.92, 4.4, 0.44, "实测均值仅 113.0 代（约 1.1 万次）", size=17.5, bold=True, color=C_TEAL)
    add_textbox(s, 0.85, 4.42, 4.4, 0.42, "热身短串 HELLO GA（L=8）3 次实测 42 / 26 / 67 代（均值 45.0 代）", size=11, color=C_TEXT)

    # Core principle
    add_rect(s, 0.68, 5.08, 4.7, 1.66, fill=RGBColor(241, 245, 249), rounded=True)
    add_bullets(s, 0.78, 5.16, 4.52, 1.52, [
        ("核心机制：", "累积选择而非全盘重来，逐步锁定正确字符。"),
        ("并行拼装：", "单点交叉把双亲优质片段快速拼接组合。"),
        ("保底防退化：", "精英保留使当代最优个体免变异直接存活。"),
    ], size=11.5, space_after=6)

    # Right: 3 Code Blanks + Bug Fix Card
    add_rect(s, 5.82, 1.38, 7.06, 5.55, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_textbox(s, 6.06, 1.54, 6.6, 0.42, "核心代码三处填空与工程修复", size=17, bold=True, color=C_NAVY)

    blanks = [
        ("▲ 填空 1（适应度函数 fitness）", "=",
         "map [ [a b] -> a = b ] ind target",
         "逐位比对个体与目标串对应字符，统计相同位置匹配总数"),
        ("▲ 填空 2（单点交叉 crossover）", "random (length p1 - 1)",
         "let cut 1 + random (length p1 - 1)",
         "在 1 ~ L-1 之间随机选取切点，避开首尾确保父代片段真实交换"),
        ("▲ 填空 3（终止判定 go）", "length",
         "if best-fitness = length target [ stop ]",
         "当历代最优适应度等于目标串长度时达到满分，自动收敛停止"),
    ]
    by = 2.08
    for ttl, ans, code, note in blanks:
        add_rect(s, 6.06, by, 6.58, 1.18, fill=C_BG, line=C_BORDER, line_pt=1.0, rounded=True)
        add_textbox(s, 6.20, by + 0.08, 4.2, 0.28, ttl, size=12.5, bold=True, color=C_NAVY)
        ans_pill = add_rect(s, 10.20, by + 0.08, 2.30, 0.30, fill=C_TEAL, rounded=True)
        ans_pill.adjustments[0] = 0.35
        add_textbox(s, 10.20, by + 0.08, 2.30, 0.30, ans, size=11, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, font_name=FONT_CODE, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s, 6.20, by + 0.42, 6.3, 0.32, code, size=11.5, bold=True, color=C_BLUE, font_name=FONT_CODE)
        add_textbox(s, 6.20, by + 0.76, 6.3, 0.34, note, size=11.5, color=C_MUTED)
        by += 1.28

    # Bugfix callout
    add_rect(s, 6.06, 5.96, 6.58, 0.78, fill=C_LIGHT_AMBER, line=C_AMBER, line_pt=1.2, rounded=True)
    add_textbox(
        s, 6.20, 6.03, 6.35, 0.66,
        "实操排错修复：移除了指导书原代码中 globals 与界面滑块重名的 4 个变量，并删除 setup 中硬编码参数赋值，确保 NetLogo 7.0.4 界面滑块与输入框实时生效。",
        size=11.5, bold=False, color=C_TEXT
    )

    set_notes(s, "第 1 课时我们从著名的“猴子敲键盘”思想实验切入。要敲出 28 个字符的莎士比亚名句，随机穷举有 1.2 乘以 10 的 40 次方种组合，完全不可能实现；但引入遗传算法的“累积选择+交叉+变异”后，只需约 113 代就能精准收敛。右侧是我们完成的三处代码填空，以及实操中发现并修复的 NetLogo 控件变量重名与硬编码覆盖问题。")

    # =========================================================================
    # SLIDE 4: Lesson 1 - Fitness Evolution Curve & Reflection Q2
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "第 1 课时", C_BLUE, "进化过程可视化：适应度曲线与字符串演化快照", "真实记录 \"METHINKS IT IS LIKE A WEASEL\" 从第 0 代乱码到第 81 代收敛的全过程", 4)

    add_rect(s, 0.45, 1.30, 12.43, 4.78, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fit(s, FIG_DIR / "fig1_fitness_curve.png", 0.58, 1.36, 12.18, 4.66)

    # Bottom Insight Banner (Answers Q2)
    add_rect(s, 0.45, 6.20, 12.43, 0.85, fill=C_LIGHT_BLUE, line=C_BLUE, line_pt=1.2, rounded=True)
    add_textbox(
        s, 0.65, 6.26, 12.05, 0.74,
        "思考题 2 深度解析（红线 vs 蓝线）：① 红线（历代最优）因精英保留机制（最优个体免变异直通下一代）呈单调阶梯状上升，体现“利用”；\n② 蓝线（种群平均）受交叉与 1% 变异的随机扰动影响，始终位于红线下方并伴随小幅波动，证明种群在保底的同时仍在持续“探索”新解。",
        size=12.5, bold=False, color=C_NAVY
    )

    set_notes(s, "这是 NetLogo 真实记录的一轮完整演化过程：第 0 代完全是乱码，仅碰对 3 个字符；到第 10 代已匹配 13 位，第 26 代出现清晰的单词片段 METHG 和 LIKE，第 68 代仅差 3 个字符，最终在第 81 代精准收敛。下方直接回答了思考题 2：红线单调不降代表精英保留的“利用”，蓝线锯齿波动代表新生代的持续“探索”。")

    # =========================================================================
    # SLIDE 5: Lesson 1 - Length Comparison & Reflection Q1
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "第 1 课时", C_BLUE, "目标串长度与收敛代数对比 & 思考题 1 解析", "实验记录表（一）实测结果：验证遗传算法打破组合爆炸的亚指数扩展能力", 5)

    # Left: Fig 2
    add_rect(s, 0.45, 1.34, 7.15, 5.65, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fit(s, FIG_DIR / "fig2_length_convergence.png", 0.55, 1.42, 6.95, 5.48)

    # Right Top: Table 1
    add_textbox(s, 7.82, 1.34, 5.05, 0.36, "实验记录表（一）：NetLogo 实测数据", size=15, bold=True, color=C_NAVY)
    add_table(
        s, 7.82, 1.74, 5.06, 2.25,
        ["目标串", "长度", "第1次", "第2次", "第3次", "平均"],
        [
            ["HI", "2", "0", "2", "2", "1.3"],
            ["HELLO", "5", "6", "6", "6", "6.0"],
            ["HELLO WORLD", "11", "37", "29", "43", "36.3"],
            ["METHINKS...WEASEL", "28", "109", "133", "97", "113.0"],
        ],
        font_size=10.5,
        col_widths=[1.86, 0.55, 0.65, 0.65, 0.65, 0.70],
        highlight_last=True,
    )

    # Right Middle: Pattern card
    add_rect(s, 7.82, 4.18, 5.06, 1.12, fill=C_LIGHT_TEAL, line=C_TEAL, line_pt=1.2, rounded=True)
    add_textbox(s, 7.98, 4.24, 4.75, 0.28, "核心规律：近似线性增长，粉碎指数爆炸", size=13, bold=True, color=C_TEAL)
    add_textbox(s, 7.98, 4.54, 4.75, 0.70, "目标串长从 2 → 28（14 倍），穷举空间暴涨 10^37 倍，但 GA 平均收敛代数仅从 1.3 → 113.0 代，且 4 组实测均精准落入附录 B 参考区间。", size=11.5, color=C_TEXT)

    # Right Bottom: Reflection Q1
    add_rect(s, 7.82, 5.45, 5.06, 1.54, fill=C_WHITE, line=C_AMBER, line_pt=1.4, rounded=True)
    add_textbox(s, 7.98, 5.52, 4.75, 0.28, "思考题 1：为何 pop-size = 10 时很久不收敛？", size=13, bold=True, color=C_AMBER)
    add_textbox(s, 7.98, 5.82, 4.75, 1.12, "初始种群仅 10 个个体，基因多样性严重不足，许多位置在全种群中都缺少正确字母；选择与交叉无法凭空造字，只能被动等待 1% 低概率变异逐位碰出，实测均值飙升至 1083.0 代（是 pop=100 的 7.8 倍）。", size=11.5, color=C_TEXT)

    set_notes(s, "对比 4 个不同长度的目标串可以看到，从 2 个字符到 28 个字符，搜索空间暴涨了 37 个数量级，但遗传算法的平均收敛代数只从 1.3 代增长到 113 代，接近线性扩展。同时这也解释了思考题 1：如果把种群缩到 10，基因库残缺，只能干等 1% 变异慢慢碰运气，收敛代数是 100 种群的近 8 倍。")

    # =========================================================================
    # SLIDE 6: Lesson 2 - Separation of Encoding & Fitness + Target Change
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "第 2 课时", C_TEAL, "编码与适应度分离思想 & 换目标串边界验证", "理解遗传算法如何通过可插拔的 fitness 函数“看懂”不同优化问题", 6)

    # Top architecture diagram (3 connected cards)
    add_rect(s, 0.45, 1.38, 12.43, 2.08, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_textbox(s, 0.68, 1.50, 12.0, 0.34, "核心设计思想：通用进化引擎（不变）  ×  问题专属评估模块（可插拔）", size=16, bold=True, color=C_NAVY)

    arch = [
        (0.70, "① 编码层 Encoding", "字符列表 [M E T H ...]\n定义解空间与字母表 (A-Z+空格)", C_BLUE, C_LIGHT_BLUE),
        (4.78, "② 通用进化引擎（完全不变）", "锦标赛选择 + 单点交叉\n逐字符变异 + 精英保留 1 个", C_NAVY, RGBColor(241, 245, 249)),
        (8.86, "③ 适应度函数 Fitness（按需替换）", "只需改评分规则与满分阈值：\n字符匹配 / 回文串 / 字母计数 / 位置加权", C_TEAL, C_LIGHT_TEAL),
    ]
    for ax, ttl, desc, col, bgc in arch:
        add_rect(s, ax, 1.98, 3.75, 1.26, fill=bgc, line=col, line_pt=1.6, rounded=True)
        add_textbox(s, ax + 0.14, 2.06, 3.48, 0.32, ttl, size=13.5, bold=True, color=col)
        add_textbox(s, ax + 0.14, 2.40, 3.48, 0.78, desc, size=11.8, color=C_TEXT)
    # Connectors
    add_textbox(s, 4.44, 2.38, 0.36, 0.45, "→", size=24, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    add_textbox(s, 8.52, 2.38, 0.36, 0.45, "⇄", size=24, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER)

    # Bottom: Operation Task 1 - Change Target Experiment
    add_rect(s, 0.45, 3.68, 12.43, 3.32, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_textbox(s, 0.68, 3.80, 11.8, 0.36, "操作任务一实测：换目标串（合法全大写 vs 含数字反例验证）", size=16, bold=True, color=C_NAVY)

    add_table(
        s, 0.68, 4.24, 11.96, 1.72,
        ["目标串 (target-string)", "长度", "字符合法性", "第1/2/3次代数", "平均代数", "最终结果与诊断"],
        [
            ["I LOVE AI", "9", "合法（A-Z+空格）", "70 / 46 / 77", "64.3", "全部精准收敛至 I LOVE AI"],
            ["I LOVE COMPUTER SCIENCE", "23", "合法（A-Z+空格）", "125 / 131 / 120", "125.3", "全部精准收敛至目标长句"],
            ["I LOVE CS 2026（指导书警示反例）", "14", "含非法数字 2026", "2000 / 2000 / 2000", "未收敛", "卡死在 10/14（如 I LOVE CS BQNX）"],
        ],
        font_size=11.5,
        col_widths=[3.10, 0.70, 1.85, 1.80, 1.15, 3.36],
    )

    add_rect(s, 0.68, 6.12, 11.96, 0.72, fill=C_LIGHT_AMBER, line=C_AMBER, line_pt=1.2, rounded=True)
    add_textbox(
        s, 0.86, 6.20, 11.6, 0.56,
        "关键启示：I LOVE CS 2026 的前 10 个合法字符迅速全部匹配，但后 4 位数字因 random-char 字符集只含 26 个大写字母与空格而永远无法生成——编码空间必须完整覆盖真实解空间！",
        size=12, bold=True, color=C_TEXT
    )

    set_notes(s, "第 2 课时核心是“编码与适应度分离”。上面是架构图：只要编码不变，中间的选择、交叉、变异和精英保留完全不动，只需替换右侧的适应度函数就能求解全新问题。下面我们做了换目标串实测，特意把指导书里提到的含数字短句 I LOVE CS 2026 也跑了一遍：结果 3 次全部卡在 10/14，生动证明了编码字符集必须覆盖目标解空间。")

    # =========================================================================
    # SLIDE 7: Lesson 2 - Fitness Function Redesign (Tasks A, B, C)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "第 2 课时", C_TEAL, "适应度函数改造实战：三项任务（A/B/C）全量实测", "主选任务 A（回文串）并拓展完成任务 B（5A3E 计数）与任务 C（位置加权）完整对比", 7)

    # Left: Fig 3
    add_rect(s, 0.45, 1.34, 7.10, 5.65, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fit(s, FIG_DIR / "fig3_lesson2_fitness_tasks.png", 0.55, 1.42, 6.90, 5.48)

    # Right: Comparison Table + Key Takeaway
    add_textbox(s, 7.76, 1.34, 5.12, 0.36, "三项改造任务 NetLogo 实测汇总表", size=15, bold=True, color=C_NAVY)
    add_table(
        s, 7.76, 1.74, 5.12, 3.00,
        ["任务与串长", "满分", "3次代数", "均值", "收敛解示例"],
        [
            ["任务A 回文(L=8)★", "8", "63/7/18", "29.3", "HQTAATQH"],
            ["任务A 回文(L=11)", "11", "13/15/14", "14.0", "TFVNISINVFT"],
            ["任务B 5A3E(L=8)", "8", "68/15/71", "51.3", "AAAEEAEA"],
            ["任务B 5A3E(L=11)", "8", "8/20/8", "12.0", "EEEAKAAKAAZ"],
            ["任务C 加权(L=8)", "36", "38/19/53", "36.7", "HELLO GA"],
            ["任务C 加权(L=11)", "66", "30/14/66", "36.7", "HELLO WORLD"],
        ],
        font_size=10,
        col_widths=[1.48, 0.52, 0.96, 0.58, 1.58],
    )

    add_rect(s, 7.76, 4.90, 5.12, 1.02, fill=C_LIGHT_TEAL, line=C_TEAL, line_pt=1.4, rounded=True)
    add_textbox(s, 7.92, 4.96, 4.82, 0.28, "核心回答：换了适应度函数后，主循环需要改吗？", size=12.5, bold=True, color=C_TEAL)
    add_textbox(s, 7.92, 5.26, 4.82, 0.62, "不需要改进化逻辑！选择、交叉、变异与精英保留完全通用，只需把终止判定的满分阈值改为新任务的最大适应度即可。", size=11.5, bold=True, color=C_NAVY)

    add_rect(s, 7.76, 6.04, 5.12, 0.95, fill=C_WHITE, line=C_BORDER, line_pt=1.0, rounded=True)
    add_textbox(s, 7.92, 6.10, 4.82, 0.84, "有趣发现：任务 A（回文串）与任务 B（5A3E）存在海量等价最优解，因此 L=11 时仅需 12~14 代即收敛；而任务 C（位置加权）因右侧权重高，演化呈现明显“从右向左”优先锁定的现象。", size=11, color=C_MUTED)

    set_notes(s, "指导书要求从 A、B、C 三个适应度改造任务中三选一，我们为了深入对比，把三个独立模型全部搭建并实测了一遍！可以看到：任务 A 自动演化出了 HQTAATQH、TFVNISINVFT 等严格回文串；任务 B 凑出了精准的 5 个 A 和 3 个 E；任务 C 按位置加权收敛到目标句。整个过程中主循环的选择、交叉、变异一行未改，只换了 fitness 函数和满分阈值，完美印证了算法框架与问题定义的解耦。")

    # =========================================================================
    # SLIDE 8: Lesson 3 - Flowchart & Three Operators
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "第 3 课时", C_AMBER, "GA 核心流程与三大算子深度剖析", "热身流程图标注与“利用（Exploitation）vs 探索（Exploration）”核心权衡机制", 8)

    # Left: Flowchart Fig 5
    add_rect(s, 0.45, 1.34, 6.65, 5.65, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fit(s, FIG_DIR / "fig5_ga_flowchart.png", 0.55, 1.40, 6.45, 5.52)

    # Right: 3 Operator Cards + Tradeoff Card
    ops = [
        ("① 选择 Selection（select-parent）", C_BLUE, C_LIGHT_BLUE,
         "锦标赛机制：随机抽 3 只海龟取 fitness 最优者作为父代。\n核心角色：推动「利用」已有好基因，淘汰差个体。"),
        ("② 交叉 Crossover（crossover）", C_TEAL, C_LIGHT_TEAL,
         "单点交叉（默认 0.7）：随机选切点拼接两父代前后半段。\n核心角色：高效「重组」不同个体中已发现的优质片段。"),
        ("③ 变异 Mutation（mutate）", C_AMBER, C_LIGHT_AMBER,
         "逐字符变异（默认 0.01）：每个基因位以小概率随机改写。\n核心角色：注入新基因防止僵化，维持全局「探索」能力。"),
    ]
    oy = 1.34
    for ttl, col, bgc, desc in ops:
        add_rect(s, 7.32, oy, 5.56, 1.32, fill=bgc, line=col, line_pt=1.5, rounded=True)
        add_textbox(s, 7.50, oy + 0.10, 5.20, 0.34, ttl, size=14, bold=True, color=col)
        add_textbox(s, 7.50, oy + 0.48, 5.20, 0.76, desc, size=12, color=C_TEXT)
        oy += 1.46

    add_rect(s, 7.32, 5.74, 5.56, 1.25, fill=C_NAVY, rounded=True)
    add_textbox(s, 7.50, 5.82, 5.20, 0.32, "调参的本质：利用与探索的动态平衡", size=14, bold=True, color=RGBColor(94, 234, 212))
    add_textbox(s, 7.50, 6.18, 5.20, 0.74, "过度利用（强选择 + 零变异）→ 种群早熟同质化，锁死局部最优；\n过度探索（高变异破坏基因）→ 好基因难留存，退化为随机搜索。", size=12, color=C_WHITE)

    set_notes(s, "进入第 3 课时，我们打开遗传算法的黑盒，细看三大算子。左侧是完成标注的完整流程图：① 锦标赛选择负责把好基因挑出来“利用”；② 单点交叉负责把两个父代各自猜对的片段拼在一起；③ 逐字符变异负责以 1% 的小概率探索未知字符；最后通过精英保留保底。调参的本质就是在“利用”与“探索”之间找到黄金平衡点。")

    # =========================================================================
    # SLIDE 9: Lesson 3 - Mutation Rate U-Curve & Extremes
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "第 3 课时", C_AMBER, "控制变量实验（一）：变异率 U 型曲线与两端极端失灵", "固定目标串 L=28，pop-size = 100，crossover-rate = 0.7，上限 2000 代（实验记录表二）", 9)

    add_rect(s, 0.45, 1.30, 12.43, 3.88, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fit(s, FIG_DIR / "fig6_mutation_zoom.png", 0.60, 1.36, 12.12, 3.76)

    # Bottom Left: Table 2
    add_table(
        s, 0.45, 5.32, 6.55, 1.68,
        ["变异率", "0", "0.001", "0.01", "0.05", "0.2"],
        [
            ["第1次", "未收敛(14)", "931", "176", "75", "未收敛(20)"],
            ["第2次", "未收敛(16)", "837", "125", "102", "未收敛(23)"],
            ["第3次", "未收敛(13)", "1087", "168", "183", "未收敛(20)"],
            ["平均", "未收敛", "951.7", "156.3", "120.0", "未收敛"],
        ],
        font_size=10.5,
        col_widths=[0.95, 1.25, 1.00, 1.00, 1.00, 1.35],
        highlight_last=True,
    )

    # Bottom Right: One-sentence Explanations (Table 17)
    add_rect(s, 7.20, 5.32, 5.68, 1.68, fill=C_WHITE, line=C_RED, line_pt=1.4, rounded=True)
    add_textbox(s, 7.36, 5.38, 5.36, 0.28, "3.4 讨论：变异率两端极端现象（一句话解释）", size=13, bold=True, color=C_RED)
    add_bullets(s, 7.34, 5.68, 5.40, 1.26, [
        ("变异率 = 0：", "无新基因注入，初始缺失字符永远补不齐，种群迅速同质化并卡死局部最优（过度利用）。"),
        ("变异率 = 0.2：", "每代平均改写 5.6 个字符，破坏好基因远快于积累速度，退化为随机搜索（过度探索）。"),
    ], size=11.5, space_after=6)

    set_notes(s, "变异率控制变量实验呈现极其经典的 U 型规律：最左侧 mut=0，3 次全部在 13 到 16 分停滞不前，因为缺的字母永远变不出来；最右侧 mut=0.2，每代 28 位里随机破坏近 6 位，辛辛苦苦拼好的单词瞬间被打散，也全部未收敛；只有中间 0.01 到 0.05 区间，120 到 156 代高效收敛。这直观展示了过度利用与过度探索两端的失灵机制。")

    # =========================================================================
    # SLIDE 10: Lesson 3 - Crossover Rate & Population Size
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "第 3 课时", C_AMBER, "控制变量实验（二/三）：交叉率与种群规模定量规律", "实验记录表（三）（四）实测汇总：与附录 B 参考数据误差极小，趋势完全复现", 10)

    add_rect(s, 0.45, 1.30, 12.43, 3.55, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fit(s, FIG_DIR / "fig4_lesson3_control_vars.png", 0.58, 1.36, 12.18, 3.42)

    # Bottom Left: Crossover Table + Insight
    add_rect(s, 0.45, 5.00, 6.08, 2.02, fill=C_WHITE, line=C_BLUE, line_pt=1.2, rounded=True)
    add_textbox(s, 0.62, 5.06, 5.75, 0.30, "表（三）交叉率控制变量（pop=100, mut=0.01）", size=13, bold=True, color=C_BLUE)
    add_table(
        s, 0.62, 5.40, 5.74, 1.02,
        ["交叉率", "0", "0.3", "0.7", "1.0"],
        [
            ["3次实测", "154/187/220", "139/127/173", "140/159/138", "96/164/165"],
            ["均值（参考）", "187.0 (226)", "146.3 (132)", "145.7 (123)", "141.7 (104)"],
        ],
        font_size=10,
        col_widths=[1.14, 1.15, 1.15, 1.15, 1.15],
        highlight_last=True,
    )
    add_textbox(s, 0.62, 6.48, 5.74, 0.48, "结论：即使交叉率为 0 靠变异仍能收敛，但提高交叉率至 0.7~1.0 能加速跨个体拼接优质片段，平均减少约 24% 代数。", size=11, color=C_TEXT)

    # Bottom Right: PopSize Table + Insight
    add_rect(s, 6.80, 5.00, 6.08, 2.02, fill=C_WHITE, line=C_TEAL, line_pt=1.2, rounded=True)
    add_textbox(s, 6.96, 5.06, 5.75, 0.30, "表（四）种群规模控制变量（mut=0.01, cross=0.7）", size=13, bold=True, color=C_TEAL)
    add_table(
        s, 6.96, 5.40, 5.74, 1.02,
        ["种群规模", "10", "50", "100", "200"],
        [
            ["3次实测", "984/1250/1015", "221/232/193", "151/137/129", "83/65/59"],
            ["均值（参考）", "1083.0 (1073)", "215.3 (223)", "139.0 (132)", "69.0 (71)"],
        ],
        font_size=10,
        col_widths=[1.14, 1.25, 1.12, 1.12, 1.11],
        highlight_last=True,
    )
    add_textbox(s, 6.96, 6.48, 5.74, 0.48, "结论：种群从 10 增至 200，平均收敛代数骤降 15.7 倍（1083 → 69 代），但单代计算成本成正比上升，工程中常取 100~200 折中。", size=11, color=C_TEXT)

    set_notes(s, "再看交叉率与种群规模的实测数据：交叉率从 0 提到 1.0，收敛代数单调下降；而种群规模的影响最为震撼——从 10 扩大到 200，平均代数从 1083 代骤降至 69 代，整整快了 15.7 倍！值得一提的是，我们四档种群规模的均值 1083、215、139、69 与指导书附录 B 的参考值 1073、223、132、71 几乎完全重合。")

    # =========================================================================
    # SLIDE 11: Lesson 4 - TSP Problem Modeling & Specialized Operators
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "第 4 课时", C_RED, "综合实践：GA 解 20 城市旅行商问题（TSP）建模设计", "当问题从“字符串匹配”升级为“无重复排列组合优化”，编码与算子必须同步升级", 11)

    # Problem Banner
    add_rect(s, 0.45, 1.36, 12.43, 1.02, fill=C_NAVY, rounded=True)
    add_textbox(s, 0.70, 1.46, 8.2, 0.36, "20 城市闭合环游难题（20! / 2 ≈ 1.2 × 10^18 条路线）", size=17, bold=True, color=RGBColor(94, 234, 212))
    add_textbox(s, 0.70, 1.86, 11.9, 0.42, "要求每个城市恰好访问一次并回到起点，使欧氏总路程 tour-length 最短。若直接套用单点交叉/随机改字符，会产生“重复城市”与“遗漏城市”的非法路线！", size=12.5, color=C_WHITE)

    # 4 comparison cards
    tsp_cards = [
        ("编码升级", "20 城市排列编码", C_BLUE, C_LIGHT_BLUE,
         "个体 = [0 1 2 ... 19] 的一个全排列\n\n每只个体代表一条合法环游顺序，初始种群随机 shuffle 生成 pop-size 条排列。"),
        ("适应度升级", "闭合欧氏总路程（最小化）", C_PURPLE, RGBColor(243, 232, 255),
         "函数：tour-length(perm)\n\n累加相邻 19 段欧氏距离 + 末城回到起点的闭合边，锦标赛改为选路程最短者。"),
        ("交叉升级", "OX 顺序交叉（保合法）", C_TEAL, C_LIGHT_TEAL,
         "函数：ox-crossover [p1 p2]\n1. 截取父代 1 中间段 child\n2. 按父代 2 顺序过滤剩余城市\n3. 前后拼回，100% 无重复合法排列！"),
        ("变异升级", "交换变异（解交叉边）", C_AMBER, C_LIGHT_AMBER,
         "函数：swap-mutate [ind]\n以 mutation-rate 随机选位置 i, j 互换两城市。\n单次扰动温和，擅长解开“8 字交叉”，因此适合较高变异率！"),
    ]
    cw = 2.96
    for i, (tag, ttl, col, bgc, desc) in enumerate(tsp_cards):
        cx = 0.45 + i * (cw + 0.20)
        add_rect(s, cx, 2.62, cw, 3.25, fill=C_WHITE, line=col, line_pt=1.5, rounded=True)
        tp = add_rect(s, cx + 0.16, 2.78, 1.15, 0.34, fill=col, rounded=True)
        tp.adjustments[0] = 0.4
        add_textbox(s, cx + 0.16, 2.78, 1.15, 0.34, tag, size=11.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s, cx + 0.16, 3.22, cw - 0.32, 0.38, ttl, size=13.5, bold=True, color=C_NAVY)
        add_rect(s, cx + 0.16, 3.68, cw - 0.32, 2.02, fill=bgc, rounded=True)
        add_textbox(s, cx + 0.26, 3.78, cw - 0.52, 1.84, desc, size=12, color=C_TEXT)

    # Bottom bridge callout
    add_rect(s, 0.45, 6.08, 12.43, 0.90, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_textbox(
        s, 0.68, 6.18, 12.0, 0.72,
        "与第 1～3 课时的衔接：尽管编码与算子升级为 TSP 专用版本，但 GA 的顶层框架（初始化 → 评估 → 锦标赛选择 → 交叉 → 变异 → 精英保留迭代）依然完全一致，且在 NetLogo 7.0.4 模型中同样修复了滑块参数覆盖问题。",
        size=12.5, bold=False, color=C_NAVY
    )

    set_notes(s, "第 4 课时进入综合实践：用遗传算法求解 20 城市旅行商问题。因为每个城市必须且只能访问一次，不能再用原来的单点交叉和随机变字符，否则会出现重复或漏掉城市。我们采用排列编码、OX 顺序交叉来保证后代 100% 合法，并用两城市交换变异来解开路线中的交叉死结。")

    # =========================================================================
    # SLIDE 12: Lesson 4 - TSP 3-Round Tuning Challenge
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "第 4 课时", C_RED, "TSP 调参挑战：三轮单因素寻优与最佳组合验证", "严格控制变量依次探索 pop-size、mutation-rate、crossover-rate，最终组合突破参考线 131", 12)

    add_rect(s, 0.45, 1.30, 12.43, 3.45, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fit(s, FIG_DIR / "fig8_tsp_tuning.png", 0.58, 1.36, 12.18, 3.34)

    # Bottom: Standard Tuning Record Table (Table 20)
    add_table(
        s, 0.45, 4.90, 12.43, 2.12,
        ["调参轮次", "pop-size", "mutation-rate", "crossover-rate", "代数", "实测均值 / 最优 best-length", "本轮核心发现"],
        [
            ["默认参数", "100", "0.30", "0.70", "300", "144.68（最优 139.59）", "落在指导书 130~150 基准区间，偶发交叉边"],
            ["第1轮（调种群）", "300", "0.30", "0.70", "300", "130.56（最优 127.47）", "种群扩至 300 后 3 次中 2 次直达 127.47"],
            ["第2轮（调变异）", "100", "0.50", "0.70", "300", "132.24（最优 127.47）", "mut=0.05 劣至 151.05；提至 0.5 显著破局"],
            ["第3轮（调交叉）", "100", "0.30", "0.90", "300", "136.19（最优 133.78）", "OX 交叉 0.9 稳定重组短边，方差最小"],
            ["最佳组合 ★", "250", "0.45", "0.90", "500", "129.82（最优 127.47）", "5 次全部 <132，较默认均长缩短 10.3%！"],
        ],
        font_size=10.5,
        col_widths=[1.62, 0.90, 1.25, 1.25, 0.72, 2.55, 4.14],
        highlight_last=True,
    )

    set_notes(s, "这是我们的三轮控制变量调参记录。默认参数 3 次均值是 144.68；第 1 轮把种群扩大到 300，均值降到 130.56；第 2 轮发现交换变异率影响极其显著——低到 0.05 时均值恶化到 151.05，而提高到 0.5 均值骤降到 132.24，这是因为 TSP 交换变异比字符变异温和得多，需要更高变异率来解开交叉边；第 3 轮确定 OX 交叉率 0.9 最稳。综合三轮经验的最终最佳组合 250 / 0.45 / 0.90 在 5 次测试中均值仅 129.82，最优达到 127.47！")

    # =========================================================================
    # SLIDE 13: Lesson 4 - Best Route + 1-Minute Pitch Highlights
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "第 4 课时", C_RED, "最佳组合实测路线（127.47）与 1 分钟汇报精华", "全程零交叉边的 20 城市最优闭环，第 43 代即完成关键突破并稳定锁定", 13)

    # Left: Fig 7 (Route + Convergence)
    add_rect(s, 0.45, 1.34, 8.65, 5.66, fill=C_WHITE, line=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fit(s, FIG_DIR / "fig7_tsp_route_and_curve.png", 0.55, 1.42, 8.45, 5.50)

    # Right: KPI Hero Cards + One-sentence Conclusion
    kpis = [
        ("127.47", "实测最优闭环总路程", "优于指导书精细优化参考值（约 131）", C_TEAL, C_LIGHT_TEAL),
        ("-10.3%", "较默认参数平均降幅", "均值从 144.68 降至 129.82（5 次全稳）", C_BLUE, C_LIGHT_BLUE),
        ("第 43 代", "首次触达 127.47 速度", "高效逃离“8 字交叉”局部最优陷阱", C_AMBER, C_LIGHT_AMBER),
    ]
    ky = 1.34
    for big, ttl, sub, col, bgc in kpis:
        add_rect(s, 9.30, ky, 3.58, 1.24, fill=bgc, line=col, line_pt=1.5, rounded=True)
        add_textbox(s, 9.46, ky + 0.08, 3.26, 0.48, big, size=26, bold=True, color=col)
        add_textbox(s, 9.46, ky + 0.58, 3.26, 0.28, ttl, size=12.5, bold=True, color=C_NAVY)
        add_textbox(s, 9.46, ky + 0.86, 3.26, 0.30, sub, size=10.5, color=C_TEXT)
        ky += 1.38

    add_rect(s, 9.30, 5.50, 3.58, 1.50, fill=C_NAVY, rounded=True)
    add_textbox(s, 9.46, 5.58, 3.26, 0.30, "调参报告 · 一句话结论", size=13, bold=True, color=RGBColor(94, 234, 212))
    add_textbox(
        s, 9.46, 5.92, 3.26, 1.02,
        "精英保留 + 高 OX 交叉（0.90）充分“利用”无交叉短边片段，较高交换变异（0.45）+ 大种群（250）持续“探索”解开交叉死锁，达成最佳平衡！",
        size=11.5, color=C_WHITE
    )

    set_notes(s, "【1 分钟课堂汇报标准逐字稿】\n各位好！在 20 城市 TSP 调参挑战中，我们默认参数跑出均值 144.68。经过三轮控制变量实验，我们发现对结果影响最大的参数是交换变异率与种群规模：变异率过低（0.05）时路线极易在交叉边卡死，均值恶化至 151.05；而将其提高到 0.45~0.50，再配合 250 种群与 0.90 的 OX 顺序交叉后，5 次实验均值骤降至 129.82，并多次在第 43 代左右直达 127.47 的无交叉全局最优闭环，优于指导书约 131 的参考值，比默认缩短 10.3%。总结一句话：高 OX 交叉与精英保留负责“利用”好边片段，较高交换变异负责“探索”并解开局部交叉死锁，这就是利用与探索平衡在 TSP 中的最佳体现！谢谢！")

    # =========================================================================
    # SLIDE 14: Summary, Troubleshooting & Closing
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_bg(s, C_DARK_NAVY)
    add_rect(s, 0, 0, 13.333, 0.10, fill=C_TEAL)

    add_textbox(s, 0.65, 0.42, 10.0, 0.56, "全 4 课时核心收获与工程排错沉淀", size=28, bold=True, color=C_WHITE)
    add_textbox(s, 0.65, 1.00, 11.5, 0.38, "从直觉理解、模块解耦、参数权衡到真实组合优化，掌握遗传算法完整方法论", size=13.5, color=RGBColor(148, 163, 184))

    # Left: 4 Lessons Takeaways
    add_rect(s, 0.65, 1.62, 6.25, 4.35, fill=RGBColor(22, 42, 74), line=C_TEAL, line_pt=1.5, rounded=True)
    add_textbox(s, 0.90, 1.80, 5.8, 0.38, "四大核心收获", size=17, bold=True, color=RGBColor(94, 234, 212))
    takeaways = [
        ("1. 累积选择战胜组合爆炸：", "GA 以 ~113 代破解 10^40 搜索空间，复杂度近似线性增长。"),
        ("2. 编码与适应度解耦：", "一套通用进化引擎，换 fitness 即可解回文、计数、加权等异构问题。"),
        ("3. 调参本质是利用-探索权衡：", "变异率两端失灵（0 僵化 / 0.2 噪化），不同编码需匹配不同变异强度。"),
        ("4. 约束问题需专属算子：", "TSP 排列约束通过 OX 交叉保合法、交换变异破交叉，实测达 127.47。"),
    ]
    add_bullets(s, 0.88, 2.30, 5.85, 3.5, [(a, b) for a, b in takeaways], size=13, color=RGBColor(226, 232, 240), space_after=14)
    # Fix bold lead color to bright cyan on dark bg
    tb_left = s.shapes[-1].text_frame
    for p in tb_left.paragraphs:
        if p.runs:
            p.runs[0].font.color.rgb = RGBColor(94, 234, 212)

    # Right: 4 Practical NetLogo Debugging Lessons
    add_rect(s, 7.18, 1.62, 5.50, 4.35, fill=RGBColor(22, 42, 74), line=C_AMBER, line_pt=1.5, rounded=True)
    add_textbox(s, 7.42, 1.80, 5.05, 0.38, "NetLogo 7.0.4 实操 4 大避坑经验", size=17, bold=True, color=RGBColor(251, 191, 36))
    bugs = [
        ("控件与 globals 重名：", "界面滑块/输入框已自动定义全局变量，切勿在 globals 中重复声明。"),
        ("setup 覆盖滑块：", "删除 setup 里的硬编码参数赋值，确保界面调参真正生效。"),
        ("编码字符集越界：", "目标串含数字或小写字母将永远无法收敛，须与 random-char 一致。"),
        ("改参数必须 setup：", "尤其修改 pop-size 后须重置重建海龟，避免个体数错位。"),
    ]
    add_bullets(s, 7.40, 2.30, 5.10, 3.5, [(a, b) for a, b in bugs], size=13, color=RGBColor(226, 232, 240), space_after=14)
    tb_right = s.shapes[-1].text_frame
    for p in tb_right.paragraphs:
        if p.runs:
            p.runs[0].font.color.rgb = RGBColor(251, 191, 36)

    # Closing bar
    add_rect(s, 0.65, 6.22, 12.03, 0.86, fill=C_TEAL, rounded=True)
    add_textbox(s, 0.90, 6.32, 7.2, 0.64, "感谢聆听 · 请各位老师与同学批评指正！", size=22, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(s, 8.20, 6.32, 4.25, 0.64, "Q & A  |  人工智能导论 · 遗传算法实验", size=14, bold=True, color=RGBColor(204, 251, 241), align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)

    set_notes(s, "最后总结本次全 4 课时实验的四点核心收获以及我们在 NetLogo 7.0.4 实操中总结的 4 条避坑经验。全部 5 个可运行模型、原始 BehaviorSpace CSV 数据与完整填写的实验报告均已归档。感谢各位老师和同学的聆听，欢迎提问交流！")

    prs.save(str(OUT_PPTX))
    print(f"[OK] Saved 14-slide presentation to {OUT_PPTX}")


if __name__ == "__main__":
    build_presentation()
