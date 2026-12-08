/**
 * @file io_util.c
 * @brief 控制台美化输出、安全交互输入与地图可视化输出实现
 */

#include "io_util.h"

#include <ctype.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
#include <direct.h>
#include <windows.h>
#ifndef ENABLE_VIRTUAL_TERMINAL_PROCESSING
#define ENABLE_VIRTUAL_TERMINAL_PROCESSING 0x0004
#endif
#else
#include <sys/stat.h>
#include <sys/types.h>
#endif

bool console_init_utf8(void) {
#ifdef _WIN32
    SetConsoleOutputCP(65001);
    SetConsoleCP(65001);
    HANDLE hOut = GetStdHandle(STD_OUTPUT_HANDLE);
    if (hOut != INVALID_HANDLE_VALUE) {
        DWORD mode = 0;
        if (GetConsoleMode(hOut, &mode)) {
            if (SetConsoleMode(hOut, mode | ENABLE_VIRTUAL_TERMINAL_PROCESSING)) {
                return true;
            }
        }
    }
    return false;
#else
    return true;
#endif
}

void ensure_dir_exists(const char *dirpath) {
    if (!dirpath || dirpath[0] == '\0') {
        return;
    }
#ifdef _WIN32
    _mkdir(dirpath);
#else
    mkdir(dirpath, 0755);
#endif
}

const char *get_color_name(int c) {
    static const char *names[] = {
        "未着色",
        "红色", "橙色", "黄色", "绿色", "青色", "蓝色", "紫色",
        "粉色", "棕色", "灰色", "金色", "银色", "靛色", "墨绿", "玫红", "藏青"
    };
    if (c < 0 || c > MAX_COLORS) {
        return "未知色";
    }
    return names[c];
}

const char *get_color_ansi(int c) {
    switch (c) {
        case 1: return "\033[1;31m";        /* 亮红 */
        case 2: return "\033[38;5;208m";    /* 橙色 */
        case 3: return "\033[1;33m";        /* 亮黄 */
        case 4: return "\033[1;32m";        /* 亮绿 */
        case 5: return "\033[1;36m";        /* 亮青 */
        case 6: return "\033[1;34m";        /* 亮蓝 */
        case 7: return "\033[1;35m";        /* 亮紫 */
        default: return "\033[1;37m";       /* 亮白 */
    }
}

const char *get_ansi_reset(void) {
    return "\033[0m";
}

int read_int_safe(const char *prompt, int min_val, int max_val) {
    char buf[128];
    while (1) {
        if (prompt) {
            printf("%s", prompt);
            fflush(stdout);
        }
        if (!fgets(buf, sizeof(buf), stdin)) {
            return min_val;
        }
        char *endptr = NULL;
        long val = strtol(buf, &endptr, 10);
        while (endptr && *endptr && isspace((unsigned char)*endptr)) {
            endptr++;
        }
        if (endptr != buf && (*endptr == '\0') && val >= min_val && val <= max_val) {
            return (int)val;
        }
        printf("  [输入提示] 请输入 %d 到 %d 之间的有效整数！\n", min_val, max_val);
    }
}

bool read_line_safe(const char *prompt, char *buf, size_t buf_size) {
    if (!buf || buf_size == 0) {
        return false;
    }
    if (prompt) {
        printf("%s", prompt);
        fflush(stdout);
    }
    if (!fgets(buf, (int)buf_size, stdin)) {
        return false;
    }
    size_t len = strlen(buf);
    while (len > 0 && (buf[len - 1] == '\n' || buf[len - 1] == '\r' ||
                       isspace((unsigned char)buf[len - 1]))) {
        buf[--len] = '\0';
    }
    return len > 0;
}

/**
 * @brief 计算 UTF-8 字符串在等宽终端中的显示列宽（ASCII 占 1 列，中文等多字节占 2 列）
 */
static int utf8_display_width(const char *s) {
    int width = 0;
    const unsigned char *p = (const unsigned char *)s;
    while (*p) {
        if (*p < 0x80) {
            width += 1;
            p += 1;
        } else if ((*p & 0xE0) == 0xC0) {
            width += 1;
            p += (p[1] ? 2 : 1);
        } else if ((*p & 0xF0) == 0xE0) {
            width += 2;
            p += (p[1] && p[2] ? 3 : 1);
        } else if ((*p & 0xF8) == 0xF0) {
            width += 2;
            p += (p[1] && p[2] && p[3] ? 4 : 1);
        } else {
            p += 1;
        }
    }
    return width;
}

/**
 * @brief 按显示列宽左对齐输出 UTF-8 字符串，补足右侧空格
 */
static void fprint_padded_utf8(FILE *fp, const char *s, int target_width) {
    fputs(s, fp);
    int pad = target_width - utf8_display_width(s);
    while (pad-- > 0) {
        fputc(' ', fp);
    }
}

void print_graph_info(const MapGraph *g, FILE *fp) {
    if (!g || !fp) {
        return;
    }
    fprintf(fp, "========================================================================\n");
    fprintf(fp, "                      地图无向图建模与邻接关系详情\n");
    fprintf(fp, "========================================================================\n");
    fprintf(fp, "数据来源: %s\n", g->source_desc);
    fprintf(fp, "顶点数 n = %d, 公共边界(无向边)数 k = %d\n\n", g->n, g->k);

    /* 1. 顶点编号、名称、度数及邻接城市列表 */
    fprintf(fp, "【1. 各顶点(地级市)邻接关系表】\n");
    fprintf(fp, "------------------------------------------------------------------------\n");
    for (int i = 1; i <= g->n; i++) {
        fprintf(fp, "  [%2d] ", i);
        fprint_padded_utf8(fp, g->names[i], 10);
        fprintf(fp, "(度=%d) -> 相邻: ", g->degree[i]);
        bool first = true;
        for (int j = 1; j <= g->n; j++) {
            if (g->a[i][j] == 1) {
                if (!first) fprintf(fp, "、");
                fprintf(fp, "%s(%d)", g->names[j], j);
                first = false;
            }
        }
        fprintf(fp, "\n");
    }

    /* 2. 邻接矩阵 */
    fprintf(fp, "\n【2. %d x %d 邻接矩阵 a[i][j]】\n", g->n, g->n);
    fprintf(fp, "     ");
    for (int j = 1; j <= g->n; j++) {
        fprintf(fp, "%2d ", j);
    }
    fprintf(fp, "\n     ");
    for (int j = 1; j <= g->n; j++) {
        fprintf(fp, "---");
    }
    fprintf(fp, "\n");
    for (int i = 1; i <= g->n; i++) {
        fprintf(fp, "%2d | ", i);
        for (int j = 1; j <= g->n; j++) {
            fprintf(fp, "%2d ", g->a[i][j]);
        }
        fprintf(fp, " | %s\n", g->names[i]);
    }

    /* 3. 若为13市江苏地图，说明色数下界 χ(G) = 4 的图论依据 */
    if (g->n == 13 && g->k == 25 && g->degree[7] == 7) {
        fprintf(fp, "\n【3. 图论性质说明】\n");
        fprintf(fp, "  * 泰州市(7) 邻接 7 个城市：盐城(5)-扬州(6)-镇江(10)-常州(11)-无锡(12)-苏州(13)-南通(8)\n");
        fprintf(fp, "  * 上述 7 个相邻城市依次接壤构成奇圈 C7，与泰州共同构成奇轮子图 W7。\n");
        fprintf(fp, "  * 奇圈 C7 至少需要 3 色，中心泰州不能与圈上任一城市同色，故严格证明色数 χ(G) = 4。\n");
        fprintf(fp, "  * 因此 3 色必然无解，4、5、6、7 色均有可行着色方案。\n");
    }
    fprintf(fp, "========================================================================\n\n");
}

void print_coloring_table(const MapGraph *g, const int x[], int m,
                          const char *title, FILE *fp, bool use_ansi) {
    if (!g || !x || !fp) {
        return;
    }
    int freq[MAX_COLORS + 1];
    int used = graph_count_used_colors(g, x, m, freq);
    int cu = 0, cv = 0;
    bool ok = graph_verify_coloring(g, x, m, &cu, &cv);

    fprintf(fp, "------------------------------------------------------------------------\n");
    fprintf(fp, "  %s\n", title ? title : "具体着色方案");
    fprintf(fp, "------------------------------------------------------------------------\n");

    for (int i = 1; i <= g->n; i++) {
        fprintf(fp, "  [%2d] ", i);
        fprint_padded_utf8(fp, g->names[i], 10);
        if (use_ansi) {
            fprintf(fp, ": %s颜色%d (%s)%s",
                    get_color_ansi(x[i]), x[i], get_color_name(x[i]), get_ansi_reset());
        } else {
            fprintf(fp, ": 颜色%d (%s)", x[i], get_color_name(x[i]));
        }
        if (i % 2 == 0 || i == g->n) {
            fprintf(fp, "\n");
        } else {
            fprintf(fp, "    |  ");
        }
    }

    fprintf(fp, "  解向量 x[1..%d] = (", g->n);
    for (int i = 1; i <= g->n; i++) {
        fprintf(fp, "%d%s", x[i], (i < g->n) ? ", " : "");
    }
    fprintf(fp, ")\n");

    fprintf(fp, "  实际使用颜色数: %d / %d  [分布: ", used, m);
    bool first = true;
    for (int c = 1; c <= m && c <= MAX_COLORS; c++) {
        if (freq[c] > 0) {
            if (!first) fprintf(fp, ", ");
            fprintf(fp, "%s:%d市", get_color_name(c), freq[c]);
            first = false;
        }
    }
    fprintf(fp, "]\n");

    if (ok) {
        fprintf(fp, "  边界校验结果  : [通过] 全部 %d 条市际公共边界相邻异色，零冲突！\n", g->k);
    } else {
        fprintf(fp, "  边界校验结果  : [失败] 检测到冲突 (%d, %d)！\n", cu, cv);
    }
    fprintf(fp, "------------------------------------------------------------------------\n");
}

/**
 * @brief 内部辅助：按需着色打印单个城市简标
 */
static void print_city_badge(const MapGraph *g, const int x[], int id,
                             FILE *fp, bool use_ansi) {
    if (use_ansi) {
        fprintf(fp, "%s[%s:%s]%s",
                get_color_ansi(x[id]), g->names[id], get_color_name(x[id]), get_ansi_reset());
    } else {
        fprintf(fp, "[%s:%s]", g->names[id], get_color_name(x[id]));
    }
}

void print_jiangsu_ascii_map(const MapGraph *g, const int x[],
                             FILE *fp, bool use_ansi) {
    if (!g || !x || !fp || g->n != 13) {
        return;
    }
    fprintf(fp, "  【江苏省13市地理方位着色示意简图（北 -> 南）】\n");
    fprintf(fp, "    苏北: ");
    print_city_badge(g, x, 1, fp, use_ansi); fprintf(fp, " -- ");
    print_city_badge(g, x, 2, fp, use_ansi); fprintf(fp, "\n");
    fprintf(fp, "               \\     /   |    \\\n");
    fprintf(fp, "            ");
    print_city_badge(g, x, 3, fp, use_ansi); fprintf(fp, " -- ");
    print_city_badge(g, x, 4, fp, use_ansi); fprintf(fp, " -- ");
    print_city_badge(g, x, 5, fp, use_ansi); fprintf(fp, "\n");
    fprintf(fp, "                         |   /  |   \\\n");
    fprintf(fp, "    苏中:             ");
    print_city_badge(g, x, 6, fp, use_ansi); fprintf(fp, " -- ");
    print_city_badge(g, x, 7, fp, use_ansi); fprintf(fp, " -- ");
    print_city_badge(g, x, 8, fp, use_ansi); fprintf(fp, "\n");
    fprintf(fp, "                      /  |   /  |  \\  \\   |\n");
    fprintf(fp, "    ======== 长 江 ======/===|==/===|===\\==\\==|========\n");
    fprintf(fp, "    苏南: ");
    print_city_badge(g, x, 9, fp, use_ansi); fprintf(fp, " - ");
    print_city_badge(g, x, 10, fp, use_ansi); fprintf(fp, " - ");
    print_city_badge(g, x, 11, fp, use_ansi); fprintf(fp, " - ");
    print_city_badge(g, x, 12, fp, use_ansi); fprintf(fp, " - ");
    print_city_badge(g, x, 13, fp, use_ansi); fprintf(fp, "\n\n");
}
