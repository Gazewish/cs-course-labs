/**
 * @file graph.c
 * @brief 图数据结构实现：文件解析、内置江苏省地图建模与着色合法性校验
 */

#include "graph.h"

#include <ctype.h>
#include <stdio.h>
#include <string.h>

void graph_init(MapGraph *g) {
    if (!g) {
        return;
    }
    memset(g, 0, sizeof(MapGraph));
}

bool graph_add_edge(MapGraph *g, int u, int v) {
    if (!g || u < 1 || u > g->n || v < 1 || v > g->n || u == v) {
        return false;
    }
    if (g->a[u][v] == 1) {
        return false; /* 避免重复计数 */
    }
    g->a[u][v] = 1;
    g->a[v][u] = 1;
    g->adj_mask[u] |= (1u << v);
    g->adj_mask[v] |= (1u << u);
    g->degree[u]++;
    g->degree[v]++;
    g->k++;
    return true;
}

/**
 * @brief 内部辅助函数：跳过空行、UTF-8 BOM 及 '#' 注释行，读取下一条有效数据行
 */
static bool read_next_data_line(FILE *fp, char *buf, size_t buf_size) {
    while (fgets(buf, (int)buf_size, fp) != NULL) {
        char *p = buf;
        /* 兼容含 UTF-8 BOM 的文本文件 */
        if ((unsigned char)p[0] == 0xEF &&
            (unsigned char)p[1] == 0xBB &&
            (unsigned char)p[2] == 0xBF) {
            p += 3;
        }
        while (*p && isspace((unsigned char)*p)) {
            p++;
        }
        if (*p == '\0' || *p == '#') {
            continue;
        }
        if (p != buf) {
            memmove(buf, p, strlen(p) + 1);
        }
        return true;
    }
    return false;
}

bool graph_load_from_file(MapGraph *g, const char *filepath) {
    FILE *fp = NULL;
    char line[256];
    int n = 0, expected_k = 0;

    if (!g || !filepath) {
        return false;
    }

    fp = fopen(filepath, "r");
    if (!fp) {
        return false;
    }

    graph_init(g);

    /* 1. 读取顶点数 n 和边数 k */
    if (!read_next_data_line(fp, line, sizeof(line)) ||
        sscanf(line, "%d %d", &n, &expected_k) != 2) {
        fclose(fp);
        return false;
    }
    if (n < 1 || n >= MAXN || expected_k < 0) {
        fclose(fp);
        return false;
    }
    g->n = n;

    /* 2. 读取 n 个顶点的编号与名称 */
    for (int i = 1; i <= n; i++) {
        int id = 0;
        char name[MAX_NAME_LEN] = {0};
        if (!read_next_data_line(fp, line, sizeof(line)) ||
            sscanf(line, "%d %63s", &id, name) != 2) {
            fclose(fp);
            return false;
        }
        if (id < 1 || id > n) {
            fclose(fp);
            return false;
        }
        strncpy(g->names[id], name, MAX_NAME_LEN - 1);
        g->names[id][MAX_NAME_LEN - 1] = '\0';
    }

    /* 为未显式命名的顶点补充默认名称，增强鲁棒性 */
    for (int i = 1; i <= n; i++) {
        if (g->names[i][0] == '\0') {
            snprintf(g->names[i], MAX_NAME_LEN, "顶点%d", i);
        }
    }

    /* 3. 读取 k 条无向边 */
    for (int i = 0; i < expected_k; i++) {
        int u = 0, v = 0;
        if (!read_next_data_line(fp, line, sizeof(line)) ||
            sscanf(line, "%d %d", &u, &v) != 2) {
            fclose(fp);
            return false;
        }
        if (u < 1 || u > n || v < 1 || v > n || u == v) {
            fclose(fp);
            return false;
        }
        graph_add_edge(g, u, v);
    }

    snprintf(g->source_desc, sizeof(g->source_desc), "文件加载: %s", filepath);
    fclose(fp);
    return true;
}

void graph_load_default_jiangsu(MapGraph *g) {
    static const char *default_names[14] = {
        "",
        "徐州市", "连云港市", "宿迁市", "淮安市", "盐城市",
        "扬州市", "泰州市",   "南通市", "南京市", "镇江市",
        "常州市", "无锡市",   "苏州市"
    };
    static const int default_edges[][2] = {
        {1, 2}, {1, 3},
        {2, 3}, {2, 4}, {2, 5},
        {3, 4},
        {4, 5}, {4, 6},
        {5, 6}, {5, 7}, {5, 8},
        {6, 7}, {6, 9}, {6, 10},
        {7, 8}, {7, 10}, {7, 11}, {7, 12}, {7, 13},
        {8, 13},
        {9, 10}, {9, 11},
        {10, 11},
        {11, 12},
        {12, 13}
    };
    const int edge_count = (int)(sizeof(default_edges) / sizeof(default_edges[0]));

    graph_init(g);
    g->n = 13;
    for (int i = 1; i <= 13; i++) {
        strncpy(g->names[i], default_names[i], MAX_NAME_LEN - 1);
    }
    for (int i = 0; i < edge_count; i++) {
        graph_add_edge(g, default_edges[i][0], default_edges[i][1]);
    }
    snprintf(g->source_desc, sizeof(g->source_desc),
             "内置默认数据（江苏省13市25条公共边界）");
}

bool graph_verify_coloring(const MapGraph *g, const int x[], int m,
                           int *conflict_u, int *conflict_v) {
    if (!g || !x || m < 1) {
        return false;
    }
    for (int i = 1; i <= g->n; i++) {
        if (x[i] < 1 || x[i] > m) {
            if (conflict_u) *conflict_u = i;
            if (conflict_v) *conflict_v = 0;
            return false;
        }
    }
    for (int u = 1; u <= g->n; u++) {
        for (int v = u + 1; v <= g->n; v++) {
            if (g->a[u][v] == 1 && x[u] == x[v]) {
                if (conflict_u) *conflict_u = u;
                if (conflict_v) *conflict_v = v;
                return false;
            }
        }
    }
    return true;
}

int graph_count_used_colors(const MapGraph *g, const int x[], int m, int color_freq[]) {
    int local_freq[MAX_COLORS + 1];
    int used = 0;
    int limit = (m <= MAX_COLORS) ? m : MAX_COLORS;

    memset(local_freq, 0, sizeof(local_freq));
    for (int i = 1; i <= g->n; i++) {
        if (x[i] >= 1 && x[i] <= limit) {
            local_freq[x[i]]++;
        }
    }
    for (int c = 1; c <= limit; c++) {
        if (local_freq[c] > 0) {
            used++;
        }
        if (color_freq) {
            color_freq[c] = local_freq[c];
        }
    }
    return used;
}
