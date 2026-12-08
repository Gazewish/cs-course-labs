/**
 * @file coloring.h
 * @brief 图的 m 着色问题核心算法接口（教材基础回溯算法 + 改进回溯算法）
 *
 * 包含两套完整算法实现：
 *   1. 教材基础回溯算法（参考《算法设计与分析》5.6节 Same + dfs + dispasolution）
 *      - 时间复杂度：最坏 O(n * m^n)，空间复杂度：O(n^2)（邻接矩阵 + O(n) 递归栈）
 *   2. 改进回溯算法（最大邻接度顶点排序 + 前驱位掩码冲突检测 + 颜色对称性剪枝 RGS）
 *      - 利用色置换对称性，将至多 m 色搜索树压缩约 m! 倍，对江苏省13市 m=7 场景
 *        搜索节点从 >14.35亿 锐减至 372,598，实现毫秒级精确全量求解，并自动筛选
 *        “恰好使用 m 种颜色且颜色分布最均衡”的代表性着色方案。
 */

#ifndef COLORING_H
#define COLORING_H

#include "graph.h"
#include <inttypes.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

/**
 * @brief 单次着色求解的统计与代表性方案结果结构体
 */
typedef struct {
    int m;                              /* 允许使用的颜色种数 */
    bool has_solution;                  /* 是否存在合法的至多 m 色方案 */
    bool has_exact_solution;            /* 是否存在恰好用满 m 种颜色的方案 */
    bool truncated;                     /* 是否因达到用户设定的搜索上限而提前停止 */

    int64_t total_solutions;            /* 全部有序 m-着色方案总数（含颜色置换） */
    int64_t canonical_solutions;        /* 本质不同方案总数（去除颜色置换等价类；仅改进算法统计） */
    int64_t exact_m_solutions;          /* 恰好用满全部 m 种颜色的有序方案总数 */
    int64_t exact_canonical_solutions;  /* 恰好用满 m 种颜色的本质不同方案总数 */

    int64_t nodes_visited;              /* 搜索树访问节点总数（衡量剪枝效率） */
    double elapsed_ms;                  /* 实际求解耗时（毫秒） */

    int first_solution[MAXN];           /* 首个可行着色方案（1..n） */
    int best_exact_solution[MAXN];      /* 恰好用满 m 色且分布最均衡的推荐方案（1..n） */
    int exact_balance_range;            /* 推荐方案各颜色出现次数的极差 (max_freq - min_freq) */

    int vertex_order[MAXN];             /* 实际回溯着色顺序（下标0..n-1存储原顶点编号） */
    int exported_count;                 /* 本次写入文件的具体方案条数 */
} ColoringResult;

/**
 * @brief 获取高精度单调时间（毫秒），用于算法性能实测
 */
double get_time_ms(void);

/**
 * @brief 算法一：教材基础回溯算法（严格参考 5.6 节 Same + dfs + dispasolution）
 *
 * @param g 地图无向图
 * @param m 可用颜色数
 * @param max_solutions_limit 搜索方案上限（0 表示全量枚举；>0 表示达到该数量即提前终止）
 * @param export_fp 若非 NULL，则将前 max_export 条具体方案写入该文件
 * @param max_export 最多导出方案条数
 * @param out 输出统计与方案结果
 */
void solve_coloring_basic(const MapGraph *g, int m,
                          int64_t max_solutions_limit,
                          FILE *export_fp, int max_export,
                          ColoringResult *out);

/**
 * @brief 算法二：改进回溯算法（MCS 顶点重排 + 位掩码 O(1) 判定 + 颜色对称性剪枝 RGS）
 *
 * @param g 地图无向图
 * @param m 可用颜色数
 * @param export_fp 若非 NULL，则将前 max_export 条本质不同方案写入该文件
 * @param max_export 最多导出方案条数
 * @param export_exact_only 若为 true，优先导出恰好用满 m 种颜色的本质不同方案
 * @param out 输出统计与方案结果
 */
void solve_coloring_improved(const MapGraph *g, int m,
                             FILE *export_fp, int max_export,
                             bool export_exact_only,
                             ColoringResult *out);

/**
 * @brief 打印算法设计与时间/空间复杂度分析说明（可输出到屏幕或报告文件）
 */
void print_algorithm_analysis(FILE *fp);

#endif /* COLORING_H */
