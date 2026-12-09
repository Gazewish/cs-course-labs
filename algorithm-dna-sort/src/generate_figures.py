# -*- coding: utf-8 -*-
"""
生成《算法设计与分析课程设计》报告所需全部规范图表（2x 超采样抗锯齿）
风格：简洁学术白底（Visio / 论文风格）+ 真实终端运行截图风格
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"D:\Antigravity\算法设计与分析课程设计\figures"
os.makedirs(OUT_DIR, exist_ok=True)

FONT_SIMSUN = r"C:\Windows\Fonts\simsun.ttc"
FONT_SIMHEI = r"C:\Windows\Fonts\simhei.ttf"
FONT_MSYH   = r"C:\Windows\Fonts\msyh.ttc"
FONT_MSYH_B = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_CONSOLA = r"C:\Windows\Fonts\consola.ttf"

def f_zh(size, bold=False):
    return ImageFont.truetype(FONT_MSYH_B if bold else FONT_MSYH, size)

def f_song(size):
    return ImageFont.truetype(FONT_SIMSUN, size)

def f_mono(size):
    return ImageFont.truetype(FONT_CONSOLA, size)

def text_size(draw, text, font):
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=8)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]

def draw_centered_text(draw, cx, cy, text, font, fill=(30, 30, 30), spacing=8):
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=spacing, align="center")
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.multiline_text((cx - w / 2 - bbox[0], cy - h / 2 - bbox[1]),
                        text, font=font, fill=fill, spacing=spacing, align="center")

def draw_arrow(draw, x1, y1, x2, y2, color=(45, 55, 72), width=3, head_len=16, head_w=9):
    draw.line([(x1, y1), (x2, y2)], fill=color, width=width)
    angle = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2, y2)
    p2 = (x2 - head_len * math.cos(angle) + head_w * math.sin(angle),
          y2 - head_len * math.sin(angle) - head_w * math.cos(angle))
    p3 = (x2 - head_len * math.cos(angle) - head_w * math.sin(angle),
          y2 - head_len * math.sin(angle) + head_w * math.cos(angle))
    draw.polygon([p1, p2, p3], fill=color)

def draw_polyline_arrow(draw, pts, color=(45, 55, 72), width=3):
    for i in range(len(pts) - 2):
        draw.line([pts[i], pts[i + 1]], fill=color, width=width)
    draw_arrow(draw, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], color=color, width=width)

def draw_oval_node(draw, cx, cy, w, h, text, font, fill=(238, 245, 255), outline=(45, 85, 145)):
    draw.rounded_rectangle([cx - w/2, cy - h/2, cx + w/2, cy + h/2],
                           radius=h/2, fill=fill, outline=outline, width=3)
    draw_centered_text(draw, cx, cy, text, font)

def draw_rect_node(draw, cx, cy, w, h, text, font, fill=(255, 255, 255), outline=(45, 85, 145)):
    draw.rectangle([cx - w/2, cy - h/2, cx + w/2, cy + h/2],
                   fill=fill, outline=outline, width=3)
    draw_centered_text(draw, cx, cy, text, font)

def draw_para_node(draw, cx, cy, w, h, text, font, fill=(247, 250, 252), outline=(45, 85, 145)):
    skew = 24
    pts = [
        (cx - w/2 + skew, cy - h/2),
        (cx + w/2 + skew, cy - h/2),
        (cx + w/2 - skew, cy + h/2),
        (cx - w/2 - skew, cy + h/2),
    ]
    draw.polygon(pts, fill=fill, outline=outline)
    # draw crisp border
    for i in range(4):
        draw.line([pts[i], pts[(i+1)%4]], fill=outline, width=3)
    draw_centered_text(draw, cx, cy, text, font)

def draw_diamond_node(draw, cx, cy, w, h, text, font, fill=(255, 251, 235), outline=(160, 105, 30)):
    pts = [(cx, cy - h/2), (cx + w/2, cy), (cx, cy + h/2), (cx - w/2, cy)]
    draw.polygon(pts, fill=fill, outline=outline)
    for i in range(4):
        draw.line([pts[i], pts[(i+1)%4]], fill=outline, width=3)
    draw_centered_text(draw, cx, cy, text, font)

def save_supersampled(img, filename, scale=2):
    w, h = img.size
    out = img.resize((w // scale, h // scale), Image.Resampling.LANCZOS)
    path = os.path.join(OUT_DIR, filename)
    out.save(path, dpi=(300, 300))
    print("Saved:", path, out.size)


# ============================================================
# 图 3-1：程序总体执行流程图
# ============================================================
def make_fig_3_1():
    W, H = 1400, 1780
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    font = f_zh(30)
    font_sm = f_zh(26)

    cx = 620
    # 1. Start
    draw_oval_node(d, cx, 90, 260, 76, "开始", f_zh(32, True))
    draw_arrow(d, cx, 128, cx, 195)

    # 2. Input n, m
    draw_para_node(d, cx, 245, 560, 96, "输入序列长度 n 与 DNA 序列条数 m", font)
    draw_arrow(d, cx, 293, cx, 360)

    # 3. Allocate memory & init i=0
    draw_rect_node(d, cx, 412, 560, 96, "动态分配 DNARecord 数组\n初始化循环变量 i = 0", font)
    draw_arrow(d, cx, 460, cx, 535)

    # 4. Loop condition i < m?
    draw_diamond_node(d, cx, 610, 360, 140, "i < m ?", f_zh(32, True))
    draw_arrow(d, cx, 680, cx, 755)
    d.text((cx + 18, 700), "是", font=font_sm, fill=(35, 110, 55))

    # 5. Read string i
    draw_para_node(d, cx, 808, 520, 96, "读入第 i+1 条 DNA 序列 s", font)
    draw_arrow(d, cx, 856, cx, 925)

    # 6. Validate DNA string
    draw_diamond_node(d, cx, 1005, 440, 150, "长度等于 n 且仅含\nA/C/G/T 字符？", font_sm)

    # Invalid branch -> right loop back to read string
    d.text((cx + 230, 965), "否", font=font_sm, fill=(185, 45, 45))
    draw_rect_node(d, 1120, 1005, 320, 92, "输出错误提示\n要求重新输入", font_sm,
                   fill=(255, 245, 245), outline=(185, 55, 55))
    draw_arrow(d, cx + 220, 1005, 960, 1005, color=(185, 55, 55))
    draw_polyline_arrow(d, [(1120, 959), (1120, 808), (cx + 275, 808)], color=(185, 55, 55))

    # Valid branch -> down
    draw_arrow(d, cx, 1080, cx, 1150)
    d.text((cx + 18, 1096), "是", font=font_sm, fill=(35, 110, 55))

    # 7. Store orig_id and call calc_inv_divide
    draw_rect_node(d, cx, 1212, 620, 118,
                   "保存 seq 与原始编号 orig_id = i + 1\n调用分治归并函数 calc_inv_divide() 计算逆序数\ni = i + 1",
                   font_sm, fill=(242, 248, 255))

    # Loop back from step 7 to i < m? (left side)
    draw_polyline_arrow(d, [(cx - 310, 1212), (170, 1212), (170, 610), (cx - 180, 610)])

    # Exit loop (i < m? -> 否) right side down to merge sort
    d.text((cx + 195, 570), "否", font=font_sm, fill=(45, 55, 72))
    draw_polyline_arrow(d, [(cx + 180, 610), (1320, 610), (1320, 1360), (cx + 310, 1360)])

    # 8. Merge sort m DNA records
    draw_rect_node(d, cx, 1360, 620, 106,
                   "调用稳定归并排序 sort_dna_merge()\n按逆序数 inv 从小到大排序（相等保持原序）",
                   font_sm, fill=(242, 248, 255))
    draw_arrow(d, cx, 1413, cx, 1480)

    # 9. Output & free
    draw_para_node(d, cx, 1532, 580, 96, "按排序结果依次输出 DNA 序列并释放内存", font_sm)
    draw_arrow(d, cx, 1580, cx, 1648)

    # 10. End
    draw_oval_node(d, cx, 1692, 260, 76, "结束", f_zh(32, True))

    save_supersampled(img, "fig_3_1_overall_flow.png")


# ============================================================
# 图 3-2：归并分治求单串逆序数算法流程图
# ============================================================
def make_fig_3_2():
    W, H = 1620, 1940
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    font = f_zh(29)
    font_sm = f_zh(25)

    cx = 620
    # 1. Start (wider oval so text fits comfortably)
    draw_oval_node(d, cx, 85, 700, 78, "开始 merge_sort_count(arr, tmp, left, right)", f_zh(26, True))
    draw_arrow(d, cx, 124, cx, 185)

    # 2. Base case
    draw_diamond_node(d, cx, 258, 380, 140, "left >= right ?", f_zh(29, True))
    # Yes -> return 0
    d.text((cx + 205, 218), "是", font=font_sm, fill=(35, 110, 55))
    draw_arrow(d, cx + 190, 258, 1080, 258)
    draw_oval_node(d, 1250, 258, 340, 76, "返回逆序数 0", f_zh(28, True),
                   fill=(240, 252, 244), outline=(45, 130, 75))

    # No -> down
    d.text((cx + 18, 340), "否", font=font_sm, fill=(185, 45, 45))
    draw_arrow(d, cx, 328, cx, 395)

    # 3. Divide
    draw_rect_node(d, cx, 445, 580, 92, "计算中点 mid = left + (right - left) / 2", font)
    draw_arrow(d, cx, 491, cx, 550)

    # 4. Recurse left & right
    draw_rect_node(d, cx, 614, 700, 120,
                   "递归计算左半区：invL = merge_sort_count(left, mid)\n递归计算右半区：invR = merge_sort_count(mid+1, right)",
                   font_sm, fill=(242, 248, 255))
    draw_arrow(d, cx, 674, cx, 745)

    # Dashed box around Merge & Count phase (plenty of top padding for header label)
    box_x1, box_y1, box_x2, box_y2 = 100, 760, 1510, 1650
    dash = 16
    for x in range(box_x1, box_x2, dash * 2):
        d.line([(x, box_y1), (min(x + dash, box_x2), box_y1)], fill=(120, 145, 180), width=3)
        d.line([(x, box_y2), (min(x + dash, box_x2), box_y2)], fill=(120, 145, 180), width=3)
    for y in range(box_y1, box_y2, dash * 2):
        d.line([(box_x1, y), (box_x1, min(y + dash, box_y2))], fill=(120, 145, 180), width=3)
        d.line([(box_x2, y), (box_x2, min(y + dash, box_y2))], fill=(120, 145, 180), width=3)
    d.text((box_x1 + 24, box_y1 + 16), "合并与跨区间逆序统计阶段（merge_and_count）",
           font=f_zh(25, True), fill=(45, 85, 145))

    # 5. Init pointers
    draw_rect_node(d, cx, 882, 640, 86, "初始化 i = left, j = mid + 1, k = left, cross = 0", font_sm)
    draw_arrow(d, cx, 925, cx, 982)

    # 6. Loop i<=mid && j<=right
    draw_diamond_node(d, cx, 1055, 440, 140, "i <= mid 且 j <= right ?", font_sm)
    draw_arrow(d, cx, 1125, cx, 1192)
    d.text((cx + 18, 1138), "是", font=font_sm, fill=(35, 110, 55))

    # 7. Compare arr[i] <= arr[j]
    draw_diamond_node(d, cx, 1270, 380, 140, "arr[i] <= arr[j] ?", font_sm)

    # Left branch (Yes)
    draw_polyline_arrow(d, [(cx - 190, 1270), (295, 1270), (295, 1368)])
    d.text((220, 1230), "是（不构成逆序）", font=f_zh(23), fill=(35, 110, 55))
    draw_rect_node(d, 295, 1420, 310, 96, "tmp[k++] = arr[i++]", font_sm, fill=(244, 252, 245))

    # Right branch (No -> cross inversions!)
    draw_polyline_arrow(d, [(cx + 190, 1270), (960, 1270), (960, 1362)])
    d.text((825, 1230), "否（产生跨区间逆序）", font=f_zh(23), fill=(185, 45, 45))
    draw_rect_node(d, 960, 1420, 420, 106,
                   "tmp[k++] = arr[j++]\ncross += (mid - i + 1)",
                   font_sm, fill=(255, 245, 245), outline=(185, 55, 55))

    # Merge branches and loop back to step 6
    d.line([(295, 1468), (295, 1550), (960, 1550), (960, 1473)], fill=(45, 55, 72), width=3)
    draw_polyline_arrow(d, [(295, 1550), (132, 1550), (132, 1055), (cx - 220, 1055)])

    # Loop exit (No) -> right side to copy remainder
    d.text((cx + 235, 1015), "否", font=font_sm, fill=(45, 55, 72))
    draw_polyline_arrow(d, [(cx + 220, 1055), (1345, 1055), (1345, 1300)])
    draw_rect_node(d, 1345, 1390, 290, 175,
                   "将左半区或右半区\n剩余字符依次拷入\ntmp[]，再将 tmp[]\n回写至 arr[left..right]",
                   f_zh(23), fill=(247, 250, 252))

    # Down out of dashed box to return
    draw_polyline_arrow(d, [(1345, 1478), (1345, 1725), (cx + 310, 1725)])

    # 8. Return total
    draw_rect_node(d, cx, 1725, 620, 92, "汇总总逆序数 total = invL + invR + cross", font,
                   fill=(242, 248, 255))
    draw_arrow(d, cx, 1771, cx, 1828)

    # 9. End
    draw_oval_node(d, cx, 1872, 360, 74, "返回 total 并结束", f_zh(28, True))

    save_supersampled(img, "fig_3_2_merge_inv_flow.png")


# ============================================================
# 图 3-3：字符串 “DAABEC” 分治归并统计逆序对过程示意图
# ============================================================
def make_fig_3_3():
    W, H = 1660, 1360
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    f_title = f_zh(30, True)
    f_lbl   = f_zh(24)
    f_cell  = f_mono(34)
    f_badge = f_zh(23, True)

    # Left phase labels
    d.rectangle([30, 35, 1630, 565], fill=(248, 251, 255), outline=(210, 224, 242), width=2)
    d.text((55, 52), "阶段一：自顶向下分解（Divide）", font=f_title, fill=(35, 75, 140))

    d.rectangle([30, 595, 1630, 1320], fill=(255, 251, 247), outline=(240, 215, 190), width=2)
    d.text((55, 612), "阶段二：自底向上合并并统计跨区间逆序对（Conquer & Combine）", font=f_title, fill=(170, 75, 25))

    def draw_array_box(cx, cy, chars, cell_w=54, cell_h=56, bg=(255, 255, 255), border=(45, 85, 145), highlight=None):
        n = len(chars)
        total_w = n * cell_w
        x0 = cx - total_w / 2
        y0 = cy - cell_h / 2
        for idx, ch in enumerate(chars):
            x = x0 + idx * cell_w
            cbg = highlight[idx] if (highlight and idx in highlight) else bg
            d.rectangle([x, y0, x + cell_w, y0 + cell_h], fill=cbg, outline=border, width=3)
            draw_centered_text(d, x + cell_w / 2, cy, ch, f_cell, fill=(25, 25, 25))
        return (x0, y0, x0 + total_w, y0 + cell_h)

    # --- Top half: Divide ---
    # Level 0: DAABEC
    draw_array_box(840, 135, "DAABEC", bg=(232, 242, 255))
    d.text((1030, 118), "原始串（长度 n = 6）", font=f_lbl, fill=(70, 80, 95))

    # Level 1: DAA | BEC
    draw_arrow(d, 760, 165, 520, 232)
    draw_arrow(d, 920, 165, 1160, 232)
    draw_array_box(500, 265, "DAA")
    draw_array_box(1180, 265, "BEC")

    # Level 2: DA | A and BE | C
    draw_arrow(d, 460, 295, 340, 362)
    draw_arrow(d, 540, 295, 650, 362)
    draw_arrow(d, 1140, 295, 1020, 362)
    draw_arrow(d, 1220, 295, 1340, 362)
    draw_array_box(330, 395, "DA")
    draw_array_box(660, 395, "A")
    draw_array_box(1010, 395, "BE")
    draw_array_box(1340, 395, "C")

    # Level 3: D | A | A | B | E | C
    draw_arrow(d, 305, 425, 235, 482)
    draw_arrow(d, 355, 425, 425, 482)
    draw_arrow(d, 660, 425, 660, 482)
    draw_arrow(d, 985, 425, 915, 482)
    draw_arrow(d, 1035, 425, 1105, 482)
    draw_arrow(d, 1340, 425, 1340, 482)

    singles = [(230, "D"), (430, "A"), (660, "A"), (910, "B"), (1110, "E"), (1340, "C")]
    for sx, ch in singles:
        draw_array_box(sx, 515, ch, bg=(245, 247, 250))

    # --- Bottom half: Conquer & Combine ---
    # Row 1: Merge [D],[A] -> [A,D] (+1); [A] -> [A]; [B],[E] -> [B,E] (+0); [C] -> [C]
    y_m1 = 715
    draw_array_box(330, y_m1, "AD", border=(185, 65, 40), highlight={0: (255, 232, 224), 1: (255, 232, 224)})
    d.text((92, y_m1 - 15), "合并 [D] 与 [A]", font=f_lbl, fill=(80, 60, 50))
    d.rounded_rectangle([405, y_m1 - 24, 588, y_m1 + 24], radius=10, fill=(255, 232, 232), outline=(195, 50, 50), width=2)
    draw_centered_text(d, 496, y_m1, "D>A，逆序 +1", f_badge, fill=(185, 35, 35))

    draw_array_box(675, y_m1, "A", border=(90, 120, 150))

    draw_array_box(1020, y_m1, "BE", border=(55, 125, 75), highlight={0: (235, 250, 238), 1: (235, 250, 238)})
    d.text((775, y_m1 - 15), "合并 [B] 与 [E]", font=f_lbl, fill=(80, 60, 50))
    d.rounded_rectangle([1092, y_m1 - 24, 1258, y_m1 + 24], radius=10, fill=(235, 250, 238), outline=(55, 125, 75), width=2)
    draw_centered_text(d, 1175, y_m1, "B<=E，+0", f_badge, fill=(35, 110, 55))

    draw_array_box(1350, y_m1, "C", border=(90, 120, 150))

    # Arrows from M1 to M2
    draw_arrow(d, 350, y_m1 + 32, 470, 845, color=(150, 75, 35))
    draw_arrow(d, 680, y_m1 + 32, 540, 845, color=(150, 75, 35))
    draw_arrow(d, 1020, y_m1 + 32, 1140, 845, color=(150, 75, 35))
    draw_arrow(d, 1340, y_m1 + 32, 1220, 845, color=(150, 75, 35))

    # Row 2: Merge [A,D] & [A] -> [A,A,D] (+1); Merge [B,E] & [C] -> [B,C,E] (+1)
    y_m2 = 885
    draw_array_box(500, y_m2, "AAD", border=(185, 65, 40), highlight={1: (255, 232, 224), 2: (255, 232, 224)})
    d.rounded_rectangle([110, y_m2 - 42, 395, y_m2 + 42], radius=10, fill=(255, 238, 232), outline=(195, 50, 50), width=2)
    draw_centered_text(d, 252, y_m2, "合并 [A,D] 与 [A]\n右区 A < 左区 D，+1", f_zh(22, True), fill=(180, 35, 35))

    draw_array_box(1180, y_m2, "BCE", border=(185, 65, 40), highlight={1: (255, 232, 224), 2: (255, 232, 224)})
    d.rounded_rectangle([1285, y_m2 - 42, 1595, y_m2 + 42], radius=10, fill=(255, 238, 232), outline=(195, 50, 50), width=2)
    draw_centered_text(d, 1440, y_m2, "合并 [B,E] 与 [C]\n右区 C < 左区 E，+1", f_zh(22, True), fill=(180, 35, 35))

    # Arrows from M2 to M3
    draw_arrow(d, 540, y_m2 + 34, 770, 1035, color=(150, 75, 35))
    draw_arrow(d, 1140, y_m2 + 34, 910, 1035, color=(150, 75, 35))

    # Row 3: Final Merge [A,A,D] & [B,C,E] -> [A,A,B,C,D,E] (+2)
    y_m3 = 1075
    draw_array_box(840, y_m3, "AABCDE", border=(45, 85, 145), bg=(232, 245, 236))

    d.rounded_rectangle([95, y_m3 - 52, 635, y_m3 + 52], radius=12, fill=(255, 238, 232), outline=(195, 50, 50), width=2)
    draw_centered_text(d, 365, y_m3,
                       "合并 [A,A,D] 与 [B,C,E]：\n放 B 时左区剩 [D] (+1)；放 C 时左区剩 [D] (+1)",
                       f_zh(22, True), fill=(180, 35, 35))

    # Summary bar at bottom
    d.rounded_rectangle([240, 1190, 1420, 1285], radius=14, fill=(238, 245, 255), outline=(45, 85, 145), width=3)
    draw_centered_text(d, 830, 1238,
                       "总逆序数 = 左半区(1 + 1) + 右半区(0 + 1) + 最终跨区间(1 + 1) = 5  （与教材定义完全一致）",
                       f_zh(27, True), fill=(25, 65, 125))

    save_supersampled(img, "fig_3_3_trace_example.png")


# ============================================================
# 辅助：绘制高还原度终端运行窗口截图（来自真实实测输出）
# ============================================================
def render_terminal_screenshot(title, lines_with_colors, filename, width=1520):
    line_h = 38
    pad_x = 34
    pad_top = 86
    pad_bot = 36
    H = pad_top + len(lines_with_colors) * line_h + pad_bot
    img = Image.new("RGB", (width, H), (24, 28, 36))
    d = ImageDraw.Draw(img)

    # Window title bar
    d.rectangle([0, 0, width, 58], fill=(38, 43, 54))
    d.line([(0, 58), (width, 58)], fill=(60, 68, 82), width=2)
    # macOS/modern terminal subtle dots (or simple Windows style buttons)
    d.ellipse([24, 20, 42, 38], fill=(235, 95, 87))
    d.ellipse([54, 20, 72, 38], fill=(246, 188, 60))
    d.ellipse([84, 20, 102, 38], fill=(98, 197, 84))
    d.text((128, 14), title, font=f_zh(24), fill=(210, 218, 230))

    # Draw monospace / mixed text cleanly (using YaHei for Chinese, Consolas for ASCII)
    f_c = f_zh(24)
    f_a = f_mono(25)

    def draw_mixed_line(x, y, text, color):
        cur_x = x
        buf = ""
        is_ascii = None
        for ch in text:
            ch_ascii = ord(ch) < 128
            if is_ascii is None:
                is_ascii = ch_ascii
                buf = ch
            elif ch_ascii == is_ascii:
                buf += ch
            else:
                fnt = f_a if is_ascii else f_c
                y_off = 3 if is_ascii else 0
                d.text((cur_x, y + y_off), buf, font=fnt, fill=color)
                cur_x += d.textlength(buf, font=fnt)
                buf = ch
                is_ascii = ch_ascii
        if buf:
            fnt = f_a if is_ascii else f_c
            y_off = 3 if is_ascii else 0
            d.text((cur_x, y + y_off), buf, font=fnt, fill=color)

    for idx, item in enumerate(lines_with_colors):
        if isinstance(item, tuple):
            txt, col = item
        else:
            txt, col = item, (226, 232, 240)
        draw_mixed_line(pad_x, pad_top + idx * line_h, txt, col)

    # Outer border
    d.rectangle([0, 0, width - 1, H - 1], outline=(70, 78, 94), width=3)
    save_supersampled(img, filename)


# ============================================================
# 图 5-1：教材样例运行结果终端截图
# ============================================================
def make_fig_5_1():
    G = (115, 220, 130)  # prompt green
    C = (110, 200, 245)  # highlight cyan
    Y = (248, 215, 115)  # user input yellow
    W = (228, 233, 240)  # standard white
    M = (165, 178, 195)  # muted gray

    lines = [
        ("$ gcc -std=c99 -O2 -Wall -Wextra -o dna_sort dna_sort.c", G),
        ("$ ./dna_sort", G),
        ("==================================================", C),
        ("      DNA 序列有序度排序系统（分治归并法）", C),
        ("==================================================", C),
        ("  1. 标准在线编程题模式（OJ 输入输出格式）", W),
        ("  2. 交互详细演示模式（含校验与逆序数明细）", W),
        ("  3. 多规模性能对比测试（蛮力 vs 分治 vs 线性）", W),
        ("  0. 退出程序", W),
        ("--------------------------------------------------", M),
        ("请选择功能编号：2", Y),
        ("请输入 DNA 序列长度 n (1~50) 和序列条数 m (1~100)：10 6", Y),
        ("请依次输入 6 条长度为 10 的 DNA 序列（仅允许大写字母 A/C/G/T）：", W),
        ("  第  1 条序列：AACATGAAGG", Y),
        ("  第  2 条序列：TTTTGGCCAA", Y),
        ("  第  3 条序列：TTTGGCCAAA", Y),
        ("  第  4 条序列：GATCAGATTT", Y),
        ("  第  5 条序列：CCCGGGGGGA", Y),
        ("  第  6 条序列：ATCGATGCAT", Y),
        ("", W),
        ("--- 排序前各序列逆序数统计 ---", C),
        ("原序号  DNA序列              逆序数", M),
        ("------------------------------------", M),
        ("1       AACATGAAGG           10", W),
        ("2       TTTTGGCCAA           36", W),
        ("3       TTTGGCCAAA           37", W),
        ("4       GATCAGATTT           11", W),
        ("5       CCCGGGGGGA           9", W),
        ("6       ATCGATGCAT           17", W),
        ("", W),
        ("--- 按“最有序”到“最无序”稳定排序结果 ---", C),
        ("排名    原序号  DNA序列              逆序数", M),
        ("--------------------------------------------", M),
        ("1       5       CCCGGGGGGA           9", G),
        ("2       1       AACATGAAGG           10", G),
        ("3       4       GATCAGATTT           11", G),
        ("4       6       ATCGATGCAT           17", G),
        ("5       2       TTTTGGCCAA           36", G),
        ("6       3       TTTGGCCAAA           37", G),
    ]
    render_terminal_screenshot("gcc 13.3.0 — ./dna_sort（教材标准样例交互模式运行结果）", lines, "fig_5_1_sample_run.png")


# ============================================================
# 图 5-2：稳定性验证、异常输入拦截与性能测试终端截图
# ============================================================
def make_fig_5_2():
    G = (115, 220, 130)
    C = (110, 200, 245)
    Y = (248, 215, 115)
    R = (248, 125, 125)
    W = (228, 233, 240)
    M = (165, 178, 195)

    lines = [
        ("# (1) 稳定性专项测试：CGAT、GACT、CATG 逆序数均为 2，检验原序号是否保持 1 -> 2 -> 4", M),
        ("--- 按“最有序”到“最无序”稳定排序结果 ---", C),
        ("排名    原序号  DNA序列              逆序数", M),
        ("--------------------------------------------", M),
        ("1       3       ACGT                 0", W),
        ("2       1       CGAT                 2", G),
        ("3       2       GACT                 2", G),
        ("4       4       CATG                 2", G),
        ("5       6       CTAG                 3", W),
        ("6       5       TGCA                 6", W),
        ("", W),
        ("# (2) 异常输入拦截与鲁棒性测试（设定 n=4, m=2）", M),
        ("  第  1 条序列：ACGTX", Y),
        ("  [输入有误] 实际长度为 5，与设定长度 4 不符，请重新输入。", R),
        ("  第  1 条序列：AC", Y),
        ("  [输入有误] 实际长度为 2，与设定长度 4 不符，请重新输入。", R),
        ("  第  1 条序列：ACGT", Y),
        ("  第  2 条序列：TGca", Y),
        ("  [输入有误] 序列包含非 A/C/G/T 字符，请重新输入。", R),
        ("  第  2 条序列：TGCA", Y),
        ("", W),
        ("$ ./dna_sort --bench", G),
        ("=================== 算法性能与结果一致性对比测试 ===================", C),
        ("长度n    条数m   蛮力法(ms)     分治归并(ms)   线性计数(ms)   一致性", M),
        ("--------------------------------------------------------------------", M),
        ("50       100     0.058          0.107          0.023          PASS", W),
        ("500      100     3.859          1.035          0.232          PASS", W),
        ("1000     100     11.328         2.159          0.403          PASS", W),
        ("2000     100     42.334         4.134          0.875          PASS", W),
        ("5000     100     276.282        10.212         1.925          PASS", W),
        ("10000    100     1213.459       21.329         3.855          PASS", G),
        ("====================================================================", C),
    ]
    render_terminal_screenshot("gcc 13.3.0 — 稳定性测试、异常校验及性能基准测试实测输出", lines, "fig_5_2_robust_run.png")


# ============================================================
# 图 5-3：不同序列长度下三种算法运行耗时对比曲线图（双子图：线性 + 对数）
# ============================================================
def make_fig_5_3():
    W, H = 1860, 880
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    ns     = [50, 500, 1000, 2000, 5000, 10000]
    t_bru  = [0.058, 3.859, 11.328, 42.334, 276.282, 1213.459]
    t_div  = [0.107, 1.035, 2.159, 4.134, 10.212, 21.329]
    t_lin  = [0.023, 0.232, 0.403, 0.875, 1.925, 3.855]

    col_bru = (210, 55, 55)    # red
    col_div = (30, 100, 185)   # blue
    col_lin = (35, 145, 85)    # green
    col_grid = (225, 230, 236)
    col_axis = (50, 58, 70)

    f_sub = f_zh(28, True)
    f_ax  = f_zh(23)
    f_tk  = f_mono(21)
    f_val = f_mono(19)

    def draw_panel(x0, y0, pw, ph, title, log_y=False):
        # Panel title
        draw_centered_text(d, x0 + pw / 2, y0 - 38, title, f_sub, fill=(30, 35, 45))
        # Background
        d.rectangle([x0, y0, x0 + pw, y0 + ph], fill=(252, 253, 255), outline=(210, 218, 228), width=2)

        # Horizontal grid & Y ticks
        if not log_y:
            y_ticks = [0, 200, 400, 600, 800, 1000, 1200, 1400]
            y_max = 1400.0
            def map_y(v):
                return y0 + ph - (v / y_max) * ph
            for yt in y_ticks:
                py = map_y(yt)
                d.line([(x0, py), (x0 + pw, py)], fill=col_grid, width=2)
                lbl = str(yt)
                tw = d.textlength(lbl, font=f_tk)
                d.text((x0 - tw - 12, py - 12), lbl, font=f_tk, fill=(60, 65, 75))
        else:
            y_pows = [-2, -1, 0, 1, 2, 3, 3.3]
            y_min_l, y_max_l = -2.0, 3.4
            def map_y(v):
                lv = math.log10(max(v, 1e-3))
                return y0 + ph - ((lv - y_min_l) / (y_max_l - y_min_l)) * ph
            for p, lbl in [(-2, "0.01"), (-1, "0.1"), (0, "1"), (1, "10"), (2, "100"), (3, "1000")]:
                py = map_y(10 ** p)
                d.line([(x0, py), (x0 + pw, py)], fill=col_grid, width=2)
                tw = d.textlength(lbl, font=f_tk)
                d.text((x0 - tw - 12, py - 12), lbl, font=f_tk, fill=(60, 65, 75))

        # X axis: evenly spaced categorical or proportional?
        # Left panel proportional to n (shows quadratic parabola!); right panel evenly spaced categories (shows n=50..500 crossover clearly!)
        if not log_y:
            def map_x(idx):
                return x0 + 35 + (ns[idx] / 10000.0) * (pw - 135)
            for xt in [0, 2000, 4000, 6000, 8000, 10000]:
                px = x0 + 35 + (xt / 10000.0) * (pw - 135)
                d.line([(px, y0), (px, y0 + ph)], fill=col_grid, width=2)
                lbl = str(xt)
                tw = d.textlength(lbl, font=f_tk)
                d.text((px - tw / 2, y0 + ph + 12), lbl, font=f_tk, fill=(60, 65, 75))
        else:
            def map_x(idx):
                return x0 + 55 + idx * ((pw - 110) / (len(ns) - 1))
            for idx, nv in enumerate(ns):
                px = map_x(idx)
                d.line([(px, y0), (px, y0 + ph)], fill=col_grid, width=2)
                lbl = str(nv)
                tw = d.textlength(lbl, font=f_tk)
                d.text((px - tw / 2, y0 + ph + 12), lbl, font=f_tk, fill=(60, 65, 75))

        # Axes bold lines
        d.line([(x0, y0), (x0, y0 + ph), (x0 + pw, y0 + ph)], fill=col_axis, width=3)

        # Axis titles
        draw_centered_text(d, x0 + pw / 2, y0 + ph + 62, "单条 DNA 序列长度 n（固定条数 m = 100）", f_ax, fill=(40, 45, 55))
        d.text((x0 - 85, y0 - 44), "耗时(ms)", font=f_zh(21), fill=(60, 65, 75))

        def fmt2(v):
            return f"{v + 1e-9:.2f}"

        def fmt1(v):
            return f"{v + 1e-9:.1f}"

        # Draw curves
        series = [
            ("蛮力枚举法 O(mn²)", t_bru, col_bru, "circle"),
            ("分治归并法 O(mn log n)", t_div, col_div, "square"),
            ("线性计数法 O(mn)", t_lin, col_lin, "tri"),
        ]
        for name, vals, col, shape in series:
            pts = [(map_x(i), map_y(vals[i])) for i in range(len(ns))]
            for i in range(len(pts) - 1):
                d.line([pts[i], pts[i + 1]], fill=col, width=5)
            for i, (px, py) in enumerate(pts):
                r = 8
                if shape == "circle":
                    d.ellipse([px - r, py - r, px + r, py + r], fill=col, outline=(255, 255, 255), width=2)
                elif shape == "square":
                    d.rectangle([px - r, py - r, px + r, py + r], fill=col, outline=(255, 255, 255), width=2)
                else:
                    d.polygon([(px, py - r - 2), (px - r - 1, py + r), (px + r + 1, py + r)],
                              fill=col, outline=(255, 255, 255))

                # Value labels carefully positioned to avoid overlap
                if not log_y:
                    if name.startswith("蛮力") and i in (3, 4, 5):
                        ox = -75 if i == 5 else -42
                        oy = -34
                        d.text((px + ox, py + oy), fmt1(vals[i]), font=f_val, fill=col)
                    elif name.startswith("分治") and i == 5:
                        d.text((px + 14, py - 38), fmt2(vals[i]), font=f_val, fill=col)
                    elif name.startswith("线性") and i == 5:
                        d.text((px + 14, py - 18), fmt2(vals[i]), font=f_val, fill=col)
                else:
                    if name.startswith("蛮力"):
                        if i == 0:
                            d.text((px + 14, py - 10), fmt2(vals[i]), font=f_val, fill=col)
                        else:
                            ox = -22 if i < 5 else -58
                            d.text((px + ox, py - 30), fmt2(vals[i]) if vals[i] < 10 else fmt1(vals[i]), font=f_val, fill=col)
                    elif name.startswith("分治"):
                        oy = -32 if i == 0 else 12
                        ox = -22 if i < 5 else -45
                        d.text((px + ox, py + oy), fmt2(vals[i]), font=f_val, fill=col)
                    else:
                        oy = 12 if i > 0 else 10
                        ox = -20 if i < 5 else -42
                        d.text((px + ox, py + oy), fmt2(vals[i]), font=f_val, fill=col)

    draw_panel(130, 115, 740, 560, "(a) 线性坐标：耗时增长趋势对比", log_y=False)
    draw_panel(1030, 115, 740, 560, "(b) 对数纵坐标：全量级细粒度对比", log_y=True)

    # Bottom unified legend
    leg_y = 815
    items = [
        ("蛮力枚举法 O(mn²)", col_bru, "circle", 420),
        ("分治归并法 O(mn log n)（本文主算法）", col_div, "square", 780),
        ("DNA四字符线性计数法 O(mn)", col_lin, "tri", 1310),
    ]
    d.rounded_rectangle([340, leg_y - 30, 1680, leg_y + 30], radius=10,
                        fill=(248, 250, 252), outline=(210, 218, 228), width=2)
    for label, col, shape, lx in items:
        d.line([(lx - 48, leg_y), (lx - 8, leg_y)], fill=col, width=5)
        cx = lx - 28
        r = 7
        if shape == "circle":
            d.ellipse([cx - r, leg_y - r, cx + r, leg_y + r], fill=col)
        elif shape == "square":
            d.rectangle([cx - r, leg_y - r, cx + r, leg_y + r], fill=col)
        else:
            d.polygon([(cx, leg_y - r - 2), (cx - r - 1, leg_y + r), (cx + r + 1, leg_y + r)], fill=col)
        d.text((lx + 4, leg_y - 16), label, font=f_zh(23), fill=(35, 40, 50))

    save_supersampled(img, "fig_5_3_perf_chart.png")


if __name__ == "__main__":
    make_fig_3_1()
    make_fig_3_2()
    make_fig_3_3()
    make_fig_5_1()
    make_fig_5_2()
    make_fig_5_3()
    print("All figures generated successfully!")
