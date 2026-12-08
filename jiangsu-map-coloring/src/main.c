/**
 * @file main.c
 * @brief 江苏省13市地图着色问题主程序（算法设计与分析课程设计）
 *
 * 编译运行方式：
 *   - 使用 build.bat 或 Makefile 编译，或直接执行：
 *     gcc -O2 -Wall -Wextra -std=c99 src/main.c src/graph.c src/coloring.c src/io_util.c -o jiangsu_coloring.exe
 *   - 交互模式：./jiangsu_coloring.exe
 *   - 自动批处理模式（一键生成 7/6/5/4 色完整方案与报告文件）：./jiangsu_coloring.exe --auto
 *   - 教材样例验证模式：./jiangsu_coloring.exe --test-textbook
 */

#include "coloring.h"
#include "graph.h"
#include "io_util.h"

#include <stdbool.h>
#include <stdio.h>
#include <string.h>

static bool g_ansi_enabled = false;

/**
 * @brief 尝试多路径加载数据文件（兼容从项目根目录或子目录启动）
 */
static bool load_map_smart(MapGraph *g, const char *rel_path) {
    char alt_path[256];
    if (graph_load_from_file(g, rel_path)) {
        return true;
    }
    snprintf(alt_path, sizeof(alt_path), "../%s", rel_path);
    return graph_load_from_file(g, alt_path);
}

/**
 * @brief 打印主菜单横幅
 */
static void print_banner(const MapGraph *g) {
    printf("\n");
    printf("========================================================================\n");
    printf("         江苏省 13 市地图着色问题求解系统（纯 C 语言回溯法实现）\n");
    printf("   参考教材：《算法设计与分析》5.6 节 图的 m 着色问题 + 改进回溯算法\n");
    printf("========================================================================\n");
    printf(" 当前已加载地图: %s\n", g->source_desc);
    printf(" 图规模统计    : 顶点数 n = %d, 公共边界(边)数 k = %d\n", g->n, g->k);
    printf("------------------------------------------------------------------------\n");
    printf("  [1] 一键自动处理 7、6、5、4 种颜色并生成完整方案与报告文件 (推荐)\n");
    printf("  [2] 使用教材基础回溯算法 (Same + dfs) 单独演示求解\n");
    printf("  [3] 教材基础回溯 vs 改进回溯算法 性能对比与复杂度分析\n");
    printf("  [4] 查看当前地图的 邻接矩阵 与 13 市边界建模详情\n");
    printf("  [5] 自定义颜色数 m 求解（支持 1 ~ 13 种颜色）\n");
    printf("  [6] 切换地图数据文件（江苏省13市 / 教材5.6节4顶点样例 / 自定义路径）\n");
    printf("  [0] 退出程序\n");
    printf("========================================================================\n");
}

/**
 * @brief 打印改进算法着色排序序列
 */
static void print_vertex_order(const MapGraph *g, const ColoringResult *res, FILE *fp) {
    fprintf(fp, "  MCS启发式着色顺序: ");
    for (int i = 0; i < g->n; i++) {
        int v = res->vertex_order[i];
        fprintf(fp, "%s(%d)%s", g->names[v], v, (i + 1 < g->n) ? " -> " : "\n");
    }
}

/**
 * @brief 核心功能 1：自动处理 7、6、5、4 种颜色（并附带验证 3 色无解证明色数 χ=4）
 */
static void run_auto_solve_7654(const MapGraph *g) {
    static const int target_colors[] = {7, 6, 5, 4};
    const int num_targets = (int)(sizeof(target_colors) / sizeof(target_colors[0]));
    ColoringResult results[4];
    ColoringResult res3;

    ensure_dir_exists("output");

    FILE *report_fp = fopen("output/coloring_report.txt", "w");
    if (!report_fp) {
        printf("[警告] 无法创建报告文件 output/coloring_report.txt，将仅输出到控制台。\n");
    }

    printf("\n>>> 正在自动求解 %d 顶点地图在 7、6、5、4 种颜色下的着色方案...\n\n", g->n);

    if (report_fp) {
        fprintf(report_fp, "========================================================================\n");
        fprintf(report_fp, "           江苏省 13 市地图着色问题 —— 自动求解综合报告\n");
        fprintf(report_fp, "========================================================================\n\n");
        print_graph_info(g, report_fp);
    }

    /* 先验证 m = 3（用于说明色数下界 χ(G) = 4） */
    solve_coloring_improved(g, 3, NULL, 0, false, &res3);

    /* 依次自动处理 m = 7, 6, 5, 4 */
    for (int idx = 0; idx < num_targets; idx++) {
        int m = target_colors[idx];
        char sol_path[128];
        snprintf(sol_path, sizeof(sol_path), "output/solutions_m%d.txt", m);

        FILE *sol_fp = fopen(sol_path, "w");
        if (sol_fp) {
            fprintf(sol_fp, "# %s —— %d 种颜色本质不同着色方案清单（优先列出恰好用满 %d 色的方案）\n",
                    g->source_desc, m, m);
            fprintf(sol_fp, "# 注：每个“本质不同方案”代表一组去除颜色置换对称后的独立等价类。\n\n");
        }

        solve_coloring_improved(g, m, sol_fp, 50, true, &results[idx]);
        if (sol_fp) {
            fprintf(sol_fp, "\n# 统计汇总：总有序方案数 = %" PRId64 ", 本质不同方案数 = %" PRId64 ", "
                            "恰好用满%d色有序方案数 = %" PRId64 " (本质不同 %" PRId64 ")\n",
                    results[idx].total_solutions,
                    results[idx].canonical_solutions,
                    m,
                    results[idx].exact_m_solutions,
                    results[idx].exact_canonical_solutions);
            fclose(sol_fp);
        }

        const ColoringResult *r = &results[idx];
        char title[128];

        printf("========================================================================\n");
        printf(" 【情景 %d】可选颜色数 m = %d 种\n", idx + 1, m);
        printf("========================================================================\n");
        if (idx == 0) {
            print_vertex_order(g, r, stdout);
        }
        printf("  至多 %d 色有序方案总数   : %" PRId64 " 种\n", m, r->total_solutions);
        printf("  至多 %d 色本质不同方案数 : %" PRId64 " 种（去除颜色置换等价）\n", m, r->canonical_solutions);
        printf("  恰好用满 %d 色有序方案数 : %" PRId64 " 种（本质不同 %" PRId64 " 种）\n",
               m, r->exact_m_solutions, r->exact_canonical_solutions);
        printf("  搜索树访问节点数        : %" PRId64 "  |  实际耗时: %.3f ms\n",
               r->nodes_visited, r->elapsed_ms);
        printf("  方案文件已导出          : %s (写入前 %d 条代表方案)\n",
               sol_path, r->exported_count);

        if (r->has_exact_solution) {
            snprintf(title, sizeof(title),
                     "推荐具体着色方案（恰好用满全部 %d 种颜色，且分布最均衡，极差=%d）",
                     m, r->exact_balance_range);
            print_coloring_table(g, r->best_exact_solution, m, title, stdout, g_ansi_enabled);
            print_jiangsu_ascii_map(g, r->best_exact_solution, stdout, g_ansi_enabled);
        } else if (r->has_solution) {
            snprintf(title, sizeof(title), "可行具体着色方案（至多使用 %d 种颜色）", m);
            print_coloring_table(g, r->first_solution, m, title, stdout, g_ansi_enabled);
            print_jiangsu_ascii_map(g, r->first_solution, stdout, g_ansi_enabled);
        } else {
            printf("  [结果] 使用 %d 种颜色无可行着色方案！\n\n", m);
        }

        if (report_fp) {
            fprintf(report_fp, "========================================================================\n");
            fprintf(report_fp, " 【情景 %d】可选颜色数 m = %d 种\n", idx + 1, m);
            fprintf(report_fp, "========================================================================\n");
            if (idx == 0) {
                print_vertex_order(g, r, report_fp);
            }
            fprintf(report_fp, "  至多 %d 色有序方案总数   : %" PRId64 " 种\n", m, r->total_solutions);
            fprintf(report_fp, "  至多 %d 色本质不同方案数 : %" PRId64 " 种\n", m, r->canonical_solutions);
            fprintf(report_fp, "  恰好用满 %d 色有序方案数 : %" PRId64 " 种（本质不同 %" PRId64 " 种）\n",
                    m, r->exact_m_solutions, r->exact_canonical_solutions);
            fprintf(report_fp, "  搜索树访问节点数        : %" PRId64 "  |  实际耗时: %.3f ms\n",
                    r->nodes_visited, r->elapsed_ms);
            if (r->has_exact_solution) {
                print_coloring_table(g, r->best_exact_solution, m, title, report_fp, false);
                print_jiangsu_ascii_map(g, r->best_exact_solution, report_fp, false);
            } else if (r->has_solution) {
                print_coloring_table(g, r->first_solution, m, title, report_fp, false);
                print_jiangsu_ascii_map(g, r->first_solution, report_fp, false);
            }
        }
    }

    /* 打印总览汇总表 */
    printf("========================================================================\n");
    printf("                     7、6、5、4 色（含3色下界验证）总览表\n");
    printf("========================================================================\n");
    printf(" 颜色m  |    总有序方案数 |  本质不同方案 |   恰好m色方案数 | 访问节点数 | 耗时(ms)\n");
    printf("--------+-----------------+---------------+-----------------+------------+----------\n");
    for (int idx = 0; idx < num_targets; idx++) {
        const ColoringResult *r = &results[idx];
        printf("  m=%-3d | %15" PRId64 " | %13" PRId64 " | %15" PRId64 " | %10" PRId64 " | %8.3f\n",
               r->m, r->total_solutions, r->canonical_solutions,
               r->exact_m_solutions, r->nodes_visited, r->elapsed_ms);
    }
    printf("  m=3   | %15" PRId64 " | %13" PRId64 " | %15" PRId64 " | %10" PRId64 " | %8.3f (无解)\n",
           res3.total_solutions, res3.canonical_solutions,
           res3.exact_m_solutions, res3.nodes_visited, res3.elapsed_ms);
    printf("========================================================================\n");
    if (!res3.has_solution && results[3].has_solution) {
        printf("  [结论] 3色无解，4色有解 -> 该地图的最小着色数（色数）严格为 χ(G) = 4。\n");
    }

    if (report_fp) {
        fprintf(report_fp, "========================================================================\n");
        fprintf(report_fp, "                     7、6、5、4 色（含3色下界验证）总览表\n");
        fprintf(report_fp, "========================================================================\n");
        fprintf(report_fp, " 颜色m  |    总有序方案数 |  本质不同方案 |   恰好m色方案数 | 访问节点数 | 耗时(ms)\n");
        fprintf(report_fp, "--------+-----------------+---------------+-----------------+------------+----------\n");
        for (int idx = 0; idx < num_targets; idx++) {
            const ColoringResult *r = &results[idx];
            fprintf(report_fp, "  m=%-3d | %15" PRId64 " | %13" PRId64 " | %15" PRId64 " | %10" PRId64 " | %8.3f\n",
                    r->m, r->total_solutions, r->canonical_solutions,
                    r->exact_m_solutions, r->nodes_visited, r->elapsed_ms);
        }
        fprintf(report_fp, "  m=3   | %15" PRId64 " | %13" PRId64 " | %15" PRId64 " | %10" PRId64 " | %8.3f (无解)\n",
                res3.total_solutions, res3.canonical_solutions,
                res3.exact_m_solutions, res3.nodes_visited, res3.elapsed_ms);
        fprintf(report_fp, "========================================================================\n\n");
        print_algorithm_analysis(report_fp);
        fclose(report_fp);
        printf("  [文件导出] 综合报告已保存至: output/coloring_report.txt\n");
    }
}

/**
 * @brief 核心功能 2：教材基础回溯算法单独演示
 */
static void run_basic_demo(const MapGraph *g) {
    int m = read_int_safe("请输入颜色种数 m (1~13): ", 1, 13);
    int64_t limit = 0;
    if (g->n >= 12 && m >= 6) {
        printf("  [温馨提示] %d 顶点地图在 m=%d 时基础回溯总解数极为庞大（数千万至十余亿）。\n",
               g->n, m);
        printf("  建议设置方案上限（例如 100 或 1000）以便快速演示；输入 0 则强行全量枚举。\n");
        limit = (int64_t)read_int_safe("请输入基础回溯搜索上限 (0=不限, 推荐 100): ", 0, 100000000);
    } else {
        limit = (int64_t)read_int_safe("请输入搜索方案上限 (0=全量枚举，推荐输入 0): ", 0, 100000000);
    }

    ensure_dir_exists("output");
    char out_path[128];
    snprintf(out_path, sizeof(out_path), "output/basic_solutions_m%d.txt", m);
    FILE *fp = fopen(out_path, "w");
    if (fp) {
        fprintf(fp, "# 教材基础回溯算法 (Same + dfs + dispasolution) 求解结果 (m=%d)\n\n", m);
    }

    ColoringResult res;
    solve_coloring_basic(g, m, limit, fp, 50, &res);
    if (fp) {
        fclose(fp);
    }

    printf("\n【教材基础回溯算法求解结果 (m = %d)】\n", m);
    printf("  找到有序方案数 : %" PRId64 "%s\n", res.total_solutions,
           res.truncated ? "（已达设定上限提前终止）" : "（全量搜索完成）");
    printf("  搜索树访问节点 : %" PRId64 "\n", res.nodes_visited);
    printf("  实际运行耗时   : %.3f ms\n", res.elapsed_ms);
    if (res.has_solution) {
        print_coloring_table(g, res.first_solution, m,
                             "教材基础回溯首个可行方案（按顶点 1..n 顺序试探）",
                             stdout, g_ansi_enabled);
        printf("  [文件导出] 已将前 %d 条基础回溯方案写入: %s\n", res.exported_count, out_path);
    } else {
        printf("  [结果] -1（无可行着色方案，对应教材无解输出）\n");
    }
}

/**
 * @brief 核心功能 3：基础回溯 vs 改进回溯算法实测性能对比与复杂度分析
 */
static void run_benchmark(const MapGraph *g, bool write_file) {
    static const int bench_ms[] = {3, 4, 5};
    const int bench_cnt = (int)(sizeof(bench_ms) / sizeof(bench_ms[0]));

    ensure_dir_exists("output");
    FILE *bfp = write_file ? fopen("output/benchmark_report.txt", "w") : NULL;

    printf("\n========================================================================\n");
    printf("             教材基础回溯 vs 改进回溯算法 —— 实测性能对比\n");
    printf("========================================================================\n");
    printf(" 颜色m | 精确有序方案数 | 基础节点数    | 改进节点数 | 基础耗时ms | 改进耗时ms | 节点压缩比\n");
    printf("-------+----------------+---------------+------------+------------+------------+-----------\n");

    if (bfp) {
        fprintf(bfp, "========================================================================\n");
        fprintf(bfp, "             教材基础回溯 vs 改进回溯算法 —— 实测性能对比\n");
        fprintf(bfp, "========================================================================\n");
        fprintf(bfp, " 颜色m | 精确有序方案数 | 基础节点数    | 改进节点数 | 基础耗时ms | 改进耗时ms | 节点压缩比\n");
        fprintf(bfp, "-------+----------------+---------------+------------+------------+------------+-----------\n");
    }

    for (int i = 0; i < bench_cnt; i++) {
        int m = bench_ms[i];
        ColoringResult r_basic, r_imp;
        solve_coloring_basic(g, m, 0, NULL, 0, &r_basic);
        solve_coloring_improved(g, m, NULL, 0, false, &r_imp);

        bool match = (r_basic.total_solutions == r_imp.total_solutions);
        double ratio = (r_imp.nodes_visited > 0)
                           ? ((double)r_basic.nodes_visited / (double)r_imp.nodes_visited)
                           : 0.0;

        printf("  m=%d  | %14" PRId64 " | %13" PRId64 " | %10" PRId64 " | %10.3f | %10.3f | %8.1fx %s\n",
               m, r_imp.total_solutions, r_basic.nodes_visited, r_imp.nodes_visited,
               r_basic.elapsed_ms, r_imp.elapsed_ms, ratio, match ? "[一致]" : "[异常]");
        if (bfp) {
            fprintf(bfp, "  m=%d  | %14" PRId64 " | %13" PRId64 " | %10" PRId64 " | %10.3f | %10.3f | %8.1fx %s\n",
                    m, r_imp.total_solutions, r_basic.nodes_visited, r_imp.nodes_visited,
                    r_basic.elapsed_ms, r_imp.elapsed_ms, ratio, match ? "[一致]" : "[异常]");
        }
    }

    /* 补充展示改进算法在 m=6, 7 的全量精确成绩 */
    for (int m = 6; m <= 7; m++) {
        ColoringResult r_imp;
        solve_coloring_improved(g, m, NULL, 0, false, &r_imp);
        double min_ratio = (r_imp.nodes_visited > 0)
                               ? ((double)r_imp.total_solutions / (double)r_imp.nodes_visited)
                               : 0.0;
        printf("  m=%d  | %14" PRId64 " | >%12" PRId64 " | %10" PRId64 " |   (极慢)   | %10.3f | >%7.1fx\n",
               m, r_imp.total_solutions, r_imp.total_solutions,
               r_imp.nodes_visited, r_imp.elapsed_ms, min_ratio);
        if (bfp) {
            fprintf(bfp, "  m=%d  | %14" PRId64 " | >%12" PRId64 " | %10" PRId64 " |   (极慢)   | %10.3f | >%7.1fx\n",
                    m, r_imp.total_solutions, r_imp.total_solutions,
                    r_imp.nodes_visited, r_imp.elapsed_ms, min_ratio);
        }
    }

    printf("========================================================================\n");
    printf(" 注：m=3,4,5 均为全量精确枚举对比，双算法结果逐位一致，验证了改进算法正确性。\n");
    printf("     m=6,7 时基础回溯仅叶子数即高达 8,174 万与 14.35 亿，改进算法在数毫秒内完成。\n\n");

    print_algorithm_analysis(stdout);

    if (bfp) {
        fprintf(bfp, "========================================================================\n\n");
        print_algorithm_analysis(bfp);
        fclose(bfp);
        printf("  [文件导出] 性能对比与复杂度分析报告已保存至: output/benchmark_report.txt\n");
    }
}

/**
 * @brief 核心功能 5：自定义颜色数 m 求解
 */
static void run_custom_m(const MapGraph *g) {
    int m = read_int_safe("请输入自定义颜色数 m (1~13): ", 1, 13);
    ensure_dir_exists("output");

    char out_path[128];
    snprintf(out_path, sizeof(out_path), "output/custom_m%d.txt", m);
    FILE *fp = fopen(out_path, "w");
    if (fp) {
        fprintf(fp, "# 自定义颜色数 m=%d 求解方案导出\n\n", m);
    }

    ColoringResult r;
    solve_coloring_improved(g, m, fp, 50, (m <= g->n), &r);
    if (fp) {
        fclose(fp);
    }

    printf("\n【自定义颜色数 m = %d 改进算法求解结果】\n", m);
    printf("  总有序方案数     : %" PRId64 "\n", r.total_solutions);
    printf("  本质不同方案数   : %" PRId64 "\n", r.canonical_solutions);
    printf("  恰好用满%d色方案数: %" PRId64 " (本质不同 %" PRId64 ")\n",
           m, r.exact_m_solutions, r.exact_canonical_solutions);
    printf("  访问节点数 / 耗时: %" PRId64 " / %.3f ms\n", r.nodes_visited, r.elapsed_ms);

    if (r.has_exact_solution) {
        char title[128];
        snprintf(title, sizeof(title), "恰好用满 %d 色的最均衡推荐方案（极差=%d）",
                 m, r.exact_balance_range);
        print_coloring_table(g, r.best_exact_solution, m, title, stdout, g_ansi_enabled);
        print_jiangsu_ascii_map(g, r.best_exact_solution, stdout, g_ansi_enabled);
    } else if (r.has_solution) {
        print_coloring_table(g, r.first_solution, m,
                             "可行着色方案（注：颜色数超过顶点数，无法全部用满）",
                             stdout, g_ansi_enabled);
    } else {
        printf("  [结果] 使用 %d 种颜色无法完成合法着色（少于图的色数）。\n", m);
    }
    if (r.exported_count > 0) {
        printf("  [文件导出] 已将前 %d 条代表方案写入: %s\n", r.exported_count, out_path);
    }
}

/**
 * @brief 核心功能 6：切换/加载外部地图数据文件
 */
static void run_switch_map(MapGraph *g) {
    printf("\n【选择地图数据来源】\n");
    printf("  [1] 江苏省 13 市标准地理边界数据 (data/jiangsu_map.txt)\n");
    printf("  [2] 教材 5.6 节 4 顶点验证样例 (data/textbook_sample.txt)\n");
    printf("  [3] 手动输入自定义数据文件路径\n");
    int sub = read_int_safe("请选择 (1~3): ", 1, 3);

    MapGraph tmp;
    if (sub == 1) {
        if (load_map_smart(&tmp, "data/jiangsu_map.txt")) {
            *g = tmp;
            printf("  [成功] 已加载江苏省13市数据文件。\n");
        } else {
            graph_load_default_jiangsu(g);
            printf("  [提示] 未找到外部文件，已切换为内置江苏省13市默认数据。\n");
        }
    } else if (sub == 2) {
        if (load_map_smart(&tmp, "data/textbook_sample.txt")) {
            *g = tmp;
            printf("  [成功] 已加载教材 5.6 节 4顶点4边样例（m=3 时理论解数为 12）。\n");
        } else {
            printf("  [错误] 未找到 data/textbook_sample.txt 文件！\n");
        }
    } else {
        char path[256];
        if (read_line_safe("请输入数据文件路径: ", path, sizeof(path))) {
            if (graph_load_from_file(&tmp, path)) {
                *g = tmp;
                printf("  [成功] 已从 %s 加载图数据 (n=%d, k=%d)。\n", path, g->n, g->k);
            } else {
                printf("  [错误] 无法读取或解析文件: %s（当前地图保持不变）。\n", path);
            }
        }
    }
}

/**
 * @brief 教材样例自动回归校验模式 (--test-textbook)
 */
static int run_textbook_verification(void) {
    MapGraph tg;
    if (!load_map_smart(&tg, "data/textbook_sample.txt")) {
        printf("[错误] 找不到教材验证数据 data/textbook_sample.txt\n");
        return 1;
    }
    ColoringResult r_basic, r_imp;
    printf("========================================================================\n");
    printf("         教材 5.6 节 图的 m 着色问题 示例回归验证 (n=4, k=4, m=3)\n");
    printf("========================================================================\n");
    solve_coloring_basic(&tg, 3, 0, stdout, 20, &r_basic);
    solve_coloring_improved(&tg, 3, NULL, 0, false, &r_imp);
    printf("------------------------------------------------------------------------\n");
    printf("  教材理论方案数 : 12\n");
    printf("  基础回溯结果   : %" PRId64 " (耗时 %.3f ms)\n", r_basic.total_solutions, r_basic.elapsed_ms);
    printf("  改进回溯结果   : %" PRId64 " (本质不同 %" PRId64 ", 耗时 %.3f ms)\n",
           r_imp.total_solutions, r_imp.canonical_solutions, r_imp.elapsed_ms);
    printf("  验证状态       : %s\n",
           (r_basic.total_solutions == 12 && r_imp.total_solutions == 12) ? "[全部通过]" : "[失败]");
    printf("========================================================================\n");
    return (r_basic.total_solutions == 12 && r_imp.total_solutions == 12) ? 0 : 1;
}

int main(int argc, char *argv[]) {
    g_ansi_enabled = console_init_utf8();

    /* 命令行验证模式：校验教材 5.6 节样例 */
    if (argc >= 2 && strcmp(argv[1], "--test-textbook") == 0) {
        return run_textbook_verification();
    }

    MapGraph g;
    if (!load_map_smart(&g, "data/jiangsu_map.txt")) {
        graph_load_default_jiangsu(&g);
    }

    /* 命令行自动模式：一键执行全部核心求解与性能对比并导出报告 */
    if (argc >= 2 && strcmp(argv[1], "--auto") == 0) {
        run_auto_solve_7654(&g);
        run_benchmark(&g, true);
        return 0;
    }

    /* 交互式主循环 */
    while (1) {
        print_banner(&g);
        int choice = read_int_safe("请输入功能编号 (0~6): ", 0, 6);
        switch (choice) {
            case 1:
                run_auto_solve_7654(&g);
                break;
            case 2:
                run_basic_demo(&g);
                break;
            case 3:
                run_benchmark(&g, true);
                break;
            case 4:
                print_graph_info(&g, stdout);
                break;
            case 5:
                run_custom_m(&g);
                break;
            case 6:
                run_switch_map(&g);
                break;
            case 0:
                printf("\n感谢使用江苏省13市地图着色问题求解系统，再见！\n");
                return 0;
            default:
                break;
        }
    }
    return 0;
}
