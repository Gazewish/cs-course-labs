# -*- coding: utf-8 -*-
import csv
import math
import os
from PIL import Image, ImageDraw, ImageFont

PROJ = r"D:\Antigravity\算法设计与分析课程设计_二分查找"
FIG_DIR = os.path.join(PROJ, "figures")
DATA_DIR = os.path.join(PROJ, "data")
os.makedirs(FIG_DIR, exist_ok=True)

FONT_SANS = r"C:\Windows\Fonts\msyh.ttc"
FONT_SANS_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_SONG = r"C:\Windows\Fonts\simsun.ttc"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"

def load_font(path, size):
    return ImageFont.truetype(path, size)

def draw_centered_text(draw, box, text, font, fill=(25, 35, 50), line_spacing=8):
    x1, y1, x2, y2 = box
    lines = text.split("\n")
    heights = []
    widths = []
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        widths.append(bb[2] - bb[0])
        heights.append(bb[3] - bb[1])
    total_h = sum(heights) + line_spacing * (len(lines) - 1)
    cur_y = y1 + (y2 - y1 - total_h) / 2
    for ln, w, h in zip(lines, widths, heights):
        bb = draw.textbbox((0, 0), ln, font=font)
        cur_x = x1 + (x2 - x1 - w) / 2 - bb[0]
        draw.text((cur_x, cur_y - bb[1]), ln, font=font, fill=fill)
        cur_y += h + line_spacing

def draw_arrow(draw, pts, fill=(45, 65, 95), width=4, head_len=18, head_w=11):
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i + 1]], fill=fill, width=width)
    x1, y1 = pts[-2]
    x2, y2 = pts[-1]
    ang = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2, y2)
    p2 = (x2 - head_len * math.cos(ang) + head_w * math.sin(ang),
          y2 - head_len * math.sin(ang) - head_w * math.cos(ang))
    p3 = (x2 - head_len * math.cos(ang) - head_w * math.sin(ang),
          y2 - head_len * math.sin(ang) + head_w * math.cos(ang))
    draw.polygon([p1, p2, p3], fill=fill)

def draw_terminal(draw, cx, cy, w, h, text, font, fill=(235, 243, 252), outline=(42, 82, 138)):
    box = (cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)
    draw.rounded_rectangle(box, radius=h // 2, fill=fill, outline=outline, width=4)
    draw_centered_text(draw, box, text, font, fill=(20, 40, 70))
    return box

def draw_process(draw, cx, cy, w, h, text, font, fill=(250, 252, 255), outline=(45, 78, 120)):
    box = (cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)
    draw.rectangle(box, fill=fill, outline=outline, width=4)
    draw_centered_text(draw, box, text, font, fill=(25, 35, 50))
    return box

def draw_io(draw, cx, cy, w, h, text, font, skew=28, fill=(242, 249, 246), outline=(42, 118, 92)):
    x1, y1, x2, y2 = cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2
    poly = [(x1 + skew, y1), (x2 + skew, y1), (x2 - skew, y2), (x1 - skew, y2)]
    draw.polygon(poly, fill=fill, outline=outline)
    # Pillow polygon outline is 1px; draw crisp border lines
    for i in range(4):
        draw.line([poly[i], poly[(i + 1) % 4]], fill=outline, width=4)
    draw_centered_text(draw, (x1 + 10, y1, x2 - 10, y2), text, font, fill=(20, 55, 45))
    return (x1, y1, x2, y2)

def draw_diamond(draw, cx, cy, w, h, text, font, fill=(255, 250, 238), outline=(176, 112, 32)):
    poly = [(cx, cy - h // 2), (cx + w // 2, cy), (cx, cy + h // 2), (cx - w // 2, cy)]
    draw.polygon(poly, fill=fill)
    for i in range(4):
        draw.line([poly[i], poly[(i + 1) % 4]], fill=outline, width=4)
    draw_centered_text(draw, (cx - w * 0.36, cy - h * 0.36, cx + w * 0.36, cy + h * 0.36),
                       text, font, fill=(85, 50, 12))
    return (cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)

def save_supersampled(img, path, scale=2):
    w, h = img.size
    out = img.resize((w // scale, h // scale), Image.LANCZOS)
    out.save(path, dpi=(300, 300))

# =====================================================================
# 图 3-1：程序总体执行流程图
# =====================================================================
def make_fig3_1():
    W, H = 1760, 2120
    img = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    f_main = load_font(FONT_SANS, 34)
    f_bold = load_font(FONT_SANS_BOLD, 34)
    f_lbl = load_font(FONT_SANS_BOLD, 30)

    cx = 760
    # Nodes
    b_start = draw_terminal(draw, cx, 100, 280, 90, "开始", f_bold)
    b_in1 = draw_io(draw, cx, 275, 620, 100, "读入序列长度 n 与询问次数 m", f_main)
    b_chk = draw_diamond(draw, cx, 470, 520, 145, "1 ≤ n, m ≤ 100000 ?", f_main)
    b_err = draw_io(draw, 1420, 470, 360, 100, "输出错误提示并终止", f_main,
                    fill=(254, 242, 242), outline=(175, 60, 60))
    b_in2 = draw_io(draw, cx, 675, 660, 100, "读入有序正整数序列 arr[0..n-1]", f_main)
    b_init = draw_process(draw, cx, 855, 480, 92, "初始化询问计数器 i = 0", f_main)
    b_loop = draw_diamond(draw, cx, 1060, 440, 140, "i < m ?", f_main)
    b_inx = draw_io(draw, cx, 1270, 520, 96, "读入当前询问目标值 x", f_main)
    b_call = draw_process(draw, cx, 1455, 640, 104,
                          "调用迭代二分查找函数\nans = find_last_le(arr, n, x)", f_main,
                          fill=(238, 245, 255), outline=(38, 86, 152))
    b_out = draw_io(draw, cx, 1650, 520, 96, "输出查找结果 ans 并换行", f_main)
    b_inc = draw_process(draw, cx, 1825, 360, 88, "i = i + 1", f_main)
    b_end = draw_terminal(draw, cx, 2015, 280, 90, "结束", f_bold)

    # Vertical arrows
    draw_arrow(draw, [(cx, b_start[3]), (cx, b_in1[1])])
    draw_arrow(draw, [(cx, b_in1[3]), (cx, b_chk[1])])
    draw_arrow(draw, [(cx, b_chk[3]), (cx, b_in2[1])])
    draw.text((cx + 18, b_chk[3] + 10), "是", font=f_lbl, fill=(32, 110, 72))

    # Illegal n, m branch
    draw_arrow(draw, [(b_chk[2], 470), (b_err[0] - 18, 470)])
    draw.text((b_chk[2] + 45, 425), "否", font=f_lbl, fill=(175, 55, 55))
    # Err -> End (far right rail)
    draw_arrow(draw, [(1420, b_err[3]), (1420, 2015), (b_end[2], 2015)])

    draw_arrow(draw, [(cx, b_in2[3]), (cx, b_init[1])])
    draw_arrow(draw, [(cx, b_init[3]), (cx, b_loop[1])])
    draw_arrow(draw, [(cx, b_loop[3]), (cx, b_inx[1])])
    draw.text((cx + 18, b_loop[3] + 12), "是", font=f_lbl, fill=(32, 110, 72))

    draw_arrow(draw, [(cx, b_inx[3]), (cx, b_call[1])])
    draw_arrow(draw, [(cx, b_call[3]), (cx, b_out[1])])
    draw_arrow(draw, [(cx, b_out[3]), (cx, b_inc[1])])

    # Loop back arrow on left side
    rail_left = 230
    draw_arrow(draw, [(b_inc[0], 1825), (rail_left, 1825), (rail_left, 1060), (b_loop[0], 1060)])

    # Loop exit (i >= m) on right inner rail
    rail_right = 1200
    draw_arrow(draw, [(b_loop[2], 1060), (rail_right, 1060), (rail_right, 1940), (cx, 1940), (cx, b_end[1])])
    draw.text((b_loop[2] + 35, 1015), "否", font=f_lbl, fill=(175, 55, 55))

    save_supersampled(img, os.path.join(FIG_DIR, "fig3_1_system_flow.png"))

# =====================================================================
# 图 3-2：带边界剪枝的迭代式二分查找核心流程图
# =====================================================================
def make_fig3_2():
    W, H = 1920, 2240
    img = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    f_main = load_font(FONT_SANS, 33)
    f_bold = load_font(FONT_SANS_BOLD, 34)
    f_lbl = load_font(FONT_SANS_BOLD, 30)

    cx = 760
    b_start = draw_terminal(draw, cx, 95, 540, 88, "入口：find_last_le(arr, n, x)", f_bold)

    b_c1 = draw_diamond(draw, cx, 290, 560, 145, "n ≤ 0 或 x < arr[0] ?", f_main)
    b_r1 = draw_terminal(draw, 1480, 290, 320, 86, "返回 -1", f_bold,
                         fill=(254, 242, 242), outline=(175, 60, 60))

    b_c2 = draw_diamond(draw, cx, 505, 560, 145, "x ≥ arr[n - 1] ?", f_main)
    b_r2 = draw_terminal(draw, 1480, 505, 380, 86, "返回 arr[n - 1]", f_bold,
                         fill=(236, 249, 242), outline=(38, 128, 86))

    b_init = draw_process(draw, cx, 725, 740, 96, "初始化：low = 0, high = n - 1, ans = -1", f_main)
    b_while = draw_diamond(draw, cx, 955, 480, 145, "low ≤ high ?", f_main)
    b_ret = draw_terminal(draw, 1480, 955, 340, 86, "返回 ans", f_bold,
                          fill=(235, 243, 252), outline=(42, 82, 138))

    b_mid = draw_process(draw, cx, 1185, 600, 96, "mid = low + (high - low) / 2", f_main,
                         fill=(238, 245, 255), outline=(38, 86, 152))
    b_cmp = draw_diamond(draw, cx, 1425, 480, 145, "arr[mid] ≤ x ?", f_main)

    # Left branch (True): ans = arr[mid]; low = mid + 1
    lx = 430
    b_yes = draw_process(draw, lx, 1710, 480, 120,
                         "记录候选解：ans = arr[mid]\n向右收缩：low = mid + 1", f_main,
                         fill=(240, 250, 244), outline=(42, 122, 82))

    # Right branch (False): high = mid - 1
    rx = 1100
    b_no = draw_process(draw, rx, 1710, 460, 120,
                        "arr[mid] 偏大\n向左收缩：high = mid - 1", f_main,
                        fill=(255, 248, 240), outline=(176, 112, 32))

    # Main vertical trunk
    draw_arrow(draw, [(cx, b_start[3]), (cx, b_c1[1])])
    draw_arrow(draw, [(cx, b_c1[3]), (cx, b_c2[1])])
    draw.text((cx + 18, b_c1[3] + 12), "否", font=f_lbl, fill=(110, 110, 110))

    draw_arrow(draw, [(b_c1[2], 290), (b_r1[0], 290)])
    draw.text((b_c1[2] + 70, 246), "是（下界剪枝）", font=f_lbl, fill=(175, 55, 55))

    draw_arrow(draw, [(cx, b_c2[3]), (cx, b_init[1])])
    draw.text((cx + 18, b_c2[3] + 12), "否", font=f_lbl, fill=(110, 110, 110))

    draw_arrow(draw, [(b_c2[2], 505), (b_r2[0], 505)])
    draw.text((b_c2[2] + 55, 461), "是（上界剪枝）", font=f_lbl, fill=(32, 118, 76))

    draw_arrow(draw, [(cx, b_init[3]), (cx, b_while[1])])
    draw_arrow(draw, [(cx, b_while[3]), (cx, b_mid[1])])
    draw.text((cx + 18, b_while[3] + 12), "是", font=f_lbl, fill=(32, 110, 72))

    draw_arrow(draw, [(b_while[2], 955), (b_ret[0], 955)])
    draw.text((b_while[2] + 75, 910), "否（循环终止）", font=f_lbl, fill=(42, 82, 138))

    draw_arrow(draw, [(cx, b_mid[3]), (cx, b_cmp[1])])

    # Split from arr[mid] <= x
    draw_arrow(draw, [(b_cmp[0], 1425), (lx, 1425), (lx, b_yes[1])])
    draw.text((lx + 20, 1380), "是", font=f_lbl, fill=(32, 118, 76))

    draw_arrow(draw, [(b_cmp[2], 1425), (rx, 1425), (rx, b_no[1])])
    draw.text((b_cmp[2] + 28, 1380), "否", font=f_lbl, fill=(176, 112, 32))

    # Merge bottom -> loop back to low <= high
    merge_y = 1945
    rail_left = 115
    draw.line([(lx, b_yes[3]), (lx, merge_y)], fill=(45, 65, 95), width=4)
    draw.line([(rx, b_no[3]), (rx, merge_y)], fill=(45, 65, 95), width=4)
    draw.line([(rx, merge_y), (rail_left, merge_y)], fill=(45, 65, 95), width=4)
    draw_arrow(draw, [(rail_left, merge_y), (rail_left, 955), (b_while[0], 955)])

    # Add a subtle note box at bottom explaining loop invariant
    note_box = (120, 2035, 1800, 2170)
    draw.rounded_rectangle(note_box, radius=16, fill=(246, 249, 253), outline=(180, 198, 220), width=3)
    draw_centered_text(draw, note_box,
                       "关键防错设计：① mid = low + (high - low) / 2 避免 low + high 整型溢出；\n"
                       "② 每轮迭代边界严格收缩（low = mid + 1 或 high = mid - 1），确保无死循环且比较次数不超过 log2(n) + 1。",
                       load_font(FONT_SANS, 27), fill=(48, 64, 88), line_spacing=10)

    save_supersampled(img, os.path.join(FIG_DIR, "fig3_2_bsearch_flow.png"))

# =====================================================================
# 图 5-1：程序控制台运行实测截图（清晰呈现真实输出）
# =====================================================================
def make_fig5_1():
    txt_path = os.path.join(DATA_DIR, "cli_run_output.txt")
    with open(txt_path, "r", encoding="utf-8-sig") as f:
        raw_lines = [ln.rstrip("\r\n") for ln in f.readlines()]

    # Build concise, authentic Windows terminal capture
    lines = [
        r"PS D:\Antigravity\算法设计与分析课程设计_二分查找> .\build\main_cli.exe --all data\benchmark_results.csv",
    ] + [ln for ln in raw_lines if ln.strip() != "" or True]

    # Trim extra blank lines cleanly
    cleaned = []
    prev_blank = False
    for ln in lines:
        if ln.strip() == "":
            if not prev_blank:
                cleaned.append("")
            prev_blank = True
        else:
            cleaned.append(ln)
            prev_blank = False
    lines = cleaned

    f_ascii = load_font(FONT_MONO, 24)
    f_cjk = load_font(FONT_SANS, 22)
    f_title = load_font(FONT_SANS_BOLD, 24)
    cell_w = 14  # exact half-width grid cell; CJK takes 2 * cell_w
    line_h = 34
    pad_x = 36
    top_bar = 64
    pad_y = 26
    W = 1620
    H = top_bar + pad_y * 2 + line_h * len(lines)

    img = Image.new("RGB", (W, H), (22, 27, 34))
    draw = ImageDraw.Draw(img)

    # Window title bar
    draw.rectangle((0, 0, W, top_bar), fill=(36, 43, 54))
    draw.line([(0, top_bar), (W, top_bar)], fill=(58, 68, 82), width=2)
    for idx, col in enumerate([(235, 95, 87), (245, 189, 79), (97, 196, 84)]):
        cx = 36 + idx * 34
        draw.ellipse((cx - 10, 22, cx + 10, 42), fill=col)
    draw.text((148, 17), "Windows PowerShell — main_cli.exe 实测运行输出", font=f_title, fill=(215, 225, 238))

    def draw_mono_grid_line(x0, y0, text, fill):
        cx = x0
        for ch in text:
            if ord(ch) < 128:
                draw.text((cx, y0 + 2), ch, font=f_ascii, fill=fill)
                cx += cell_w
            else:
                draw.text((cx, y0), ch, font=f_cjk, fill=fill)
                cx += cell_w * 2

    # Terminal lines
    y = top_bar + pad_y
    for ln in lines:
        if ln.startswith("PS "):
            col = (126, 208, 255)
        elif ln.startswith("================"):
            col = (242, 201, 108)
        elif "PASS" in ln or "100%一致" in ln:
            col = (134, 226, 165)
        elif ln.startswith("----"):
            col = (115, 128, 145)
        elif ln.startswith("  查询") or ln.startswith("汇总输出") or ln.startswith("边界测试汇总"):
            col = (255, 228, 168)
        else:
            col = (232, 238, 245)
        draw_mono_grid_line(pad_x, y, ln, col)
        y += line_h

    # Outer border
    draw.rectangle((0, 0, W - 1, H - 1), outline=(65, 76, 92), width=3)
    save_supersampled(img, os.path.join(FIG_DIR, "fig5_1_console_demo.png"), scale=2)

# =====================================================================
# 图 5-2：三种算法耗时性能对比双联图
# =====================================================================
def make_fig5_2():
    csv_path = os.path.join(DATA_DIR, "benchmark_results.csv")
    rows = []
    with open(csv_path, "r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({
                "n": int(r["n"]),
                "lin": float(r["linear_ms"]),
                "rec": float(r["recursive_ms"]),
                "itr": float(r["iterative_ms"]),
                "spd": float(r["speedup"]),
            })

    W, H = 2200, 1060
    img = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    f_title = load_font(FONT_SANS_BOLD, 34)
    f_axis = load_font(FONT_SANS_BOLD, 26)
    f_tick = load_font(FONT_SANS, 23)
    f_lbl = load_font(FONT_SANS_BOLD, 22)
    f_leg = load_font(FONT_SANS, 24)

    # Colors
    c_lin = (204, 65, 58)
    c_rec = (218, 134, 34)
    c_itr = (36, 104, 178)
    c_grid = (228, 233, 240)
    c_axis = (55, 65, 80)

    ns = [r["n"] for r in rows]
    labels_x = ["1k", "5k", "10k", "20k", "50k", "100k"]

    # ---------- Left panel: Linear vs Iterative (Line chart) ----------
    Lx1, Ly1, Lx2, Ly2 = 165, 130, 1020, 860
    draw.text((Lx1 + 115, 52), "(a) 顺序查找与迭代二分耗时趋势对比", font=f_title, fill=(25, 35, 50))

    max_y_l = 1100.0
    # Grid & Y ticks
    for v in range(0, 1101, 200):
        py = Ly2 - (v / max_y_l) * (Ly2 - Ly1)
        draw.line([(Lx1, py), (Lx2, py)], fill=c_grid, width=2)
        bb = draw.textbbox((0, 0), str(v), font=f_tick)
        draw.text((Lx1 - 18 - (bb[2] - bb[0]), py - 14), str(v), font=f_tick, fill=c_axis)
    # Axes
    draw.line([(Lx1, Ly1), (Lx1, Ly2), (Lx2, Ly2)], fill=c_axis, width=4)
    draw.text((Lx1 - 125, Ly1 - 45), "耗时 (ms)", font=f_axis, fill=c_axis)
    draw.text(((Lx1 + Lx2) // 2 - 110, Ly2 + 78), "数据规模 n = m", font=f_axis, fill=c_axis)

    # X positions (proportional to scale? Using categorical spacing is cleaner for 1k..100k readability!)
    xs_l = [Lx1 + 70 + i * ((Lx2 - Lx1 - 140) / (len(rows) - 1)) for i in range(len(rows))]
    for x, lb in zip(xs_l, labels_x):
        draw.line([(x, Ly2), (x, Ly2 + 10)], fill=c_axis, width=3)
        bb = draw.textbbox((0, 0), lb, font=f_tick)
        draw.text((x - (bb[2] - bb[0]) / 2, Ly2 + 20), lb, font=f_tick, fill=c_axis)

    # Plot Linear curve
    pts_lin = [(xs_l[i], Ly2 - (rows[i]["lin"] / max_y_l) * (Ly2 - Ly1)) for i in range(len(rows))]
    pts_itr = [(xs_l[i], Ly2 - (rows[i]["itr"] / max_y_l) * (Ly2 - Ly1)) for i in range(len(rows))]

    for i in range(len(rows) - 1):
        draw.line([pts_lin[i], pts_lin[i + 1]], fill=c_lin, width=6)
        draw.line([pts_itr[i], pts_itr[i + 1]], fill=c_itr, width=6)

    for i, (px, py) in enumerate(pts_lin):
        draw.ellipse((px - 10, py - 10, px + 10, py + 10), fill=c_lin, outline=(255, 255, 255), width=3)
        val_txt = f"{rows[i]['lin']:.1f}" if rows[i]["lin"] >= 10 else f"{rows[i]['lin']:.2f}"
        if i == len(rows) - 1:
            dx, dy = -82, -44
        elif i == len(rows) - 2:
            dx, dy = -92, -22
        else:
            dx, dy = -24, -40
        draw.text((px + dx, py + dy), val_txt, font=f_lbl, fill=c_lin)

    for i, (px, py) in enumerate(pts_itr):
        draw.rectangle((px - 9, py - 9, px + 9, py + 9), fill=c_itr, outline=(255, 255, 255), width=2)
        if i == len(rows) - 1:
            val_txt = f"{rows[i]['itr']:.2f} ms"
            draw.text((px - 52, py - 46), val_txt, font=f_lbl, fill=c_itr)

    # Speedup annotation placed cleanly in open white space
    ann_box = (Lx1 + 60, Ly1 + 210, Lx1 + 470, Ly1 + 335)
    draw.rounded_rectangle(ann_box, radius=14, fill=(242, 247, 255), outline=c_itr, width=3)
    draw_centered_text(draw, ann_box,
                       f"n = m = 100,000 实测\n迭代二分加速比达 {rows[-1]['spd']:.1f}×",
                       f_lbl, fill=(25, 68, 130), line_spacing=10)

    # Legend left
    leg_l = (Lx1 + 36, Ly1 + 22, Lx1 + 430, Ly1 + 145)
    draw.rounded_rectangle(leg_l, radius=12, fill=(250, 251, 253), outline=(205, 212, 222), width=2)
    draw.line([(Lx1 + 58, Ly1 + 55), (Lx1 + 112, Ly1 + 55)], fill=c_lin, width=6)
    draw.ellipse((Lx1 + 76, Ly1 + 46, Lx1 + 94, Ly1 + 64), fill=c_lin)
    draw.text((Lx1 + 128, Ly1 + 40), "顺序查找 O(nm)", font=f_leg, fill=(40, 48, 60))

    draw.line([(Lx1 + 58, Ly1 + 108), (Lx1 + 112, Ly1 + 108)], fill=c_itr, width=6)
    draw.rectangle((Lx1 + 76, Ly1 + 99, Lx1 + 94, Ly1 + 117), fill=c_itr)
    draw.text((Lx1 + 128, Ly1 + 93), "迭代二分 O(m log n)", font=f_leg, fill=(40, 48, 60))

    # ---------- Right panel: Recursive vs Iterative Binary Search (Grouped Bar) ----------
    Rx1, Ry1, Rx2, Ry2 = 1240, 130, 2105, 860
    draw.text((Rx1 + 85, 52), "(b) 递归二分与带剪枝迭代二分局部对比", font=f_title, fill=(25, 35, 50))

    max_y_r = 5.0
    for k in range(0, 6):
        v = float(k)
        py = Ry2 - (v / max_y_r) * (Ry2 - Ry1)
        draw.line([(Rx1, py), (Rx2, py)], fill=c_grid, width=2)
        lbl = f"{v:.1f}"
        bb = draw.textbbox((0, 0), lbl, font=f_tick)
        draw.text((Rx1 - 18 - (bb[2] - bb[0]), py - 14), lbl, font=f_tick, fill=c_axis)
    draw.line([(Rx1, Ry1), (Rx1, Ry2), (Rx2, Ry2)], fill=c_axis, width=4)
    draw.text((Rx1 - 115, Ry1 - 45), "耗时 (ms)", font=f_axis, fill=c_axis)
    draw.text(((Rx1 + Rx2) // 2 - 110, Ry2 + 78), "数据规模 n = m", font=f_axis, fill=c_axis)

    grp_w = (Rx2 - Rx1 - 80) / len(rows)
    bar_w = 46
    f_bar = load_font(FONT_SANS, 19)
    for i, r in enumerate(rows):
        gcx = Rx1 + 40 + (i + 0.5) * grp_w
        # Rec bar
        h_rec = (r["rec"] / max_y_r) * (Ry2 - Ry1)
        b1 = (gcx - bar_w - 5, Ry2 - h_rec, gcx - 5, Ry2)
        draw.rectangle(b1, fill=c_rec, outline=(165, 98, 20), width=2)
        # Itr bar
        h_itr = (r["itr"] / max_y_r) * (Ry2 - Ry1)
        b2 = (gcx + 5, Ry2 - h_itr, gcx + bar_w + 5, Ry2)
        draw.rectangle(b2, fill=c_itr, outline=(24, 72, 132), width=2)

        # Value labels cleanly centered above each bar
        t1 = f"{r['rec']:.2f}"
        t2 = f"{r['itr']:.2f}"
        bb1 = draw.textbbox((0, 0), t1, font=f_bar)
        bb2 = draw.textbbox((0, 0), t2, font=f_bar)
        draw.text((gcx - bar_w // 2 - 5 - (bb1[2] - bb1[0]) / 2, Ry2 - h_rec - 30),
                  t1, font=f_bar, fill=(160, 92, 15))
        draw.text((gcx + bar_w // 2 + 5 - (bb2[2] - bb2[0]) / 2, Ry2 - h_itr - 30),
                  t2, font=f_bar, fill=(24, 72, 132))

        bbx = draw.textbbox((0, 0), labels_x[i], font=f_tick)
        draw.text((gcx - (bbx[2] - bbx[0]) / 2, Ry2 + 20), labels_x[i], font=f_tick, fill=c_axis)

    # Legend right
    leg_r = (Rx1 + 36, Ry1 + 22, Rx1 + 455, Ry1 + 145)
    draw.rounded_rectangle(leg_r, radius=12, fill=(250, 251, 253), outline=(205, 212, 222), width=2)
    draw.rectangle((Rx1 + 60, Ry1 + 43, Rx1 + 98, Ry1 + 67), fill=c_rec, outline=(165, 98, 20), width=2)
    draw.text((Rx1 + 115, Ry1 + 40), "递归式二分查找", font=f_leg, fill=(40, 48, 60))
    draw.rectangle((Rx1 + 60, Ry1 + 96, Rx1 + 98, Ry1 + 120), fill=c_itr, outline=(24, 72, 132), width=2)
    draw.text((Rx1 + 115, Ry1 + 93), "带边界剪枝迭代二分", font=f_leg, fill=(40, 48, 60))

    save_supersampled(img, os.path.join(FIG_DIR, "fig5_2_perf_comparison.png"), scale=2)

if __name__ == "__main__":
    make_fig3_1()
    make_fig3_2()
    make_fig5_1()
    make_fig5_2()
    print("All 4 figures generated successfully.")
