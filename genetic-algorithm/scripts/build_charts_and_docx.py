import csv
import math
import shutil
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph

BASE_DIR = Path(r"D:\Antigravity\遗传算法实验")
DATA_DIR = BASE_DIR / "data"
FIG_DIR = BASE_DIR / "figures"
SRC_DOCX = Path(r"C:\Users\25091\Desktop\人工智能导论\实验三 遗传算法实验指导书 (1).docx")
OUT_DOCX = BASE_DIR / "实验三 遗传算法实验指导书_全4课时已完成.docx"
OUT_MD = BASE_DIR / "遗传算法实验报告_全4课时.md"

FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"

CITY_X = [3, 7, 12, 17, 23, 27, 2, 8, 14, 20, 26, 5, 11, 17, 24, 1, 9, 15, 21, 28]
CITY_Y = [2, 5, 3, 7, 4, 9, 12, 14, 11, 15, 13, 19, 21, 18, 22, 25, 27, 24, 27, 25]

# Palette
NAVY = (27, 54, 93)
DARK_TEXT = (30, 41, 59)
MUTED = (100, 116, 139)
GRID = (226, 232, 240)
BG = (255, 255, 255)
PANEL_BG = (248, 250, 252)
RED = (220, 38, 38)
BLUE = (37, 99, 235)
TEAL = (13, 148, 136)
AMBER = (217, 119, 6)
PURPLE = (124, 58, 237)
LIGHT_RED_BG = (254, 226, 226)
LIGHT_TEAL_BG = (204, 251, 241)
LIGHT_BLUE_BG = (219, 234, 254)
LIGHT_AMBER_BG = (254, 243, 199)


def f_reg(size: int):
    return ImageFont.truetype(FONT_REG, size)


def f_bold(size: int):
    return ImageFont.truetype(FONT_BOLD, size)


def f_mono(size: int):
    return ImageFont.truetype(FONT_MONO, size)


def read_bs_csv(filename: str):
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    header = rows[6]
    records = []
    for r in rows[7:]:
        if len(r) == len(header):
            records.append(dict(zip(header, r)))
    return records


def text_size(draw: ImageDraw.ImageDraw, text: str, font):
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0], box[3] - box[1]


def draw_centered_text(draw, x, y, text, font, fill):
    w, h = text_size(draw, text, font)
    draw.text((x - w / 2, y - h / 2), text, font=font, fill=fill)


def draw_right_text(draw, x, y, text, font, fill):
    w, h = text_size(draw, text, font)
    draw.text((x - w, y - h / 2), text, font=font, fill=fill)


def draw_pill_label(draw, cx, cy, text, font, fill, bg=(255, 255, 255), pad_x=6, pad_y=3):
    w, h = text_size(draw, text, font)
    draw.rounded_rectangle(
        [cx - w / 2 - pad_x, cy - h / 2 - pad_y, cx + w / 2 + pad_x, cy + h / 2 + pad_y],
        radius=pad_y + 3,
        fill=bg,
    )
    draw.text((cx - w / 2, cy - h / 2), text, font=font, fill=fill)


def save_hi_res(img: Image.Image, out_path: Path, scale: int = 2):
    w, h = img.size
    out = img.resize((w // scale, h // scale), Image.Resampling.LANCZOS)
    out.save(out_path, dpi=(300, 300))


def parse_tour(tour_str: str):
    cleaned = tour_str.strip().lstrip("[").rstrip("]")
    return [int(x) for x in cleaned.split()]


# ============================================================
# Figure 1: Lesson 1 Fitness Evolution Curve
# ============================================================
def make_fig1(curve_rows):
    S = 2
    W, H = 1200 * S, 640 * S
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    gens = [int(r["generation"]) for r in curve_rows]
    bests = [float(r["best-fitness"]) for r in curve_rows]
    means = [float(r["mean-fitness"]) for r in curve_rows]
    strs = [r["best-string"] for r in curve_rows]

    draw.text((60 * S, 28 * S), "第1课时：猴子敲键盘 GA 适应度演化曲线", font=f_bold(26 * S), fill=NAVY)
    draw.text(
        (60 * S, 64 * S),
        '目标串："METHINKS IT IS LIKE A WEASEL"（长度 28，pop=100，变异率 0.01，交叉率 0.7）',
        font=f_reg(15 * S),
        fill=MUTED,
    )

    px0, py0, px1, py1 = 95 * S, 115 * S, 860 * S, 528 * S
    draw.rounded_rectangle([px0, py0, px1, py1], radius=8 * S, fill=PANEL_BG, outline=GRID, width=2 * S)

    max_g = max(gens)
    max_y = 30.0

    def map_x(g):
        return px0 + (g / max_g) * (px1 - px0)

    def map_y(v):
        return py1 - (v / max_y) * (py1 - py0)

    for yv in range(0, 31, 5):
        yy = map_y(yv)
        draw.line([(px0, yy), (px1, yy)], fill=GRID, width=1 * S)
        draw_right_text(draw, px0 - 12 * S, yy, str(yv), f_reg(14 * S), MUTED)
    y28 = map_y(28)
    for xx in range(int(px0), int(px1), 16 * S):
        draw.line([(xx, y28), (min(xx + 9 * S, px1), y28)], fill=TEAL, width=2 * S)
    draw.text((px0 + 10 * S, y28 - 22 * S), "满分阈值 = 28（完全匹配）", font=f_bold(13 * S), fill=TEAL)

    for gv in range(0, max_g + 1, 10):
        xx = map_x(gv)
        draw.line([(xx, py0), (xx, py1)], fill=GRID, width=1 * S)
        draw_centered_text(draw, xx, py1 + 20 * S, str(gv), f_reg(14 * S), MUTED)

    draw_centered_text(draw, (px0 + px1) / 2, py1 + 44 * S, "进化代数 (generation)", f_bold(16 * S), DARK_TEXT)
    draw.text((22 * S, py0 - 28 * S), "适应度", font=f_bold(15 * S), fill=DARK_TEXT)

    pts_mean = [(map_x(g), map_y(m)) for g, m in zip(gens, means)]
    pts_best = [(map_x(g), map_y(b)) for g, b in zip(gens, bests)]
    draw.line(pts_mean, fill=BLUE, width=3 * S)
    draw.line(pts_best, fill=RED, width=4 * S)

    milestones = [0, 10, 26, 40, 68, max_g]
    for mg in milestones:
        if mg < len(bests):
            mx, my = map_x(mg), map_y(bests[mg])
            draw.ellipse([mx - 6 * S, my - 6 * S, mx + 6 * S, my + 6 * S], fill=BG, outline=RED, width=3 * S)

    lx0, ly0, lx1, ly1 = px1 - 245 * S, py1 - 88 * S, px1 - 18 * S, py1 - 16 * S
    draw.rounded_rectangle([lx0, ly0, lx1, ly1], radius=8 * S, fill=BG, outline=GRID, width=2 * S)
    draw.line([(lx0 + 16 * S, ly0 + 24 * S), (lx0 + 52 * S, ly0 + 24 * S)], fill=RED, width=4 * S)
    draw.text((lx0 + 62 * S, ly0 + 13 * S), "最优适应度（红线）", font=f_bold(14 * S), fill=DARK_TEXT)
    draw.line([(lx0 + 16 * S, ly0 + 52 * S), (lx0 + 52 * S, ly0 + 52 * S)], fill=BLUE, width=3 * S)
    draw.text((lx0 + 62 * S, ly0 + 41 * S), "平均适应度（蓝线）", font=f_bold(14 * S), fill=DARK_TEXT)

    rx0, ry0, rx1, ry1 = 885 * S, 115 * S, 1170 * S, 528 * S
    draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=10 * S, fill=(241, 245, 249), outline=GRID, width=2 * S)
    draw.text((rx0 + 16 * S, ry0 + 14 * S), "真实演化字符串快照", font=f_bold(17 * S), fill=NAVY)
    draw.line([(rx0 + 14 * S, ry0 + 44 * S), (rx1 - 14 * S, ry0 + 44 * S)], fill=GRID, width=2 * S)

    target_str = "METHINKS IT IS LIKE A WEASEL"
    cy = ry0 + 54 * S
    for mg in milestones:
        if mg >= len(strs):
            continue
        s_val = strs[mg]
        bf = int(bests[mg])
        mf = means[mg]
        badge_col = TEAL if bf == 28 else NAVY
        draw.rounded_rectangle([rx0 + 14 * S, cy, rx0 + 82 * S, cy + 21 * S], radius=4 * S, fill=badge_col)
        draw_centered_text(draw, rx0 + 48 * S, cy + 10 * S, f"第 {mg} 代", f_bold(12 * S), BG)
        draw.text((rx0 + 90 * S, cy + 2 * S), f"最优 {bf}/28  均值 {mf:.1f}", font=f_reg(12 * S), fill=MUTED)
        cx = rx0 + 14 * S
        cy_str = cy + 26 * S
        mono = f_mono(11 * S)
        for ch, tch in zip(s_val, target_str):
            col = TEAL if ch == tch else (180, 83, 9)
            draw.text((cx, cy_str), ch, font=mono, fill=col)
            cx += 9.1 * S
        cy += 59 * S

    draw.text(
        (95 * S, 606 * S),
        "现象解读：因存在精英保留，红线单调不降；交叉与变异持续试探新解，故蓝线呈现小幅锯齿波动。",
        font=f_reg(14 * S),
        fill=MUTED,
    )
    save_hi_res(img, FIG_DIR / "fig1_fitness_curve.png", S)


# ============================================================
# Figure 2: Lesson 1 Target Length vs Convergence Generations
# ============================================================
def make_fig2(len_summary):
    S = 2
    W, H = 1100 * S, 600 * S
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    draw.text((55 * S, 26 * S), "第1课时：目标串长度与收敛代数对比（实测 3 次）", font=f_bold(25 * S), fill=NAVY)
    draw.text(
        (55 * S, 62 * S),
        "固定参数：pop-size = 100，mutation-rate = 0.01，crossover-rate = 0.7（NetLogo 7.0.4 实测）",
        font=f_reg(15 * S),
        fill=MUTED,
    )

    px0, py0, px1, py1 = 95 * S, 115 * S, 760 * S, 495 * S
    draw.rounded_rectangle([px0, py0, px1, py1], radius=8 * S, fill=PANEL_BG, outline=GRID, width=2 * S)

    max_y = 150.0
    for yv in range(0, 151, 30):
        yy = py1 - (yv / max_y) * (py1 - py0)
        draw.line([(px0, yy), (px1, yy)], fill=GRID, width=1 * S)
        draw_right_text(draw, px0 - 12 * S, yy, str(yv), f_reg(14 * S), MUTED)
    draw.text((20 * S, py0 - 28 * S), "收敛代数", font=f_bold(15 * S), fill=DARK_TEXT)

    labels = [
        ("HI", 2, "HI\n(L=2)"),
        ("HELLO", 5, "HELLO\n(L=5)"),
        ("HELLO WORLD", 11, "HELLO WORLD\n(L=11)"),
        ("METHINKS IT IS LIKE A WEASEL", 28, "METHINKS...\n(L=28)"),
    ]
    bar_colors = [(56, 189, 248), (14, 165, 233), (37, 99, 235), (27, 54, 93)]
    n = len(labels)
    slot_w = (px1 - px0) / n
    bar_w = slot_w * 0.48
    trend_pts = []

    for i, (tstr, tlen, short_lbl) in enumerate(labels):
        runs = len_summary[tstr]
        avg = sum(runs) / len(runs)
        cx = px0 + (i + 0.5) * slot_w
        bh = (avg / max_y) * (py1 - py0)
        by0 = py1 - max(bh, 4 * S)
        draw.rounded_rectangle([cx - bar_w / 2, by0, cx + bar_w / 2, py1], radius=6 * S, fill=bar_colors[i])
        trend_pts.append((cx, py1 - bh))

        offsets = [-16 * S, 0, 16 * S]
        for rval, ox in zip(runs, offsets):
            ry = py1 - (rval / max_y) * (py1 - py0)
            draw.ellipse([cx + ox - 5 * S, ry - 5 * S, cx + ox + 5 * S, ry + 5 * S], fill=AMBER, outline=BG, width=2 * S)

        top_y = min(by0, py1 - (max(runs) / max_y) * (py1 - py0)) - 26 * S
        draw_pill_label(draw, cx, top_y, f"均值 {avg:.1f} 代", f_bold(14 * S), NAVY, bg=PANEL_BG, pad_x=6 * S, pad_y=3 * S)

        l1, l2 = short_lbl.split("\n")
        draw_centered_text(draw, cx, py1 + 20 * S, l1, f_bold(13 * S), DARK_TEXT)
        draw_centered_text(draw, cx, py1 + 40 * S, l2, f_reg(13 * S), MUTED)

    draw.line(trend_pts, fill=RED, width=3 * S)
    for tx, ty in trend_pts:
        draw.ellipse([tx - 4 * S, ty - 4 * S, tx + 4 * S, ty + 4 * S], fill=RED)
    # Re-draw labels cleanly on top of red trend line
    for i, (tstr, tlen, short_lbl) in enumerate(labels):
        runs = len_summary[tstr]
        avg = sum(runs) / len(runs)
        cx = px0 + (i + 0.5) * slot_w
        by0 = py1 - max((avg / max_y) * (py1 - py0), 4 * S)
        top_y = min(by0, py1 - (max(runs) / max_y) * (py1 - py0)) - 24 * S
        draw_pill_label(draw, cx, top_y, f"均值 {avg:.1f} 代", f_bold(14 * S), NAVY, bg=PANEL_BG, pad_x=6 * S, pad_y=3 * S)

    draw.rounded_rectangle([px0 + 18 * S, py0 + 14 * S, px0 + 275 * S, py0 + 82 * S], radius=6 * S, fill=BG, outline=GRID, width=2 * S)
    draw.rectangle([px0 + 30 * S, py0 + 26 * S, px0 + 50 * S, py0 + 40 * S], fill=BLUE)
    draw.text((px0 + 58 * S, py0 + 22 * S), "3次平均收敛代数", font=f_reg(13 * S), fill=DARK_TEXT)
    draw.ellipse([px0 + 34 * S, py0 + 52 * S, px0 + 46 * S, py0 + 64 * S], fill=AMBER, outline=DARK_TEXT)
    draw.text((px0 + 58 * S, py0 + 49 * S), "单次实测收敛代数（3次）", font=f_reg(13 * S), fill=DARK_TEXT)

    rx0, ry0, rx1, ry1 = 790 * S, 115 * S, 1060 * S, 495 * S
    draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=10 * S, fill=(241, 245, 249), outline=GRID, width=2 * S)
    draw.text((rx0 + 18 * S, ry0 + 18 * S), "GA 效率 vs 穷举搜索", font=f_bold(18 * S), fill=NAVY)
    draw.line([(rx0 + 16 * S, ry0 + 50 * S), (rx1 - 16 * S, ry0 + 50 * S)], fill=GRID, width=2 * S)

    rows_info = [
        ("L = 2 (HI)", "穷举空间：729", f"GA 均值：{sum(len_summary['HI'])/3:.1f} 代"),
        ("L = 5 (HELLO)", "穷举空间：1.4 × 10^7", f"GA 均值：{sum(len_summary['HELLO'])/3:.1f} 代"),
        ("L = 11", "穷举空间：5.6 × 10^15", f"GA 均值：{sum(len_summary['HELLO WORLD'])/3:.1f} 代"),
        ("L = 28", "穷举空间：1.2 × 10^40", f"GA 均值：{sum(len_summary['METHINKS IT IS LIKE A WEASEL'])/3:.1f} 代"),
    ]
    cy = ry0 + 68 * S
    for title, bf_txt, ga_txt in rows_info:
        draw.rounded_rectangle([rx0 + 16 * S, cy, rx1 - 16 * S, cy + 68 * S], radius=6 * S, fill=BG, outline=GRID, width=1 * S)
        draw.text((rx0 + 26 * S, cy + 8 * S), title, font=f_bold(13 * S), fill=NAVY)
        draw.text((rx0 + 26 * S, cy + 28 * S), bf_txt, font=f_reg(12 * S), fill=RED)
        draw.text((rx0 + 26 * S, cy + 46 * S), ga_txt, font=f_bold(12 * S), fill=TEAL)
        cy += 78 * S

    draw.text(
        (55 * S, 558 * S),
        "核心规律：目标串长度从 2 增至 28（搜索空间暴涨 10^37 倍），GA 收敛代数仅近似线性增长至 ~113 代。",
        font=f_bold(14 * S),
        fill=TEAL,
    )
    save_hi_res(img, FIG_DIR / "fig2_length_convergence.png", S)


# ============================================================
# Figure 3: Lesson 2 Fitness Function Redesign Comparison
# ============================================================
def make_fig3(task_a_curve, task_b_curve, task_c_curve, task_avgs):
    S = 2
    W, H = 1200 * S, 580 * S
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    draw.text((55 * S, 24 * S), "第2课时：适应度函数三项改造（A / B / C）实测对比", font=f_bold(25 * S), fill=NAVY)
    draw.text(
        (55 * S, 60 * S),
        "主循环与三大算子完全不变，仅替换 fitness 函数与满分阈值即可求解三类截然不同的问题",
        font=f_reg(15 * S),
        fill=MUTED,
    )

    lx0, ly0, lx1, ly1 = 90 * S, 120 * S, 625 * S, 495 * S
    draw.rounded_rectangle([lx0, ly0, lx1, ly1], radius=8 * S, fill=PANEL_BG, outline=GRID, width=2 * S)
    draw.text((lx0 + 10 * S, ly0 - 28 * S), "（a）归一化最优适应度演化曲线（L=11）", font=f_bold(16 * S), fill=NAVY)

    curves = [
        ("任务A：回文串 (满分11)", task_a_curve, 11.0, TEAL),
        ("任务B：5A3E计数 (满分8)", task_b_curve, 8.0, AMBER),
        ("任务C：位置加权 (满分66)", task_c_curve, 66.0, BLUE),
    ]
    max_g = max(max(int(r["generation"]) for r in c[1]) for c in curves)

    for pct in range(0, 101, 20):
        yy = ly1 - (pct / 100.0) * (ly1 - ly0)
        draw.line([(lx0, yy), (lx1, yy)], fill=GRID, width=1 * S)
        draw_right_text(draw, lx0 - 10 * S, yy, f"{pct}%", f_reg(13 * S), MUTED)
    for gv in range(0, max_g + 1, 15):
        xx = lx0 + (gv / max_g) * (lx1 - lx0)
        draw.line([(xx, ly0), (xx, ly1)], fill=GRID, width=1 * S)
        draw_centered_text(draw, xx, ly1 + 18 * S, str(gv), f_reg(13 * S), MUTED)
    draw_centered_text(draw, (lx0 + lx1) / 2, ly1 + 44 * S, "进化代数 (generation)", f_bold(14 * S), DARK_TEXT)

    for name, rows, max_f, col in curves:
        pts = [
            (
                lx0 + (int(r["generation"]) / max_g) * (lx1 - lx0),
                ly1 - (max(0.0, float(r["best-fitness"])) / max_f) * (ly1 - ly0),
            )
            for r in rows
        ]
        draw.line(pts, fill=col, width=4 * S)
        ex, ey = pts[-1]
        draw.ellipse([ex - 5 * S, ey - 5 * S, ex + 5 * S, ey + 5 * S], fill=col, outline=BG, width=2 * S)

    lgx0, lgy0, lgx1, lgy1 = lx1 - 245 * S, ly1 - 106 * S, lx1 - 14 * S, ly1 - 14 * S
    draw.rounded_rectangle([lgx0, lgy0, lgx1, lgy1], radius=6 * S, fill=BG, outline=GRID, width=2 * S)
    for idx, (name, _, _, col) in enumerate(curves):
        cy = lgy0 + 18 * S + idx * 28 * S
        draw.line([(lgx0 + 14 * S, cy + 6 * S), (lgx0 + 42 * S, cy + 6 * S)], fill=col, width=4 * S)
        draw.text((lgx0 + 50 * S, cy - 3 * S), name, font=f_bold(13 * S), fill=DARK_TEXT)

    rx0, ry0, rx1, ry1 = 685 * S, 120 * S, 1155 * S, 495 * S
    draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=8 * S, fill=PANEL_BG, outline=GRID, width=2 * S)
    draw.text((rx0 + 10 * S, ry0 - 28 * S), "（b）平均收敛代数对比（3次实测）", font=f_bold(16 * S), fill=NAVY)

    max_bar = 65.0
    for yv in range(0, 66, 15):
        yy = ry1 - (yv / max_bar) * (ry1 - ry0)
        draw.line([(rx0, yy), (rx1, yy)], fill=GRID, width=1 * S)
        draw_right_text(draw, rx0 - 10 * S, yy, str(yv), f_reg(13 * S), MUTED)

    groups = [
        ("任务A\n回文串", task_avgs["A_8"], task_avgs["A_11"]),
        ("任务B\n5A3E计数", task_avgs["B_8"], task_avgs["B_11"]),
        ("任务C\n位置加权", task_avgs["C_8"], task_avgs["C_11"]),
    ]
    g_slot = (rx1 - rx0) / len(groups)
    bw = g_slot * 0.28
    for i, (glbl, v8, v11) in enumerate(groups):
        gx = rx0 + (i + 0.5) * g_slot
        h8 = (v8 / max_bar) * (ry1 - ry0)
        draw.rounded_rectangle([gx - bw - 4 * S, ry1 - h8, gx - 4 * S, ry1], radius=5 * S, fill=NAVY)
        draw_centered_text(draw, gx - bw / 2 - 4 * S, ry1 - h8 - 14 * S, f"{v8:.1f}", f_bold(13 * S), NAVY)
        h11 = (v11 / max_bar) * (ry1 - ry0)
        draw.rounded_rectangle([gx + 4 * S, ry1 - h11, gx + bw + 4 * S, ry1], radius=5 * S, fill=TEAL)
        draw_centered_text(draw, gx + bw / 2 + 4 * S, ry1 - h11 - 14 * S, f"{v11:.1f}", f_bold(13 * S), TEAL)
        l1, l2 = glbl.split("\n")
        draw_centered_text(draw, gx, ry1 + 18 * S, l1, f_bold(13 * S), DARK_TEXT)
        draw_centered_text(draw, gx, ry1 + 37 * S, l2, f_reg(12 * S), MUTED)

    draw.rounded_rectangle([rx1 - 210 * S, ry0 + 12 * S, rx1 - 12 * S, ry0 + 74 * S], radius=6 * S, fill=BG, outline=GRID, width=2 * S)
    draw.rectangle([rx1 - 196 * S, ry0 + 23 * S, rx1 - 178 * S, ry0 + 35 * S], fill=NAVY)
    draw.text((rx1 - 170 * S, ry0 + 19 * S), "长度 8 (HELLO GA)", font=f_reg(12 * S), fill=DARK_TEXT)
    draw.rectangle([rx1 - 196 * S, ry0 + 47 * S, rx1 - 178 * S, ry0 + 59 * S], fill=TEAL)
    draw.text((rx1 - 170 * S, ry0 + 43 * S), "长度 11 (HELLO WORLD)", font=f_reg(12 * S), fill=DARK_TEXT)

    save_hi_res(img, FIG_DIR / "fig3_lesson2_fitness_tasks.png", S)


# ============================================================
# Figure 4: Lesson 3 Control Variable Experiments (3 panels)
# ============================================================
def make_fig4(mut_data, cross_data, pop_data):
    S = 2
    W, H = 1350 * S, 540 * S
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    draw.text((45 * S, 22 * S), "第3课时：三大核心参数控制变量实验（目标串长度 28，各 3 次实测）", font=f_bold(24 * S), fill=NAVY)
    draw.text(
        (45 * S, 56 * S),
        '基准配置：target = "METHINKS IT IS LIKE A WEASEL"，pop = 100，mutation = 0.01，crossover = 0.7（上限 2000 代）',
        font=f_reg(14 * S),
        fill=MUTED,
    )

    panels = [
        (55 * S, 115 * S, 455 * S, 455 * S, "（a）变异率 mutation-rate"),
        (505 * S, 115 * S, 895 * S, 455 * S, "（b）交叉率 crossover-rate"),
        (945 * S, 115 * S, 1315 * S, 455 * S, "（c）种群规模 pop-size"),
    ]

    px0, py0, px1, py1, title = panels[0]
    draw.rounded_rectangle([px0, py0, px1, py1], radius=8 * S, fill=PANEL_BG, outline=GRID, width=2 * S)
    draw.text((px0 + 6 * S, py0 - 26 * S), title, font=f_bold(16 * S), fill=NAVY)

    max_y = 2200.0
    for yv in [0, 500, 1000, 1500, 2000]:
        yy = py1 - (yv / max_y) * (py1 - py0)
        draw.line([(px0, yy), (px1, yy)], fill=GRID, width=1 * S)
        draw_right_text(draw, px0 - 8 * S, yy, str(yv), f_reg(12 * S), MUTED)
    y2000 = py1 - (2000 / max_y) * (py1 - py0)
    draw.line([(px0, y2000), (px1, y2000)], fill=RED, width=2 * S)
    draw.text((px0 + 8 * S, y2000 - 18 * S), "上限 2000 代（未收敛）", font=f_bold(11 * S), fill=RED)

    mut_keys = ["0", "0.001", "0.01", "0.05", "0.2"]
    slot = (px1 - px0) / len(mut_keys)
    bw = slot * 0.56
    for i, mk in enumerate(mut_keys):
        cx = px0 + (i + 0.5) * slot
        vals, conv = mut_data[mk]
        if not conv:
            bh = (2000 / max_y) * (py1 - py0)
            draw.rounded_rectangle([cx - bw / 2, py1 - bh, cx + bw / 2, py1], radius=5 * S, fill=(252, 165, 165), outline=RED, width=2 * S)
            draw_centered_text(draw, cx, py1 - bh / 2, "未收敛\n>2000", f_bold(12 * S), RED)
        else:
            avg = sum(vals) / len(vals)
            bh = (avg / max_y) * (py1 - py0)
            col = TEAL if mk in ("0.01", "0.05") else AMBER
            draw.rounded_rectangle([cx - bw / 2, py1 - bh, cx + bw / 2, py1], radius=5 * S, fill=col)
            draw_centered_text(draw, cx, py1 - bh - 14 * S, f"{avg:.0f}", f_bold(13 * S), DARK_TEXT)
        draw_centered_text(draw, cx, py1 + 18 * S, mk, f_bold(13 * S), DARK_TEXT)
    draw_centered_text(draw, (px0 + px1) / 2, py1 + 42 * S, "两端未收敛，中间呈典型 U 型最优区间", f_reg(12 * S), RED)

    px0, py0, px1, py1, title = panels[1]
    draw.rounded_rectangle([px0, py0, px1, py1], radius=8 * S, fill=PANEL_BG, outline=GRID, width=2 * S)
    draw.text((px0 + 6 * S, py0 - 26 * S), title, font=f_bold(16 * S), fill=NAVY)

    max_y = 250.0
    for yv in [0, 50, 100, 150, 200, 250]:
        yy = py1 - (yv / max_y) * (py1 - py0)
        draw.line([(px0, yy), (px1, yy)], fill=GRID, width=1 * S)
        draw_right_text(draw, px0 - 8 * S, yy, str(yv), f_reg(12 * S), MUTED)

    cross_keys = ["0", "0.3", "0.7", "1"]
    cross_lbls = ["0", "0.3", "0.7", "1.0"]
    slot = (px1 - px0) / len(cross_keys)
    bw = slot * 0.50
    pts = []
    for i, (ck, cl) in enumerate(zip(cross_keys, cross_lbls)):
        cx = px0 + (i + 0.5) * slot
        vals = cross_data[ck]
        avg = sum(vals) / len(vals)
        bh = (avg / max_y) * (py1 - py0)
        draw.rounded_rectangle([cx - bw / 2, py1 - bh, cx + bw / 2, py1], radius=5 * S, fill=BLUE)
        draw_centered_text(draw, cx, py1 + 18 * S, cl, f_bold(13 * S), DARK_TEXT)
        pts.append((cx, py1 - bh))
    draw.line(pts, fill=AMBER, width=3 * S)
    for (tx, ty), ck in zip(pts, cross_keys):
        draw.ellipse([tx - 4 * S, ty - 4 * S, tx + 4 * S, ty + 4 * S], fill=AMBER, outline=BG, width=1 * S)
        avg = sum(cross_data[ck]) / len(cross_data[ck])
        draw_pill_label(draw, tx, ty - 22 * S, f"{avg:.1f}", f_bold(13 * S), NAVY, bg=PANEL_BG, pad_x=4 * S, pad_y=2 * S)
    draw_centered_text(draw, (px0 + px1) / 2, py1 + 42 * S, "交叉率越高，好片段重组越快（单调加速）", f_reg(12 * S), BLUE)

    px0, py0, px1, py1, title = panels[2]
    draw.rounded_rectangle([px0, py0, px1, py1], radius=8 * S, fill=PANEL_BG, outline=GRID, width=2 * S)
    draw.text((px0 + 6 * S, py0 - 26 * S), title, font=f_bold(16 * S), fill=NAVY)

    max_y = 1300.0
    for yv in [0, 300, 600, 900, 1200]:
        yy = py1 - (yv / max_y) * (py1 - py0)
        draw.line([(px0, yy), (px1, yy)], fill=GRID, width=1 * S)
        draw_right_text(draw, px0 - 8 * S, yy, str(yv), f_reg(12 * S), MUTED)

    pop_keys = ["10", "50", "100", "200"]
    slot = (px1 - px0) / len(pop_keys)
    bw = slot * 0.50
    pts = []
    pop_cols = [RED, AMBER, BLUE, TEAL]
    for i, pk in enumerate(pop_keys):
        cx = px0 + (i + 0.5) * slot
        vals = pop_data[pk]
        avg = sum(vals) / len(vals)
        bh = (avg / max_y) * (py1 - py0)
        draw.rounded_rectangle([cx - bw / 2, py1 - bh, cx + bw / 2, py1], radius=5 * S, fill=pop_cols[i])
        draw_centered_text(draw, cx, py1 + 18 * S, pk, f_bold(13 * S), DARK_TEXT)
        pts.append((cx, py1 - bh))
    draw.line(pts, fill=NAVY, width=3 * S)
    for (tx, ty), pk in zip(pts, pop_keys):
        draw.ellipse([tx - 4 * S, ty - 4 * S, tx + 4 * S, ty + 4 * S], fill=NAVY, outline=BG, width=1 * S)
        avg = sum(pop_data[pk]) / len(pop_data[pk])
        draw_pill_label(draw, tx, ty - 22 * S, f"{avg:.0f}", f_bold(13 * S), DARK_TEXT, bg=PANEL_BG, pad_x=4 * S, pad_y=2 * S)
    draw_centered_text(draw, (px0 + px1) / 2, py1 + 42 * S, "种群越大，基因多样性越高、收敛代数骤降", f_reg(12 * S), TEAL)

    save_hi_res(img, FIG_DIR / "fig4_lesson3_control_vars.png", S)


# ============================================================
# Figure 5: Lesson 3 GA Flowchart with 3 Operators Annotated
# ============================================================
def make_fig5():
    S = 2
    W, H = 960 * S, 680 * S
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    draw.text((40 * S, 20 * S), "第3课时：遗传算法核心流程图与三大算子标注", font=f_bold(24 * S), fill=NAVY)
    draw.line([(40 * S, 58 * S), (920 * S, 58 * S)], fill=GRID, width=2 * S)

    cx = 360 * S
    box_w = 340 * S
    box_h = 58 * S

    def arrow_down(x, y1, y2, col=NAVY):
        draw.line([(x, y1), (x, y2 - 8 * S)], fill=col, width=3 * S)
        draw.polygon([(x, y2), (x - 7 * S, y2 - 12 * S), (x + 7 * S, y2 - 12 * S)], fill=col)

    def box(y, title, sub, fill_bg, outline_col, badge=None, badge_col=NAVY):
        x0, y0, x1, y1 = cx - box_w / 2, y, cx + box_w / 2, y + box_h
        draw.rounded_rectangle([x0, y0, x1, y1], radius=10 * S, fill=fill_bg, outline=outline_col, width=3 * S)
        if badge:
            draw.rounded_rectangle([x0 + 10 * S, y0 + 13 * S, x0 + 96 * S, y0 + 45 * S], radius=6 * S, fill=badge_col)
            draw_centered_text(draw, x0 + 53 * S, y0 + 29 * S, badge, f_bold(13 * S), BG)
            draw.text((x0 + 108 * S, y0 + 10 * S), title, font=f_bold(15 * S), fill=DARK_TEXT)
            draw.text((x0 + 108 * S, y0 + 32 * S), sub, font=f_reg(12 * S), fill=MUTED)
        else:
            draw_centered_text(draw, cx, y0 + 20 * S, title, f_bold(16 * S), DARK_TEXT)
            draw_centered_text(draw, cx, y0 + 42 * S, sub, f_reg(12 * S), MUTED)
        return y1

    y = 78 * S
    y_end = box(y, "随机产生初始种群", "pop-size = 100 个随机字符列表", PANEL_BG, NAVY)
    arrow_down(cx, y_end, y_end + 32 * S)

    y2 = y_end + 32 * S
    y2_end = box(y2, "计算适应度 & 终止判定", "fitness = 匹配字符数，达满分则收敛", LIGHT_BLUE_BG, BLUE)
    mid_y2 = (y2 + y2_end) / 2
    draw.line([(cx + box_w / 2, mid_y2), (650 * S, mid_y2)], fill=TEAL, width=3 * S)
    draw.polygon([(658 * S, mid_y2), (646 * S, mid_y2 - 7 * S), (646 * S, mid_y2 + 7 * S)], fill=TEAL)
    draw.text((555 * S, mid_y2 - 24 * S), "是（收敛）", font=f_bold(13 * S), fill=TEAL)
    draw.rounded_rectangle([660 * S, y2 + 6 * S, 890 * S, y2_end - 6 * S], radius=22 * S, fill=TEAL)
    draw_centered_text(draw, 775 * S, mid_y2, "结束：输出最优答案", f_bold(15 * S), BG)

    arrow_down(cx, y2_end, y2_end + 36 * S)
    draw.text((cx + 12 * S, y2_end + 6 * S), "否（继续进化）", font=f_bold(12 * S), fill=MUTED)

    def left_arrow_note(y_top, title, sub, col):
        ay = y_top + 22 * S
        draw.polygon([(548 * S, ay), (562 * S, ay - 7 * S), (562 * S, ay + 7 * S)], fill=col)
        draw.text((572 * S, y_top + 10 * S), title, font=f_bold(14 * S), fill=col)
        draw.text((572 * S, y_top + 34 * S), sub, font=f_reg(13 * S), fill=MUTED)

    y3 = y2_end + 36 * S
    y3_end = box(y3, "挑出较好的个体", "推动「利用」已有好基因", LIGHT_BLUE_BG, BLUE, badge="① 选择", badge_col=BLUE)
    left_arrow_note(y3, "锦标赛选择（select-parent）", "随机抽 3 个个体取 fitness 最优", BLUE)
    arrow_down(cx, y3_end, y3_end + 32 * S)

    y4 = y3_end + 32 * S
    y4_end = box(y4, "拼接两个父代片段", "重组双方优质基因积木块", LIGHT_TEAL_BG, TEAL, badge="② 交叉", badge_col=TEAL)
    left_arrow_note(y4, "单点交叉（crossover）", "以 crossover-rate=0.7 切开拼接", TEAL)
    arrow_down(cx, y4_end, y4_end + 32 * S)

    y5 = y4_end + 32 * S
    y5_end = box(y5, "小概率随机改动字符", "注入新基因，维持「探索」能力", LIGHT_AMBER_BG, AMBER, badge="③ 变异", badge_col=AMBER)
    left_arrow_note(y5, "逐字符变异（mutate）", "每个字符以 mutation-rate=0.01 变异", AMBER)
    arrow_down(cx, y5_end, y5_end + 32 * S)

    y6 = y5_end + 32 * S
    y6_end = box(y6, "新种群替换旧种群（generation + 1）", "当代最优 1 个直接保留：精英保留 Elitism", (243, 232, 255), PURPLE)

    lx = 110 * S
    mid_y6 = (y6 + y6_end) / 2
    draw.line([(cx - box_w / 2, mid_y6), (lx, mid_y6)], fill=NAVY, width=3 * S)
    draw.line([(lx, mid_y6), (lx, mid_y2)], fill=NAVY, width=3 * S)
    draw.line([(lx, mid_y2), (cx - box_w / 2 - 8 * S, mid_y2)], fill=NAVY, width=3 * S)
    draw.polygon(
        [(cx - box_w / 2, mid_y2), (cx - box_w / 2 - 12 * S, mid_y2 - 7 * S), (cx - box_w / 2 - 12 * S, mid_y2 + 7 * S)],
        fill=NAVY,
    )
    draw_centered_text(draw, lx - 38 * S, (mid_y2 + mid_y6) / 2 - 12 * S, "迭代", f_bold(14 * S), NAVY)
    draw_centered_text(draw, lx - 38 * S, (mid_y2 + mid_y6) / 2 + 12 * S, "循环", f_bold(14 * S), NAVY)

    save_hi_res(img, FIG_DIR / "fig5_ga_flowchart.png", S)


# ============================================================
# Figure 6: Mutation Rate Extremes (for PPT)
# ============================================================
def make_fig6(mut_rows):
    S = 2
    W, H = 1100 * S, 520 * S
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    draw.text((40 * S, 20 * S), "变异率 U 型收敛曲线与两端极端失灵机制", font=f_bold(24 * S), fill=NAVY)

    by_m = defaultdict(list)
    for r in mut_rows:
        by_m[r["mutation-rate"]].append(r)

    px0, py0, px1, py1 = 90 * S, 85 * S, 1050 * S, 395 * S
    draw.rounded_rectangle([px0, py0, px1, py1], radius=8 * S, fill=PANEL_BG, outline=GRID, width=2 * S)

    mut_keys = ["0", "0.001", "0.01", "0.05", "0.2"]
    slot = (px1 - px0) / len(mut_keys)
    draw.rectangle([px0, py0, px0 + slot, py1], fill=(254, 242, 242))
    draw.rectangle([px1 - slot, py0, px1, py1], fill=(254, 242, 242))
    draw.rectangle([px0 + 2 * slot, py0, px0 + 4 * slot, py1], fill=(240, 253, 250))

    max_y = 2200.0
    for yv in [0, 500, 1000, 1500, 2000]:
        yy = py1 - (yv / max_y) * (py1 - py0)
        draw.line([(px0, yy), (px1, yy)], fill=GRID, width=1 * S)
        draw_right_text(draw, px0 - 10 * S, yy, str(yv), f_reg(13 * S), MUTED)

    y2000 = py1 - (2000 / max_y) * (py1 - py0)
    draw.line([(px0, y2000), (px1, y2000)], fill=RED, width=2 * S)

    bw = slot * 0.44
    u_pts = []
    bar_meta = []
    for i, mk in enumerate(mut_keys):
        cx = px0 + (i + 0.5) * slot
        recs = by_m[mk]
        gens = [int(r["generation"]) for r in recs]
        fits = [int(r["best-fitness"]) for r in recs]
        conv = all(f == 28 for f in fits)
        val = 2000 if not conv else sum(gens) / len(gens)
        bh = (val / max_y) * (py1 - py0)
        col = (248, 113, 113) if not conv else (TEAL if mk in ("0.01", "0.05") else AMBER)
        draw.rounded_rectangle([cx - bw / 2, py1 - bh, cx + bw / 2, py1], radius=6 * S, fill=col)
        u_pts.append((cx, py1 - bh))
        bar_meta.append((cx, py1 - bh, conv, val, max(fits)))
        draw_centered_text(draw, cx, py1 + 22 * S, f"mut = {mk}", f_bold(14 * S), DARK_TEXT)

    draw.line(u_pts, fill=NAVY, width=4 * S)
    for tx, ty in u_pts:
        draw.ellipse([tx - 6 * S, ty - 6 * S, tx + 6 * S, ty + 6 * S], fill=NAVY, outline=BG, width=2 * S)
    for cx, top_y, conv, val, max_f in bar_meta:
        if not conv:
            mid_y = (top_y + py1) / 2
            draw_centered_text(draw, cx, mid_y - 12 * S, "2000 代未收敛", f_bold(14 * S), (153, 27, 27))
            draw_centered_text(draw, cx, mid_y + 12 * S, f"最高适应度 {max_f}/28", f_reg(13 * S), (153, 27, 27))
        else:
            draw_pill_label(draw, cx, top_y - 28 * S, f"均值 {val:.1f} 代", f_bold(14 * S), DARK_TEXT, bg=BG, pad_x=6 * S, pad_y=3 * S)

    draw.rounded_rectangle([90 * S, 435 * S, 405 * S, 502 * S], radius=8 * S, fill=LIGHT_RED_BG, outline=RED, width=2 * S)
    draw.text((104 * S, 444 * S), "左端极端 (mut = 0)：过度利用", font=f_bold(14 * S), fill=RED)
    draw.text((104 * S, 468 * S), "零新基因注入，缺失字母永远补不齐，卡死 13~16 分", font=f_reg(12 * S), fill=DARK_TEXT)

    draw.rounded_rectangle([425 * S, 435 * S, 725 * S, 502 * S], radius=8 * S, fill=LIGHT_TEAL_BG, outline=TEAL, width=2 * S)
    draw.text((439 * S, 444 * S), "黄金平衡区 (0.01 ~ 0.05)", font=f_bold(14 * S), fill=TEAL)
    draw.text((439 * S, 468 * S), "既保住好片段又适度创新，约 120~156 代高效收敛", font=f_reg(12 * S), fill=DARK_TEXT)

    draw.rounded_rectangle([745 * S, 435 * S, 1050 * S, 502 * S], radius=8 * S, fill=LIGHT_RED_BG, outline=RED, width=2 * S)
    draw.text((759 * S, 444 * S), "右端极端 (mut = 0.2)：过度探索", font=f_bold(14 * S), fill=RED)
    draw.text((759 * S, 468 * S), "每代平均破坏 5.6 个字母，好基因被抹平退化为随机", font=f_reg(12 * S), fill=DARK_TEXT)

    save_hi_res(img, FIG_DIR / "fig6_mutation_zoom.png", S)


# ============================================================
# Figure 7: Lesson 4 TSP Best Route + Convergence Curve
# ============================================================
def make_fig7(best_tour, best_len, best_curve, def_curve):
    S = 2
    W, H = 1260 * S, 600 * S
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    draw.text((48 * S, 22 * S), "第4课时：GA 解 20 城市旅行商问题（TSP）最优路线与收敛曲线", font=f_bold(24 * S), fill=NAVY)
    draw.text(
        (48 * S, 56 * S),
        f"最佳参数组合：pop = 250，mutation = 0.45，crossover = 0.90（实测最优闭环长度 = {best_len:.2f}，优于参考值 131）",
        font=f_reg(14 * S),
        fill=TEAL,
    )

    # Left panel: 20-city Optimal Tour Map (0..29 x 0..29)
    mx0, my0, mx1, my1 = 70 * S, 115 * S, 540 * S, 545 * S
    draw.rounded_rectangle([mx0, my0, mx1, my1], radius=10 * S, fill=PANEL_BG, outline=GRID, width=2 * S)
    draw.text((mx0 + 4 * S, my0 - 26 * S), f"（a）最优环游路线（长度 {best_len:.2f}，无交叉闭环）", font=f_bold(15 * S), fill=NAVY)

    pad = 26 * S

    def cx_map(x):
        return mx0 + pad + (x / 29.0) * (mx1 - mx0 - 2 * pad)

    def cy_map(y):
        return my1 - pad - (y / 29.0) * (my1 - my0 - 2 * pad)

    # Coordinate grid
    for v in range(0, 30, 5):
        gx = cx_map(v)
        gy = cy_map(v)
        draw.line([(gx, my0 + 8 * S), (gx, my1 - 8 * S)], fill=GRID, width=1 * S)
        draw.line([(mx0 + 8 * S, gy), (mx1 - 8 * S, gy)], fill=GRID, width=1 * S)
        draw_centered_text(draw, gx, my1 + 14 * S, str(v), f_reg(11 * S), MUTED)
        draw_right_text(draw, mx0 - 8 * S, gy, str(v), f_reg(11 * S), MUTED)

    # Draw closed route path + direction arrows
    n_c = len(best_tour)
    for i in range(n_c):
        a = best_tour[i]
        b = best_tour[(i + 1) % n_c]
        x1, y1 = cx_map(CITY_X[a]), cy_map(CITY_Y[a])
        x2, y2 = cx_map(CITY_X[b]), cy_map(CITY_Y[b])
        draw.line([(x1, y1), (x2, y2)], fill=RED, width=3 * S)
        # Small midpoint arrowhead
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ang = math.atan2(y2 - y1, x2 - x1)
        alen = 8 * S
        p1 = (mx + math.cos(ang) * alen * 0.6, my + math.sin(ang) * alen * 0.6)
        p2 = (mx + math.cos(ang + 2.5) * alen, my + math.sin(ang + 2.5) * alen)
        p3 = (mx + math.cos(ang - 2.5) * alen, my + math.sin(ang - 2.5) * alen)
        draw.polygon([p1, p2, p3], fill=RED)

    # Draw cities on top
    for cid in range(20):
        px, py = cx_map(CITY_X[cid]), cy_map(CITY_Y[cid])
        r = 10 * S
        col = TEAL if cid == best_tour[0] else BLUE
        draw.ellipse([px - r, py - r, px + r, py + r], fill=col, outline=BG, width=2 * S)
        draw_centered_text(draw, px, py - 1 * S, str(cid), f_bold(10 * S), BG)

    # Right panel: Convergence curve comparison (Best vs Default)
    px0, py0, px1, py1 = 620 * S, 115 * S, 1215 * S, 545 * S
    draw.rounded_rectangle([px0, py0, px1, py1], radius=10 * S, fill=PANEL_BG, outline=GRID, width=2 * S)
    draw.text((px0 + 4 * S, my0 - 26 * S), "（b）路径长度演化曲线（最佳组合 vs 默认参数）", font=f_bold(15 * S), fill=NAVY)

    max_g = 500.0
    min_y, max_y = 110.0, 320.0

    def gx_map(g):
        return px0 + (g / max_g) * (px1 - px0)

    def gy_map(v):
        return py1 - ((v - min_y) / (max_y - min_y)) * (py1 - py0)

    for yv in [120, 160, 200, 240, 280, 320]:
        yy = gy_map(yv)
        draw.line([(px0, yy), (px1, yy)], fill=GRID, width=1 * S)
        draw_right_text(draw, px0 - 10 * S, yy, str(yv), f_reg(12 * S), MUTED)
    for gv in range(0, 501, 100):
        xx = gx_map(gv)
        draw.line([(xx, py0), (xx, py1)], fill=GRID, width=1 * S)
        draw_centered_text(draw, xx, py1 + 16 * S, str(gv), f_reg(12 * S), MUTED)
    draw_centered_text(draw, (px0 + px1) / 2, py1 + 40 * S, "进化代数 (generation)", f_bold(14 * S), DARK_TEXT)

    # Reference line 131
    y131 = gy_map(131.0)
    for xx in range(int(px0), int(px1), 14 * S):
        draw.line([(xx, y131), (min(xx + 8 * S, px1), y131)], fill=AMBER, width=2 * S)
    draw.text((px1 - 195 * S, y131 - 20 * S), "指导书参考值 ≈ 131", font=f_bold(12 * S), fill=AMBER)

    # Best curve: mean (light teal) & best (deep teal)
    pts_b_mean = [(gx_map(int(r["generation"])), gy_map(min(max_y, float(r["mean-tour-length"])))) for r in best_curve]
    pts_b_best = [(gx_map(int(r["generation"])), gy_map(float(r["best-length"]))) for r in best_curve]
    pts_d_best = [(gx_map(int(r["generation"])), gy_map(float(r["best-length"]))) for r in def_curve]

    draw.line(pts_b_mean, fill=(148, 163, 184), width=2 * S)
    draw.line(pts_d_best, fill=BLUE, width=3 * S)
    draw.line(pts_b_best, fill=RED, width=4 * S)

    # Annotate convergence point
    first_opt = next((int(r["generation"]) for r in best_curve if float(r["best-length"]) <= 127.5), 500)
    ox, oy = gx_map(first_opt), gy_map(127.47)
    draw.ellipse([ox - 6 * S, oy - 6 * S, ox + 6 * S, oy + 6 * S], fill=TEAL, outline=BG, width=2 * S)
    draw.line([(ox + 6 * S, oy - 6 * S), (ox + 45 * S, oy - 54 * S)], fill=TEAL, width=2 * S)
    draw_pill_label(draw, ox + 110 * S, oy - 66 * S, f"第 {first_opt} 代直达最优 127.47!", f_bold(13 * S), TEAL, bg=LIGHT_TEAL_BG, pad_x=8 * S, pad_y=4 * S)

    # Legend top-right
    lgx0, lgy0, lgx1, lgy1 = px1 - 285 * S, py0 + 16 * S, px1 - 14 * S, py0 + 114 * S
    draw.rounded_rectangle([lgx0, lgy0, lgx1, lgy1], radius=8 * S, fill=BG, outline=GRID, width=2 * S)
    draw.line([(lgx0 + 14 * S, lgy0 + 24 * S), (lgx0 + 46 * S, lgy0 + 24 * S)], fill=RED, width=4 * S)
    draw.text((lgx0 + 54 * S, lgy0 + 14 * S), "最佳组合最优路径（250/0.4/0.9）", font=f_bold(12 * S), fill=DARK_TEXT)
    draw.line([(lgx0 + 14 * S, lgy0 + 52 * S), (lgx0 + 46 * S, lgy0 + 52 * S)], fill=BLUE, width=3 * S)
    draw.text((lgx0 + 54 * S, lgy0 + 42 * S), "默认参数最优路径（100/0.3/0.7）", font=f_reg(12 * S), fill=DARK_TEXT)
    draw.line([(lgx0 + 14 * S, lgy0 + 80 * S), (lgx0 + 46 * S, lgy0 + 80 * S)], fill=(148, 163, 184), width=2 * S)
    draw.text((lgx0 + 54 * S, lgy0 + 70 * S), "最佳组合种群平均路径长度", font=f_reg(12 * S), fill=MUTED)

    save_hi_res(img, FIG_DIR / "fig7_tsp_route_and_curve.png", S)


# ============================================================
# Figure 8: Lesson 4 TSP 3-Round Tuning Comparison
# ============================================================
def make_fig8(r1_pop, r2_mut, r3_cross, best_combo_avg):
    S = 2
    W, H = 1350 * S, 520 * S
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    draw.text((45 * S, 20 * S), "第4课时：TSP 三轮控制变量调参实验结果对比（300 代，每组 3 次实测）", font=f_bold(24 * S), fill=NAVY)
    draw.text(
        (45 * S, 54 * S),
        f"数值越低代表路径越短；最佳组合（pop=250, mut=0.45, cross=0.9, 500代）5 次均值达 {best_combo_avg:.2f}，最优 127.47",
        font=f_reg(14 * S),
        fill=TEAL,
    )

    panels = [
        (60 * S, 110 * S, 455 * S, 440 * S, "第1轮：种群规模 pop-size", ["50", "100", "200", "300"], r1_pop, "300"),
        (510 * S, 110 * S, 905 * S, 440 * S, "第2轮：交换变异率 mutation-rate", ["0.05", "0.15", "0.3", "0.5", "0.7"], r2_mut, "0.5"),
        (960 * S, 110 * S, 1320 * S, 440 * S, "第3轮：OX交叉率 crossover-rate", ["0.3", "0.5", "0.7", "0.9", "1"], r3_cross, "0.9"),
    ]
    min_y, max_y = 120.0, 160.0

    for px0, py0, px1, py1, title, keys, data_map, best_k in panels:
        draw.rounded_rectangle([px0, py0, px1, py1], radius=8 * S, fill=PANEL_BG, outline=GRID, width=2 * S)
        draw.text((px0 + 4 * S, py0 - 26 * S), title, font=f_bold(15 * S), fill=NAVY)
        for yv in [120, 130, 140, 150, 160]:
            yy = py1 - ((yv - min_y) / (max_y - min_y)) * (py1 - py0)
            draw.line([(px0, yy), (px1, yy)], fill=GRID, width=1 * S)
            draw_right_text(draw, px0 - 8 * S, yy, str(yv), f_reg(12 * S), MUTED)
        # Reference line 131
        y131 = py1 - ((131.0 - min_y) / (max_y - min_y)) * (py1 - py0)
        for xx in range(int(px0), int(px1), 12 * S):
            draw.line([(xx, y131), (min(xx + 6 * S, px1), y131)], fill=AMBER, width=2 * S)

        slot = (px1 - px0) / len(keys)
        bw = slot * 0.54
        pts = []
        avgs = []
        for i, k in enumerate(keys):
            cx = px0 + (i + 0.5) * slot
            vals = data_map[k]
            avg = sum(vals) / len(vals)
            avgs.append(avg)
            bh = ((avg - min_y) / (max_y - min_y)) * (py1 - py0)
            col = TEAL if k == best_k else (RED if avg > 148 else BLUE)
            draw.rounded_rectangle([cx - bw / 2, py1 - bh, cx + bw / 2, py1], radius=5 * S, fill=col)
            lbl = "1.0" if k == "1" else k
            draw_centered_text(draw, cx, py1 + 18 * S, lbl, f_bold(12 * S), DARK_TEXT)
            pts.append((cx, py1 - bh))
        draw.line(pts, fill=NAVY, width=2 * S)
        for (tx, ty), avg in zip(pts, avgs):
            draw.ellipse([tx - 3 * S, ty - 3 * S, tx + 3 * S, ty + 3 * S], fill=NAVY)
            draw_pill_label(draw, tx, ty - 20 * S, f"{avg:.1f}", f_bold(12 * S), DARK_TEXT, bg=PANEL_BG, pad_x=4 * S, pad_y=2 * S)

    draw.text(
        (60 * S, 480 * S),
        "调参规律：提高种群规模（250~300）+ 中高交换变异率（0.45~0.50）+ 高 OX 交叉率（0.90），稳定打破交叉边局部最优！",
        font=f_bold(14 * S),
        fill=NAVY,
    )
    save_hi_res(img, FIG_DIR / "fig8_tsp_tuning.png", S)


# ============================================================
# DOCX Helpers
# ============================================================
def set_cell_text(cell, text: str, bold=False, color=None, align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=10):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size_pt)
    run.font.name = "微软雅黑"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    if color:
        run.font.color.rgb = RGBColor(*color)


def insert_paragraph_after(paragraph, text="", bold=False, color=None, size_pt=10.5, space_before=3, space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    p = Paragraph(new_p, paragraph._parent)
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    if text:
        run = p.add_run(text)
        run.bold = bold
        run.font.size = Pt(size_pt)
        run.font.name = "微软雅黑"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        if color:
            run.font.color.rgb = RGBColor(*color)
    return p


def insert_image_after(paragraph, img_path: Path, width_in: float, caption: str):
    p_img = insert_paragraph_after(paragraph, "", space_before=6, space_after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
    run = p_img.add_run()
    run.add_picture(str(img_path), width=Inches(width_in))
    p_cap = insert_paragraph_after(
        p_img, caption, bold=False, color=(90, 100, 115), size_pt=9.5, space_before=1, space_after=6, align=WD_ALIGN_PARAGRAPH.CENTER
    )
    return p_cap


def insert_table_after(paragraph, headers, rows_data):
    doc = paragraph._parent
    tbl = doc.add_table(rows=1 + len(rows_data), cols=len(headers), width=Inches(6.2))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = tbl._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for bname in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{bname}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:color"), "CBD5E1")
        borders.append(b)
    tblPr.append(borders)

    for j, h in enumerate(headers):
        cell = tbl.rows[0].cells[j]
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "1B365D")
        tcPr.append(shd)
        set_cell_text(cell, h, bold=True, color=(255, 255, 255), size_pt=9.5)

    for i, rdata in enumerate(rows_data):
        for j, val in enumerate(rdata):
            cell = tbl.rows[i + 1].cells[j]
            if i % 2 == 1:
                tcPr = cell._tc.get_or_add_tcPr()
                shd = OxmlElement("w:shd")
                shd.set(qn("w:fill"), "F8FAFC")
                tcPr.append(shd)
            set_cell_text(cell, str(val), bold=(j == 0), color=(30, 41, 59), size_pt=9.5)

    paragraph._p.addnext(tbl._tbl)
    return tbl


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load Lessons 1-3 CSVs
    warmup_rows = sorted(read_bs_csv("lesson1_warmup.csv"), key=lambda r: int(r["[run number]"]))
    len_rows = sorted(read_bs_csv("lesson1_length_compare.csv"), key=lambda r: int(r["[run number]"]))
    curve1_rows = sorted(read_bs_csv("lesson1_fitness_curve.csv"), key=lambda r: int(r["generation"]))
    change_rows = sorted(read_bs_csv("lesson2_change_target.csv"), key=lambda r: int(r["[run number]"]))

    taskA_rows = sorted(read_bs_csv("lesson2_taskA_palindrome.csv"), key=lambda r: int(r["[run number]"]))
    taskA_curve = sorted(read_bs_csv("lesson2_taskA_curve.csv"), key=lambda r: int(r["generation"]))
    taskB_rows = sorted(read_bs_csv("lesson2_taskB_countAE.csv"), key=lambda r: int(r["[run number]"]))
    taskB_curve = sorted(read_bs_csv("lesson2_taskB_curve.csv"), key=lambda r: int(r["generation"]))
    taskC_rows = sorted(read_bs_csv("lesson2_taskC_weighted.csv"), key=lambda r: int(r["[run number]"]))
    taskC_curve = sorted(read_bs_csv("lesson2_taskC_curve.csv"), key=lambda r: int(r["generation"]))

    mut_rows = sorted(read_bs_csv("lesson3_mutation_rate.csv"), key=lambda r: int(r["[run number]"]))
    cross_rows = sorted(read_bs_csv("lesson3_crossover_rate.csv"), key=lambda r: int(r["[run number]"]))
    pop_rows = sorted(read_bs_csv("lesson3_pop_size.csv"), key=lambda r: int(r["[run number]"]))

    # Load Lesson 4 TSP CSVs
    tsp_def = sorted(read_bs_csv("lesson4_tsp_default.csv"), key=lambda r: int(r["[run number]"]))
    tsp_def_curve = sorted(read_bs_csv("lesson4_tsp_default_curve.csv"), key=lambda r: int(r["generation"]))
    tsp_r1 = sorted(read_bs_csv("lesson4_tsp_round1_pop.csv"), key=lambda r: int(r["[run number]"]))
    tsp_r2 = sorted(read_bs_csv("lesson4_tsp_round2_mut.csv"), key=lambda r: int(r["[run number]"]))
    tsp_r3 = sorted(read_bs_csv("lesson4_tsp_round3_cross.csv"), key=lambda r: int(r["[run number]"]))
    tsp_best = sorted(read_bs_csv("lesson4_tsp_best_combo.csv"), key=lambda r: int(r["[run number]"]))
    tsp_best_curve = sorted(read_bs_csv("lesson4_tsp_best_curve.csv"), key=lambda r: int(r["generation"]))

    len_summary = defaultdict(list)
    for r in len_rows:
        len_summary[r["target-string"]].append(int(r["generation"]))

    def group_task(rows):
        d = defaultdict(list)
        for r in rows:
            d[r["target-string"]].append((int(r["generation"]), int(r["best-fitness"]), r["best-string"]))
        return d

    tA = group_task(taskA_rows)
    tB = group_task(taskB_rows)
    tC = group_task(taskC_rows)
    task_avgs = {
        "A_8": sum(x[0] for x in tA["HELLO GA"]) / 3,
        "A_11": sum(x[0] for x in tA["HELLO WORLD"]) / 3,
        "B_8": sum(x[0] for x in tB["HELLO GA"]) / 3,
        "B_11": sum(x[0] for x in tB["HELLO WORLD"]) / 3,
        "C_8": sum(x[0] for x in tC["HELLO GA"]) / 3,
        "C_11": sum(x[0] for x in tC["HELLO WORLD"]) / 3,
    }

    mut_by_k = defaultdict(list)
    for r in mut_rows:
        mut_by_k[r["mutation-rate"]].append((int(r["generation"]), int(r["best-fitness"])))
    mut_plot_data = {mk: ([g for g, _ in items], all(f == 28 for _, f in items)) for mk, items in mut_by_k.items()}

    cross_by_k = defaultdict(list)
    for r in cross_rows:
        cross_by_k[r["crossover-rate"]].append(int(r["generation"]))

    pop_by_k = defaultdict(list)
    for r in pop_rows:
        pop_by_k[r["pop-size"]].append(int(r["generation"]))

    # TSP aggregations
    def_lens = [float(r["best-length"]) for r in tsp_def]
    def_avg = sum(def_lens) / len(def_lens)

    r1_pop = defaultdict(list)
    for r in tsp_r1:
        r1_pop[r["pop-size"]].append(float(r["best-length"]))

    r2_mut = defaultdict(list)
    for r in tsp_r2:
        r2_mut[r["mutation-rate"]].append(float(r["best-length"]))

    r3_cross = defaultdict(list)
    for r in tsp_r3:
        r3_cross[r["crossover-rate"]].append(float(r["best-length"]))

    best_by_cfg = defaultdict(list)
    for r in tsp_best:
        key = (r["pop-size"], r["mutation-rate"], r["crossover-rate"], r["max-generations"])
        best_by_cfg[key].append((float(r["best-length"]), r["best-tour"]))
    best_cfg_key = ("250", "0.45", "0.9", "500")
    best_cfg_runs = best_by_cfg[best_cfg_key]
    best_combo_avg = sum(x[0] for x in best_cfg_runs) / len(best_cfg_runs)
    best_combo_min = min(x[0] for x in best_cfg_runs)
    best_tour_list = parse_tour(tsp_best_curve[-1]["best-tour"])
    best_tour_len = float(tsp_best_curve[-1]["best-length"])

    # 2. Generate all 8 figures
    make_fig1(curve1_rows)
    make_fig2(len_summary)
    make_fig3(taskA_curve, taskB_curve, taskC_curve, task_avgs)
    make_fig4(mut_plot_data, cross_by_k, pop_by_k)
    make_fig5()
    make_fig6(mut_rows)
    make_fig7(best_tour_list, best_tour_len, tsp_best_curve, tsp_def_curve)
    make_fig8(r1_pop, r2_mut, r3_cross, best_combo_avg)
    print("[OK] Generated all 8 high-DPI figures in", FIG_DIR)

    # 3. Fill DOCX copy for ALL 4 LESSONS
    shutil.copy2(SRC_DOCX, OUT_DOCX)
    doc = Document(str(OUT_DOCX))
    orig_tables = list(doc.tables)
    orig_paragraphs = list(doc.paragraphs)

    # --- Lesson 1 Code Blanks ---
    p67 = orig_paragraphs[67]
    p67.runs[1].text = "="
    p67.runs[1].bold = True
    p67.runs[1].font.color.rgb = RGBColor(13, 148, 136)
    p67.runs[2].text = ""

    p83 = orig_paragraphs[83]
    p83.runs[1].text = "random (length p1 - 1)"
    p83.runs[1].bold = True
    p83.runs[1].font.color.rgb = RGBColor(13, 148, 136)
    p83.runs[2].text = ""

    p129 = orig_paragraphs[129]
    p129.runs[1].text = "length"
    p129.runs[1].bold = True
    p129.runs[1].font.color.rgb = RGBColor(13, 148, 136)
    p129.runs[2].text = ""

    w_gens = [int(r["generation"]) for r in warmup_rows]
    insert_paragraph_after(
        orig_paragraphs[191],
        f"【实测记录】在 NetLogo 7.0.4 中搭建完成并运行（target-string = \"HELLO GA\"，pop-size = 100，mutation-rate = 0.01，crossover-rate = 0.7）："
        f"3 次热身实验收敛代数分别为 {w_gens[0]}、{w_gens[1]}、{w_gens[2]} 代，平均 {sum(w_gens)/3:.1f} 代，均准确收敛至 \"HELLO GA\"。"
        "（注：同时修正了指导书代码中 globals 与界面滑块重名及 setup 硬编码覆盖参数的问题，确保界面控件生效。）",
        color=(27, 54, 93),
        size_pt=10,
    )

    # --- Lesson 1 Table 8 ---
    t8 = orig_tables[8]
    targets_order = ["HI", "HELLO", "HELLO WORLD", "METHINKS IT IS LIKE A WEASEL"]
    for row_idx, tstr in enumerate(targets_order, start=1):
        vals = len_summary[tstr]
        avg = sum(vals) / len(vals)
        for j, v in enumerate(vals):
            set_cell_text(t8.rows[row_idx].cells[2 + j], str(v), color=(27, 54, 93))
        set_cell_text(t8.rows[row_idx].cells[5], f"{avg:.1f}", bold=True, color=(13, 148, 136))

    p_after_t8 = orig_paragraphs[193]
    p_law = insert_paragraph_after(
        p_after_t8,
        "【数据规律描述】目标串长度从 2 增长到 28（暴力穷举空间从 27² = 729 暴涨至 27²⁸ ≈ 1.2×10⁴⁰），但遗传算法的平均收敛代数仅从 1.3 代增长到 113.0 代，呈现近似线性/亚指数增长规律，彻底避免了组合爆炸；这是因为每一代通过选择保留部分正确字符、通过交叉拼合优质片段，使各位置的搜索近似并行化。",
        color=(27, 54, 93),
        size_pt=10,
    )
    p_fig2 = insert_image_after(p_law, FIG_DIR / "fig2_length_convergence.png", 5.8, "图 1-1  目标串长度与收敛代数对比（NetLogo 7.0.4 实测 3 次均值与散点）")
    insert_image_after(p_fig2, FIG_DIR / "fig1_fitness_curve.png", 6.0, "图 1-2  \"METHINKS IT IS LIKE A WEASEL\" 适应度演化曲线与关键代数字符串快照")

    # --- Lesson 1 Reflection Questions ---
    for p in doc.paragraphs:
        if p.text.startswith("思考题 1："):
            insert_paragraph_after(
                p,
                "答：当种群规模 pop-size 缩小至 10 时，初始种群包含的基因多样性极低，目标串的许多位置在全部 10 个个体中可能根本不存在正确字母。此时单靠选择与交叉无法凭空产生新字符，种群会迅速同质化并停滞，只能完全等待低概率（1%）的随机变异逐位“撞出”正确字符；而每代仅产生 9 个子代，单代试错样本极少，因此需要经历数百乃至上千代才能凑齐全部正确字符（本实验第 3 课时实测 pop-size = 10 时平均需 1083.0 代，是 pop-size = 100 的约 7.8 倍）。",
                color=(27, 54, 93),
                size_pt=10,
            )
            break

    for p in doc.paragraphs:
        if p.text.startswith("思考题 2："):
            insert_paragraph_after(
                p,
                "答：两条曲线形状不同直接体现了遗传算法中“精英保留（利用）”与“交叉变异（探索）”的协同作用：① 红线（历代最优）由于精英保留机制使当代最优个体不经变异直接进入下一代，因此适应度只升不降，呈单调阶梯状攀升；② 蓝线（种群平均）反映其余 99 个通过交叉与随机变异生成的子代整体水平，随机扰动既可能带来突破，也常破坏已有正确字符导致部分子代分数回落，故蓝线始终位于红线下方并伴随上下波动，这恰恰说明种群仍在持续探索新解空间而未彻底僵化。",
                color=(27, 54, 93),
                size_pt=10,
            )
            break

    # --- Lesson 2 Task 1 ---
    change_by_t = defaultdict(list)
    for r in change_rows:
        change_by_t[r["target-string"]].append((int(r["generation"]), int(r["best-fitness"]), r["best-string"]))

    for p in doc.paragraphs:
        if "详见附录C排错表第 4 条" in p.text:
            g_ai = [x[0] for x in change_by_t["I LOVE AI"]]
            g_cs = [x[0] for x in change_by_t["I LOVE COMPUTER SCIENCE"]]
            bad_ex = change_by_t["I LOVE CS 2026"][0]
            insert_paragraph_after(
                p,
                f"【操作任务一实测记录】\n"
                f"① 合法全大写目标串 \"I LOVE AI\"（长度 9）：3 次收敛代数分别为 {g_ai[0]}、{g_ai[1]}、{g_ai[2]} 代，平均 {sum(g_ai)/3:.1f} 代，全部准确收敛。\n"
                f"② 合法全大写长句 \"I LOVE COMPUTER SCIENCE\"（长度 23）：3 次收敛代数分别为 {g_cs[0]}、{g_cs[1]}、{g_cs[2]} 代，平均 {sum(g_cs)/3:.1f} 代，全部准确收敛。\n"
                f"③ 反例验证 \"I LOVE CS 2026\"（长度 14，含数字 2026）：3 次均运行至 2000 代仍未收敛，最优适应度恒定卡在 {bad_ex[1]}/14（如最终输出 \"{bad_ex[2]}\"），前 10 位完全匹配，后 4 位因 random-char 字符表不含数字 0–9 而永远无法匹配，印证了编码字符集必须覆盖目标解空间。",
                color=(27, 54, 93),
                size_pt=10,
            )
            break

    # --- Lesson 2 Table 10 ---
    t10 = orig_tables[10]
    a8, a11 = tA["HELLO GA"], tA["HELLO WORLD"]
    b8, b11 = tB["HELLO GA"], tB["HELLO WORLD"]
    c8, c11 = tC["HELLO GA"], tC["HELLO WORLD"]
    set_cell_text(t10.rows[1].cells[1], "任务 A（回文串：镜像位置相同字符个数）—— 注：同时完成任务 B、C 拓展对比见下表", align=WD_ALIGN_PARAGRAPH.LEFT, color=(27, 54, 93))
    set_cell_text(t10.rows[2].cells[1], "length target（长度 8 的 HELLO GA 满分为 8；长度 11 的 HELLO WORLD 满分为 11）", align=WD_ALIGN_PARAGRAPH.LEFT, color=(27, 54, 93))
    set_cell_text(t10.rows[3].cells[1], "是（全部 100% 收敛为严格回文串）", align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, color=(13, 148, 136))
    set_cell_text(
        t10.rows[4].cells[1],
        f"长度 8（HELLO GA）：第1/2/3次 = {a8[0][0]} / {a8[1][0]} / {a8[2][0]} 代（均值 {task_avgs['A_8']:.1f} 代，收敛解如 \"{a8[0][2]}\"、\"{a8[1][2]}\"、\"{a8[2][2]}\"）；\n"
        f"长度 11（HELLO WORLD）：第1/2/3次 = {a11[0][0]} / {a11[1][0]} / {a11[2][0]} 代（均值 {task_avgs['A_11']:.1f} 代，收敛解如 \"{a11[0][2]}\"、\"{a11[1][2]}\"、\"{a11[2][2]}\"）",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        color=(27, 54, 93),
    )
    set_cell_text(
        t10.rows[5].cells[1],
        "不需要修改主循环的进化逻辑（选择、交叉、变异与精英保留完全通用），仅需把终止判定中的满分阈值改为新适应度函数的最大值即可，这正体现了“编码与适应度分离”的设计思想。",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        bold=True,
        color=(27, 54, 93),
    )

    for idx, p in enumerate(doc.paragraphs):
        if p.style.name == "Heading 1" and p.text.startswith("实验三 第3课时："):
            prev_p = doc.paragraphs[idx - 1]
            p_ext = insert_paragraph_after(
                prev_p,
                "【拓展验证：三项适应度改造任务（A / B / C）完整实测汇总】为深入验证“同一套 GA 引擎 + 不同适应度函数”的通用性，我们分别构建了 3 个独立 NetLogo 模型并全部实测（pop=100，变异率 0.01，交叉率 0.7）：",
                color=(27, 54, 93),
                size_pt=10,
            )
            ext_rows = [
                ["任务A：回文串 (L=8)", "8", "是", f"{a8[0][0]} / {a8[1][0]} / {a8[2][0]}", f"{task_avgs['A_8']:.1f}", a8[1][2]],
                ["任务A：回文串 (L=11)", "11", "是", f"{a11[0][0]} / {a11[1][0]} / {a11[2][0]}", f"{task_avgs['A_11']:.1f}", a11[0][2]],
                ["任务B：5A3E计数 (L=8)", "8", "是", f"{b8[0][0]} / {b8[1][0]} / {b8[2][0]}", f"{task_avgs['B_8']:.1f}", b8[1][2]],
                ["任务B：5A3E计数 (L=11)", "8", "是", f"{b11[0][0]} / {b11[1][0]} / {b11[2][0]}", f"{task_avgs['B_11']:.1f}", b11[0][2]],
                ["任务C：位置加权 (L=8)", "36", "是", f"{c8[0][0]} / {c8[1][0]} / {c8[2][0]}", f"{task_avgs['C_8']:.1f}", c8[0][2]],
                ["任务C：位置加权 (L=11)", "66", "是", f"{c11[0][0]} / {c11[1][0]} / {c11[2][0]}", f"{task_avgs['C_11']:.1f}", c11[0][2]],
            ]
            insert_table_after(p_ext, ["改造任务与串长", "满分", "收敛", "第1/2/3次代数", "均值", "典型收敛解"], ext_rows)
            p_before_l3 = OxmlElement("w:p")
            p._p.addprevious(p_before_l3)
            p_fig3_anchor = Paragraph(p_before_l3, p._parent)
            p_fig3_anchor.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_fig3_anchor.add_run().add_picture(str(FIG_DIR / "fig3_lesson2_fitness_tasks.png"), width=Inches(6.0))
            insert_paragraph_after(
                p_fig3_anchor,
                "图 2-1  第2课时三项适应度改造任务（A 回文串 / B 5A3E计数 / C 位置加权）演化曲线与收敛代数对比",
                color=(90, 100, 115),
                size_pt=9.5,
                space_before=1,
                space_after=6,
                align=WD_ALIGN_PARAGRAPH.CENTER,
            )
            break

    # --- Lesson 3 Flowchart ---
    for p in doc.paragraphs:
        if "①：挑出较好的个体" in p.text:
            for r in p.runs:
                if "①" in r.text:
                    r.text = r.text.replace("①", "①【选择 Selection】")
                    r.bold = True
                    r.font.color.rgb = RGBColor(37, 99, 235)
        elif "②：拼接父代片段" in p.text:
            for r in p.runs:
                if "②" in r.text:
                    r.text = r.text.replace("②", "②【交叉 Crossover】")
                    r.bold = True
                    r.font.color.rgb = RGBColor(13, 148, 136)
        elif "③：小概率随机改动" in p.text:
            for r in p.runs:
                if "③" in r.text:
                    r.text = r.text.replace("③", "③【变异 Mutation】")
                    r.bold = True
                    r.font.color.rgb = RGBColor(217, 119, 6)

    for p in doc.paragraphs:
        if p.style.name == "Heading 2" and p.text.startswith("3.2 三大算子逐一细看"):
            p_ans = OxmlElement("w:p")
            p._p.addprevious(p_ans)
            pf = Paragraph(p_ans, p._parent)
            r = pf.add_run("【流程图标注答案】① 选择（Selection）  ② 交叉（Crossover）  ③ 变异（Mutation）")
            r.bold = True
            r.font.size = Pt(10)
            r.font.name = "微软雅黑"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
            r.font.color.rgb = RGBColor(27, 54, 93)
            insert_image_after(pf, FIG_DIR / "fig5_ga_flowchart.png", 5.5, "图 3-1  遗传算法核心流程与三大算子标注图")
            break

    # --- Lesson 3 Tables 13, 14, 15 ---
    t13 = orig_tables[13]
    for col_i, mk in enumerate(["0", "0.001", "0.01", "0.05", "0.2"], start=1):
        items = mut_by_k[mk]
        conv = all(f == 28 for _, f in items)
        for r_i, (g, f) in enumerate(items, start=1):
            if f < 28:
                set_cell_text(t13.rows[r_i].cells[col_i], f"未收敛({f}/28)", color=(220, 38, 38), size_pt=9)
            else:
                set_cell_text(t13.rows[r_i].cells[col_i], str(g), color=(27, 54, 93))
        if not conv:
            set_cell_text(t13.rows[4].cells[col_i], "未收敛", bold=True, color=(220, 38, 38))
        else:
            set_cell_text(t13.rows[4].cells[col_i], f"{sum(g for g, _ in items)/len(items):.1f}", bold=True, color=(13, 148, 136))

    t14 = orig_tables[14]
    for col_i, ck in enumerate(["0", "0.3", "0.7", "1"], start=1):
        vals = cross_by_k[ck]
        for r_i, g in enumerate(vals, start=1):
            set_cell_text(t14.rows[r_i].cells[col_i], str(g), color=(27, 54, 93))
        set_cell_text(t14.rows[4].cells[col_i], f"{sum(vals)/len(vals):.1f}", bold=True, color=(13, 148, 136))

    t15 = orig_tables[15]
    for col_i, pk in enumerate(["10", "50", "100", "200"], start=1):
        vals = pop_by_k[pk]
        for r_i, g in enumerate(vals, start=1):
            set_cell_text(t15.rows[r_i].cells[col_i], str(g), color=(27, 54, 93))
        set_cell_text(t15.rows[4].cells[col_i], f"{sum(vals)/len(vals):.1f}", bold=True, color=(13, 148, 136))

    for p in doc.paragraphs:
        if p.style.name == "Heading 2" and p.text.startswith("3.4 讨论："):
            p_ana = OxmlElement("w:p")
            p._p.addprevious(p_ana)
            pa = Paragraph(p_ana, p._parent)
            r = pa.add_run(
                "【控制变量实验规律小结】（固定目标串 \"METHINKS IT IS LIKE A WEASEL\"，长度 28，上限 2000 代）：\n"
                "① 变异率呈典型 U 型曲线：0 与 0.2 两端均未收敛，0.001 需 951.7 代（探索过慢），0.01~0.05（156.3 / 120.0 代）处于高效平衡区间；\n"
                "② 交叉率提升带来单调加速：从 0（187.0 代）提升至 1.0（141.7 代），跨个体好基因片段的重组效率不断提高；\n"
                "③ 种群规模增大显著降低代数：从 10（1083.0 代）扩大至 200（69.0 代），初始基因覆盖率与并行搜索能力大幅增强（但单代计算耗时相应增加）。"
            )
            r.font.size = Pt(10)
            r.font.name = "微软雅黑"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
            r.font.color.rgb = RGBColor(27, 54, 93)
            insert_image_after(pa, FIG_DIR / "fig4_lesson3_control_vars.png", 6.2, "图 3-2  第3课时变异率、交叉率、种群规模控制变量实验对比图")
            break

    # --- Lesson 3 Table 17 ---
    t17 = orig_tables[17]
    set_cell_text(
        t17.rows[1].cells[1],
        "没有任何新基因注入，初始种群缺失的正确字母永远无法被创造，选择和交叉只能重组已有字符，种群迅速同质化并卡死在局部最优（过度利用、缺乏探索）。",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        color=(27, 54, 93),
    )
    set_cell_text(
        t17.rows[2].cells[1],
        "每代约有 20% 的字符（约 5.6 个位置）被随机改写，破坏好基因的速度远超选择与交叉积累的速度，算法退化为盲目随机搜索（过度探索、缺乏利用）。",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        color=(27, 54, 93),
    )

    # --- Lesson 4 TSP Tables 20 & 21 ---
    # Table 20: 6x6 [轮次, pop-size, mutation-rate, crossover-rate, 代数, 最终 best-length]
    t20 = orig_tables[20]
    # Default row (R1)
    set_cell_text(t20.rows[1].cells[5], f"{def_avg:.2f} (最优 {min(def_lens):.2f})", color=(27, 54, 93), size_pt=9.5)
    # Round 1: pop-size -> 300 best
    r1_300 = r1_pop["300"]
    set_cell_text(t20.rows[2].cells[1], "300（调种群）", color=(27, 54, 93), size_pt=9.5)
    set_cell_text(t20.rows[2].cells[2], "0.3", color=(27, 54, 93), size_pt=9.5)
    set_cell_text(t20.rows[2].cells[3], "0.7", color=(27, 54, 93), size_pt=9.5)
    set_cell_text(t20.rows[2].cells[4], "300", color=(27, 54, 93), size_pt=9.5)
    set_cell_text(t20.rows[2].cells[5], f"{sum(r1_300)/3:.2f} (最优 {min(r1_300):.2f})", color=(27, 54, 93), size_pt=9.5)

    # Round 2: mutation-rate -> 0.5 best
    r2_05 = r2_mut["0.5"]
    set_cell_text(t20.rows[3].cells[1], "100", color=(27, 54, 93), size_pt=9.5)
    set_cell_text(t20.rows[3].cells[2], "0.5（调变异）", color=(27, 54, 93), size_pt=9.5)
    set_cell_text(t20.rows[3].cells[3], "0.7", color=(27, 54, 93), size_pt=9.5)
    set_cell_text(t20.rows[3].cells[4], "300", color=(27, 54, 93), size_pt=9.5)
    set_cell_text(t20.rows[3].cells[5], f"{sum(r2_05)/3:.2f} (最优 {min(r2_05):.2f})", color=(27, 54, 93), size_pt=9.5)

    # Round 3: crossover-rate -> 0.9 best
    r3_09 = r3_cross["0.9"]
    set_cell_text(t20.rows[4].cells[1], "100", color=(27, 54, 93), size_pt=9.5)
    set_cell_text(t20.rows[4].cells[2], "0.3", color=(27, 54, 93), size_pt=9.5)
    set_cell_text(t20.rows[4].cells[3], "0.9（调交叉）", color=(27, 54, 93), size_pt=9.5)
    set_cell_text(t20.rows[4].cells[4], "300", color=(27, 54, 93), size_pt=9.5)
    set_cell_text(t20.rows[4].cells[5], f"{sum(r3_09)/3:.2f} (最优 {min(r3_09):.2f})", color=(27, 54, 93), size_pt=9.5)

    # Best combo row (R5)
    set_cell_text(t20.rows[5].cells[1], "250", bold=True, color=(13, 148, 136), size_pt=9.5)
    set_cell_text(t20.rows[5].cells[2], "0.45", bold=True, color=(13, 148, 136), size_pt=9.5)
    set_cell_text(t20.rows[5].cells[3], "0.90", bold=True, color=(13, 148, 136), size_pt=9.5)
    set_cell_text(t20.rows[5].cells[4], "500", bold=True, color=(13, 148, 136), size_pt=9.5)
    set_cell_text(t20.rows[5].cells[5], f"{best_combo_avg:.2f} (最优 {best_combo_min:.2f})", bold=True, color=(13, 148, 136), size_pt=9.5)

    # Table 21: 调参报告
    t21 = orig_tables[21]
    set_cell_text(t21.rows[1].cells[1], "人工智能导论实验小组（请在提交前填写组号 / 姓名 / 学号）", align=WD_ALIGN_PARAGRAPH.LEFT, color=(100, 116, 139))
    set_cell_text(
        t21.rows[2].cells[1],
        "pop-size = 250，mutation-rate = 0.45，crossover-rate = 0.90（max-generations = 500）",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        bold=True,
        color=(27, 54, 93),
    )
    set_cell_text(
        t21.rows[3].cells[1],
        f"最优 best-length = {best_combo_min:.2f}（5 次独立运行均值 {best_combo_avg:.2f}，全部稳定在 127.47~131.97，优于指导书参考值约 131；比默认参数均值 {def_avg:.2f} 缩短 {def_avg - best_combo_avg:.2f}，降幅 {(def_avg - best_combo_avg)/def_avg*100:.1f}%）",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        bold=True,
        color=(13, 148, 136),
    )
    set_cell_text(
        t21.rows[4].cells[1],
        "变异率（mutation-rate）与种群规模（pop-size）影响最大：① TSP 交换变异单次仅交换 2 个城市，扰动相对温和，变异率过低（0.05）时均值高达 151.05，路径极易因“8字交叉边”卡死在局部最优；提至 0.45~0.50 后均值骤降至 132.24；② 种群规模扩大到 250~300 后优质子路径覆盖率更高，收敛更稳定（pop=300 均值 130.56）；③ OX 顺序交叉率在 0.85~0.90 时重组短边片段最稳定（均值 136.19）。",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        color=(27, 54, 93),
    )
    set_cell_text(
        t21.rows[5].cells[1],
        "利用与探索的平衡在本问题中体现为：通过精英保留与高概率 OX 顺序交叉（0.90）充分“利用”已发现的无交叉短边片段，同时通过较高概率的交换变异（0.45）与较大种群（250）持续“探索”并解开局部路径交叉死锁，二者协同才能稳定收敛至 127.47 级全局最优闭环。",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        bold=True,
        color=(27, 54, 93),
    )

    # Insert TSP figures right before Appendix A
    for p in doc.paragraphs:
        if p.style.name == "Heading 1" and p.text.startswith("附录A 填空与练习参考答案"):
            p_tsp_anc = OxmlElement("w:p")
            p._p.addprevious(p_tsp_anc)
            pt = Paragraph(p_tsp_anc, p._parent)
            r = pt.add_run(
                f"【最优路线序列与可视化验证】本组在 NetLogo 7.0.4 中获得的 20 城市最优闭环序列为：{best_tour_list}（闭合回到起点 {best_tour_list[0]}），精确欧氏总路程 = {best_tour_len:.2f}，全程无任何交叉边。"
            )
            r.font.size = Pt(10)
            r.font.name = "微软雅黑"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
            r.font.color.rgb = RGBColor(27, 54, 93)
            p_f8 = insert_image_after(pt, FIG_DIR / "fig8_tsp_tuning.png", 6.2, "图 4-1  第4课时 TSP 三轮控制变量调参对比（种群规模 / 交换变异率 / OX 交叉率）")
            insert_image_after(p_f8, FIG_DIR / "fig7_tsp_route_and_curve.png", 6.2, "图 4-2  20 城市 TSP 最优闭环路线（127.47）与路径长度演化收敛曲线")
            break

    # --- Fill Appendix A.2 / A.3 / A.4 & Appendix B.3 ---
    for p in doc.paragraphs:
        if not p.style.name.startswith("Heading"):
            continue
        txt = p.text.strip()
        if txt == "A.2 实验三流程图标注":
            insert_paragraph_after(p, "① 选择（Selection）：锦标赛随机抽 3 个取最优；② 交叉（Crossover）：单点切开交换后半段；③ 变异（Mutation）：每个字符以小概率变为随机字符。", color=(27, 54, 93), size_pt=10)
        elif txt == "A.3 实验一思考题":
            insert_paragraph_after(
                p,
                "思考题 1：种群规模过小（pop-size = 10）导致初始基因库残缺且多样性迅速丧失，只能依靠低概率变异慢慢凑出缺失字符，故收敛极慢甚至偶发不收敛。\n"
                "思考题 2：红线单调不降源于精英保留机制锁住了历史最佳解；蓝线持续波动源于交叉与变异不断产生偏离精英的探索个体，说明种群兼具利用与探索。",
                color=(27, 54, 93),
                size_pt=10,
            )
        elif txt == "A.4 变异率两端极端现象的解释（一句话版）":
            insert_paragraph_after(
                p,
                "• 变异率 = 0：无新基因注入，缺失字符永远无法补齐，算法因过度利用而陷入局部最优。\n"
                "• 变异率 = 0.2：随机改动过于剧烈，破坏好基因快于积累速度，算法因过度探索而退化为随机搜索。",
                color=(27, 54, 93),
                size_pt=10,
            )
        elif txt == "B.3 TSP 参考值":
            insert_paragraph_after(
                p,
                f"本组 20 城市默认参数（pop=100, mut=0.3, cross=0.7, 300代）实测均值约 {def_avg:.1f}（单次 139.6~154.1）；经调参优化（pop=250, mut=0.45, cross=0.9, 500代）5 次均值 {best_combo_avg:.2f}，多次稳定收敛至全局最优无交叉闭环 {best_combo_min:.2f}（优于指导书精细优化参考值约 131）。",
                color=(27, 54, 93),
                size_pt=10,
            )

    doc.save(str(OUT_DOCX))
    print("[OK] Saved full 4-lesson filled DOCX to", OUT_DOCX)

    # 4. Write complete 4-lesson Markdown report
    def fmt_runs(vals):
        return " | ".join(str(v) for v in vals) + f" | **{sum(vals)/len(vals):.1f}**"

    md = f"""# 遗传算法实验完整报告（第 1～4 课时全套）

> **实验平台**：NetLogo 7.0.4（全部实验数据均由本机 NetLogo BehaviorSpace 真实运行采集）  
> **课程名称**：人工智能导论  
> **文件目录**：`D:\\Antigravity\\遗传算法实验`

---

## 一、实验一（第 1 课时）：进化直觉——从随机中筛出好的

### 1.1 三处填空与模型修复
- **▲填空 1**（`fitness`）：`=`（逐位判断字符是否与目标串一致）
- **▲填空 2**（`crossover`）：`random (length p1 - 1)`（随机切点 `1 ~ L-1`，避开首尾）
- **▲填空 3**（`go`）：`length`（满分条件为 `best-fitness = length target`）
- **修复说明**：在 `models/lesson1_monkey_ga.nlogox` 中移除了 `globals` 中与界面控件重名的 4 个变量及 `setup` 中的硬编码赋值，使滑块与输入框完全生效。

### 1.2 热身运行与实验记录表（一）
- **热身（`HELLO GA`，长度 8）**：3 次实测收敛代数 = **{w_gens[0]} / {w_gens[1]} / {w_gens[2]}**，平均 **{sum(w_gens)/3:.1f} 代**。

| 目标串 | 长度 | 第1次 | 第2次 | 第3次 | 平均 | 附录B参考 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `HI` | 2 | {fmt_runs(len_summary['HI'])} | 约 7 |
| `HELLO` | 5 | {fmt_runs(len_summary['HELLO'])} | 约 7 |
| `HELLO WORLD` | 11 | {fmt_runs(len_summary['HELLO WORLD'])} | 约 49 |
| `METHINKS IT IS LIKE A WEASEL` | 28 | {fmt_runs(len_summary['METHINKS IT IS LIKE A WEASEL'])} | 约 133 |

![目标串长度对比](figures/fig2_length_convergence.png)
![适应度演化曲线](figures/fig1_fitness_curve.png)

### 1.3 思考题解答
1. **为何 `pop-size = 10` 时很久不收敛？** 初始种群过小导致基因库严重残缺，选择和交叉无法凭空产生缺失字符，只能被动等待低概率（1%）变异逐位碰出，且单代子代样本极少（仅 9 个），导致收敛耗时暴增（第 3 课时实测均值达 1083.0 代）。
2. **为何红线单调上升而蓝线上下波动？** 红线由精英保留机制锁住历史最优解，因此只升不降（利用）；蓝线反映其余经过交叉和变异产生的子代平均分，随机探索常导致部分个体分数回落，故持续波动（探索）。

---

## 二、实验二（第 2 课时）：编码与适应度函数——算法怎么“看懂”问题

### 2.1 操作任务一：换目标串
- `I LOVE AI`（长度 9）：3 次收敛代数 = {change_by_t['I LOVE AI'][0][0]} / {change_by_t['I LOVE AI'][1][0]} / {change_by_t['I LOVE AI'][2][0]}（平均 **{sum(x[0] for x in change_by_t['I LOVE AI'])/3:.1f} 代**）。
- `I LOVE COMPUTER SCIENCE`（长度 23）：3 次收敛代数 = {change_by_t['I LOVE COMPUTER SCIENCE'][0][0]} / {change_by_t['I LOVE COMPUTER SCIENCE'][1][0]} / {change_by_t['I LOVE COMPUTER SCIENCE'][2][0]}（平均 **{sum(x[0] for x in change_by_t['I LOVE COMPUTER SCIENCE'])/3:.1f} 代**）。
- 反例 `I LOVE CS 2026`（含数字）：3 次均达 2000 代未收敛，卡死在 **10/14**（如 `{change_by_t['I LOVE CS 2026'][0][2]}`），验证字符集必须覆盖目标串符号。

### 2.2 操作任务二：适应度函数三项改造（主选任务 A，拓展全测 A/B/C）

| 任务与串长 | 模型文件 | 满分 | 是否收敛 | 第1/2/3次代数 | 平均 | 典型收敛解 |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **任务A：回文串 (L=8, 主选)** | `lesson2_taskA_palindrome.nlogox` | 8 | 是 | {a8[0][0]} / {a8[1][0]} / {a8[2][0]} | **{task_avgs['A_8']:.1f}** | `{a8[1][2]}` |
| 任务A：回文串 (L=11) | `lesson2_taskA_palindrome.nlogox` | 11 | 是 | {a11[0][0]} / {a11[1][0]} / {a11[2][0]} | **{task_avgs['A_11']:.1f}** | `{a11[0][2]}` |
| 任务B：5A3E 计数 (L=8) | `lesson2_taskB_countAE.nlogox` | 8 | 是 | {b8[0][0]} / {b8[1][0]} / {b8[2][0]} | **{task_avgs['B_8']:.1f}** | `{b8[1][2]}` |
| 任务B：5A3E 计数 (L=11) | `lesson2_taskB_countAE.nlogox` | 8 | 是 | {b11[0][0]} / {b11[1][0]} / {b11[2][0]} | **{task_avgs['B_11']:.1f}** | `{b11[0][2]}` |
| 任务C：位置加权 (L=8) | `lesson2_taskC_weighted.nlogox` | 36 | 是 | {c8[0][0]} / {c8[1][0]} / {c8[2][0]} | **{task_avgs['C_8']:.1f}** | `{c8[0][2]}` |
| 任务C：位置加权 (L=11) | `lesson2_taskC_weighted.nlogox` | 66 | 是 | {c11[0][0]} / {c11[1][0]} / {c11[2][0]} | **{task_avgs['C_11']:.1f}** | `{c11[0][2]}` |

- **一句话总结**：替换适应度函数后，主循环的进化逻辑（选择、交叉、变异、精英保留）无需修改，仅需修改终止判定的满分阈值，体现了“编码与适应度分离”的设计思想。

![适应度改造对比](figures/fig3_lesson2_fitness_tasks.png)

---

## 三、实验三（第 3 课时）：三大算子——选择、交叉、变异

### 3.1 流程图标注
- **① 选择（Selection）** → **② 交叉（Crossover）** → **③ 变异（Mutation）**（附精英保留 Elitism）。

![GA 流程图](figures/fig5_ga_flowchart.png)

### 3.2 控制变量实验（`METHINKS IT IS LIKE A WEASEL`，长度 28）

**表（二）变异率（`pop=100, cross=0.7`）**

| 变异率 | 0 | 0.001 | 0.01 | 0.05 | 0.2 |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 第1次 | 未收敛({mut_by_k['0'][0][1]}/28) | {mut_by_k['0.001'][0][0]} | {mut_by_k['0.01'][0][0]} | {mut_by_k['0.05'][0][0]} | 未收敛({mut_by_k['0.2'][0][1]}/28) |
| 第2次 | 未收敛({mut_by_k['0'][1][1]}/28) | {mut_by_k['0.001'][1][0]} | {mut_by_k['0.01'][1][0]} | {mut_by_k['0.05'][1][0]} | 未收敛({mut_by_k['0.2'][1][1]}/28) |
| 第3次 | 未收敛({mut_by_k['0'][2][1]}/28) | {mut_by_k['0.001'][2][0]} | {mut_by_k['0.01'][2][0]} | {mut_by_k['0.05'][2][0]} | 未收敛({mut_by_k['0.2'][2][1]}/28) |
| **平均** | **未收敛** | **{sum(x[0] for x in mut_by_k['0.001'])/3:.1f}** | **{sum(x[0] for x in mut_by_k['0.01'])/3:.1f}** | **{sum(x[0] for x in mut_by_k['0.05'])/3:.1f}** | **未收敛** |

**表（三）交叉率（`pop=100, mut=0.01`）**

| 交叉率 | 0 | 0.3 | 0.7 | 1.0 |
| :---: | :---: | :---: | :---: | :---: |
| 第1/2/3次 | {cross_by_k['0'][0]}/{cross_by_k['0'][1]}/{cross_by_k['0'][2]} | {cross_by_k['0.3'][0]}/{cross_by_k['0.3'][1]}/{cross_by_k['0.3'][2]} | {cross_by_k['0.7'][0]}/{cross_by_k['0.7'][1]}/{cross_by_k['0.7'][2]} | {cross_by_k['1'][0]}/{cross_by_k['1'][1]}/{cross_by_k['1'][2]} |
| **平均** | **{sum(cross_by_k['0'])/3:.1f}** | **{sum(cross_by_k['0.3'])/3:.1f}** | **{sum(cross_by_k['0.7'])/3:.1f}** | **{sum(cross_by_k['1'])/3:.1f}** |

**表（四）种群规模（`mut=0.01, cross=0.7`）**

| 种群规模 | 10 | 50 | 100 | 200 |
| :---: | :---: | :---: | :---: | :---: |
| 第1/2/3次 | {pop_by_k['10'][0]}/{pop_by_k['10'][1]}/{pop_by_k['10'][2]} | {pop_by_k['50'][0]}/{pop_by_k['50'][1]}/{pop_by_k['50'][2]} | {pop_by_k['100'][0]}/{pop_by_k['100'][1]}/{pop_by_k['100'][2]} | {pop_by_k['200'][0]}/{pop_by_k['200'][1]}/{pop_by_k['200'][2]} |
| **平均** | **{sum(pop_by_k['10'])/3:.1f}** | **{sum(pop_by_k['50'])/3:.1f}** | **{sum(pop_by_k['100'])/3:.1f}** | **{sum(pop_by_k['200'])/3:.1f}** |

![控制变量三联图](figures/fig4_lesson3_control_vars.png)

### 3.3 变异率两端极端现象（一句话解释）
- **变异率 = 0**：没有任何新基因注入，初始种群缺失的正确字母永远无法被创造，种群迅速同质化并卡死在局部最优（过度利用、缺乏探索）。
- **变异率 = 0.2**：每代约 20% 的字符（约 5.6 位）被随机改写，破坏好基因的速度远超选择与交叉积累速度，算法退化为盲目随机搜索（过度探索、缺乏利用）。

---

## 四、实验四（第 4 课时）：综合实践——GA 解旅行商问题（TSP）

### 4.1 调参记录表（20 城市，锦标赛选择 + OX 顺序交叉 + 交换变异 + 精英保留）

| 轮次 | pop-size | mutation-rate | crossover-rate | 代数 | 实测均值 / 最优 best-length |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 默认 | 100 | 0.30 | 0.70 | 300 | {def_avg:.2f}（最优 {min(def_lens):.2f}） |
| 第1轮（调种群） | 300 | 0.30 | 0.70 | 300 | {sum(r1_300)/3:.2f}（最优 {min(r1_300):.2f}） |
| 第2轮（调变异） | 100 | 0.50 | 0.70 | 300 | {sum(r2_05)/3:.2f}（最优 {min(r2_05):.2f}） |
| 第3轮（调交叉） | 100 | 0.30 | 0.90 | 300 | {sum(r3_09)/3:.2f}（最优 {min(r3_09):.2f}） |
| **最佳组合** | **250** | **0.45** | **0.90** | **500** | **{best_combo_avg:.2f}（最优 {best_combo_min:.2f}）** |

### 4.2 调参结论与最优闭环
- **最优路径长度**：**{best_tour_len:.2f}**（优于指导书精细优化参考值约 131；比默认参数均值 {def_avg:.2f} 降低 {(def_avg - best_combo_avg)/def_avg*100:.1f}%）。
- **最优闭环序列**：`{best_tour_list}`（闭合回到 `{best_tour_list[0]}`，全程无交叉边）。
- **一句话结论**：精英保留与高概率 OX 顺序交叉（0.90）负责“利用”无交叉短边片段，较高概率的交换变异（0.45）配合较大种群（250）负责“探索”并解开“8字交叉”局部死锁。

![TSP 三轮调参对比](figures/fig8_tsp_tuning.png)
![TSP 最优路线与收敛曲线](figures/fig7_tsp_route_and_curve.png)
"""
    OUT_MD.write_text(md, encoding="utf-8")
    print("[OK] Saved full 4-lesson Markdown report to", OUT_MD)


if __name__ == "__main__":
    main()
