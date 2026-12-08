/**
 * @file graph.h
 * @brief 图数据结构定义与地图建模接口（江苏省13市地图着色问题）
 *
 * 参考教材《算法设计与分析》第5章 5.6节“求解图的 m 着色问题”：
 *   - 保留教材风格的邻接矩阵 a[MAXN][MAXN]（1-based 索引）
 *   - 增设位掩码邻接表示 adj_mask[MAXN] 与度数数组 degree[MAXN]，
 *     为改进回溯算法的顶点重排和 O(1) 位运算冲突判定提供支持。
 */

#ifndef GRAPH_H
#define GRAPH_H

#include <stdbool.h>

#define MAXN 20          /* 图的最多顶点个数（与教材一致，兼容13市及自定义图） */
#define MAX_NAME_LEN 64  /* 城市/顶点名称最大字节长度 */
#define MAX_COLORS 16    /* 支持的最大颜色数 */

/**
 * @brief 地图无向图结构体
 */
typedef struct {
    int n;                              /* 顶点数（江苏省为13个地级市） */
    int k;                              /* 无向边数（江苏省为25条市际公共边界） */
    int a[MAXN][MAXN];                  /* 邻接矩阵：a[u][v]==1 表示城市u与v相邻 */
    unsigned int adj_mask[MAXN];        /* 位掩码邻接表：第v位为1表示与v相邻 */
    int degree[MAXN];                   /* 各顶点的度（相邻城市数量） */
    char names[MAXN][MAX_NAME_LEN];     /* 各顶点对应的城市名称（下标1..n） */
    char source_desc[256];              /* 图数据来源路径或说明 */
} MapGraph;

/**
 * @brief 初始化空图
 */
void graph_init(MapGraph *g);

/**
 * @brief 添加一条无向边 (u, v)，自动忽略自环和重复边
 * @return 成功新增边返回 true，非法或重复返回 false
 */
bool graph_add_edge(MapGraph *g, int u, int v);

/**
 * @brief 从文本文件加载图数据（支持 '#' 注释行与空行）
 * @param g 目标图结构体
 * @param filepath 数据文件路径（如 data/jiangsu_map.txt）
 * @return 加载成功返回 true，失败返回 false
 */
bool graph_load_from_file(MapGraph *g, const char *filepath);

/**
 * @brief 加载内置默认的江苏省13市25边地理邻接图（用于文件缺失时的鲁棒兜底）
 */
void graph_load_default_jiangsu(MapGraph *g);

/**
 * @brief 独立校验着色方案的合法性
 *
 * 检查内容：
 *   1. 每个顶点的颜色编号都在 [1, m] 合法范围内；
 *   2. 对图中所有边 (u, v)，均满足 x[u] != x[v]。
 *
 * @param g 图结构体
 * @param x 着色解向量（下标1..n）
 * @param m 允许的最大颜色数
 * @param conflict_u 若存在冲突，输出冲突边端点u（可传NULL）
 * @param conflict_v 若存在冲突，输出冲突边端点v（可传NULL）
 * @return 合法返回 true，存在冲突或越界返回 false
 */
bool graph_verify_coloring(const MapGraph *g, const int x[], int m,
                           int *conflict_u, int *conflict_v);

/**
 * @brief 统计着色方案实际使用的不同颜色数量及各颜色出现频次
 * @param g 图结构体
 * @param x 着色解向量（下标1..n）
 * @param m 可用颜色上限
 * @param color_freq 若非NULL，写入各颜色(1..m)的使用次数（长度至少 MAX_COLORS+1）
 * @return 实际使用的不同颜色种类数
 */
int graph_count_used_colors(const MapGraph *g, const int x[], int m, int color_freq[]);

#endif /* GRAPH_H */
