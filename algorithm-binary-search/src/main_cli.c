#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#ifdef _WIN32
#include <windows.h>
#endif

#define MAXN 100005
#define MAX_VAL 1000000

/* ======================== 高精度计时工具 ======================== */
static double get_time_ms(void) {
#ifdef _WIN32
    static LARGE_INTEGER freq;
    static int inited = 0;
    LARGE_INTEGER counter;
    if (!inited) {
        QueryPerformanceFrequency(&freq);
        inited = 1;
    }
    QueryPerformanceCounter(&counter);
    return (double)counter.QuadPart * 1000.0 / (double)freq.QuadPart;
#else
    return (double)clock() * 1000.0 / (double)CLOCKS_PER_SEC;
#endif
}

/* ======================== 合法性校验模块 ======================== */
static int is_strictly_increasing(const int *arr, int n) {
    int i;
    if (n <= 0) {
        return 0;
    }
    for (i = 0; i < n; i++) {
        if (arr[i] <= 0 || arr[i] > MAX_VAL) {
            return 0;
        }
        if (i > 0 && arr[i] <= arr[i - 1]) {
            return 0;
        }
    }
    return 1;
}

/* ======================== 三种核心查找算法 ======================== */

/* 方案一：顺序查找（线性扫描，作为基准对照组） */
int linear_search_last_le(const int *arr, int n, int target) {
    int i;
    int ans = -1;
    for (i = 0; i < n; i++) {
        if (arr[i] <= target) {
            ans = arr[i];
        } else {
            break;
        }
    }
    return ans;
}

/* 方案二：递归式二分查找 */
static int binary_search_rec_helper(const int *arr, int low, int high, int target, int ans) {
    int mid;
    if (low > high) {
        return ans;
    }
    mid = low + (high - low) / 2;
    if (arr[mid] <= target) {
        return binary_search_rec_helper(arr, mid + 1, high, target, arr[mid]);
    } else {
        return binary_search_rec_helper(arr, low, mid - 1, target, ans);
    }
}

int binary_search_recursive(const int *arr, int n, int target) {
    if (n <= 0 || target < arr[0]) {
        return -1;
    }
    return binary_search_rec_helper(arr, 0, n - 1, target, -1);
}

/* 方案三（本文最终采用）：带边界剪枝的迭代式二分查找 */
int binary_search_iterative(const int *arr, int n, int target) {
    int low = 0;
    int high = n - 1;
    int ans = -1;

    if (n <= 0 || target < arr[0]) {
        return -1;
    }
    if (target >= arr[n - 1]) {
        return arr[n - 1];
    }

    while (low <= high) {
        int mid = low + (high - low) / 2;
        if (arr[mid] <= target) {
            ans = arr[mid];
            low = mid + 1;
        } else {
            high = mid - 1;
        }
    }
    return ans;
}

/* 带执行过程追踪的二分查找（用于样例分析与答辩演示） */
int binary_search_with_trace(const int *arr, int n, int target) {
    int low = 0;
    int high = n - 1;
    int ans = -1;
    int step = 0;

    printf("  查询 x = %d：\n", target);
    if (n <= 0 || target < arr[0]) {
        printf("    [边界剪枝] x=%d < arr[0]=%d，直接返回 -1\n", target, arr[0]);
        return -1;
    }
    if (target >= arr[n - 1]) {
        printf("    [边界剪枝] x=%d >= arr[%d]=%d，直接返回 %d\n", target, n - 1, arr[n - 1], arr[n - 1]);
        return arr[n - 1];
    }

    printf("    %-6s %-6s %-6s %-6s %-10s %-18s %-6s\n",
           "步数", "low", "high", "mid", "arr[mid]", "比较与区间更新", "ans");
    while (low <= high) {
        int mid = low + (high - low) / 2;
        step++;
        if (arr[mid] <= target) {
            ans = arr[mid];
            printf("    %-6d %-6d %-6d %-6d %-10d %-18s %-6d\n",
                   step, low, high, mid, arr[mid], "<=x, low=mid+1", ans);
            low = mid + 1;
        } else {
            printf("    %-6d %-6d %-6d %-6d %-10d %-18s %-6d\n",
                   step, low, high, mid, arr[mid], ">x, high=mid-1", ans);
            high = mid - 1;
        }
    }
    printf("    循环结束 (low=%d > high=%d)，最终结果：%d\n", low, high, ans);
    return ans;
}

/* ======================== 功能模块1：教材样例演示 ======================== */
static void demo_textbook_sample(void) {
    int arr[] = {1, 2, 3, 4, 6};
    int queries[] = {5, 1, 3};
    int n = 5;
    int m = 3;
    int i;

    printf("\n================ 1. 教材标准样例演示 ================\n");
    printf("输入序列长度 n = %d，询问次数 m = %d\n", n, m);
    printf("有序序列 arr[0..4] = { ");
    for (i = 0; i < n; i++) {
        printf("%d%s", arr[i], (i == n - 1) ? " }\n\n" : ", ");
    }

    for (i = 0; i < m; i++) {
        binary_search_with_trace(arr, n, queries[i]);
        printf("\n");
    }

    printf("汇总输出（与教材样例输出一致）：\n");
    for (i = 0; i < m; i++) {
        printf("%d\n", binary_search_iterative(arr, n, queries[i]));
    }
}

/* ======================== 功能模块2：自定义交互输入 ======================== */
static void clear_input_line(void) {
    int c;
    while ((c = getchar()) != '\n' && c != EOF) {
        /* 丢弃非法缓冲字符 */
    }
}

static void interactive_query_mode(void) {
    int n, m, i, x;
    int *arr = NULL;

    printf("\n================ 2. 自定义序列查询 ================\n");
    printf("请输入序列长度 n 和查询次数 m (1 <= n, m <= 100000)：");
    if (scanf("%d %d", &n, &m) != 2 || n < 1 || n > 100000 || m < 1 || m > 100000) {
        printf("[错误] n 或 m 输入非法，请检查范围 [1, 100000]。\n");
        clear_input_line();
        return;
    }

    arr = (int *)malloc((size_t)n * sizeof(int));
    if (arr == NULL) {
        printf("[错误] 内存分配失败。\n");
        return;
    }

    printf("请输入 %d 个单调递增的正整数（空格分隔）：\n", n);
    for (i = 0; i < n; i++) {
        if (scanf("%d", &arr[i]) != 1) {
            printf("[错误] 第 %d 个元素读取失败。\n", i + 1);
            clear_input_line();
            free(arr);
            return;
        }
    }

    if (!is_strictly_increasing(arr, n)) {
        printf("[错误] 输入序列不满足单调递增正整数要求（取值范围 1~1000000）。\n");
        free(arr);
        return;
    }

    printf("请输入 %d 个待查询的整数 x：\n", m);
    for (i = 0; i < m; i++) {
        printf("  第 %d 次查询 x = ", i + 1);
        if (scanf("%d", &x) != 1) {
            printf("[错误] 查询值读取失败。\n");
            clear_input_line();
            break;
        }
        printf("  -> 最后一个小于等于 %d 的元素为：%d\n", x, binary_search_iterative(arr, n, x));
    }

    free(arr);
}

/* ======================== 功能模块3：边界用例自动化验证 ======================== */
typedef struct {
    const char *case_id;
    const char *desc;
    int n;
    int arr[10];
    int x;
    int expected;
} BoundaryCase;

static void run_boundary_tests(void) {
    BoundaryCase cases[] = {
        {"T1", "教材样例-常规中间缺口", 5, {1, 2, 3, 4, 6}, 5, 4},
        {"T2", "教材样例-命中首元素", 5, {1, 2, 3, 4, 6}, 1, 1},
        {"T3", "教材样例-命中中间元素", 5, {1, 2, 3, 4, 6}, 3, 3},
        {"T4", "无解边界-小于最小值", 5, {2, 5, 8, 12, 20}, 1, -1},
        {"T5", "上界边界-等于最大值", 5, {2, 5, 8, 12, 20}, 20, 20},
        {"T6", "上界越界-大于最大值", 5, {2, 5, 8, 12, 20}, 99, 20},
        {"T7", "单元素序列-小于目标", 1, {10}, 5, -1},
        {"T8", "单元素序列-命中目标", 1, {10}, 10, 10},
        {"T9", "极值上限-10^6边界", 4, {1, 500000, 999999, 1000000}, 1000000, 1000000}
    };
    int total = (int)(sizeof(cases) / sizeof(cases[0]));
    int pass = 0;
    int i;

    printf("\n================ 3. 边界用例自动化测试 ================\n");
    printf("%-5s %-22s %-8s %-8s %-8s %-8s %-6s\n",
           "编号", "测试场景", "查询x", "预期值", "顺序法", "迭代二分", "结果");
    printf("------------------------------------------------------------------------\n");

    for (i = 0; i < total; i++) {
        int r_lin = linear_search_last_le(cases[i].arr, cases[i].n, cases[i].x);
        int r_rec = binary_search_recursive(cases[i].arr, cases[i].n, cases[i].x);
        int r_itr = binary_search_iterative(cases[i].arr, cases[i].n, cases[i].x);
        int ok = (r_lin == cases[i].expected && r_rec == cases[i].expected && r_itr == cases[i].expected);
        if (ok) {
            pass++;
        }
        printf("%-5s %-22s %-8d %-8d %-8d %-8d %-6s\n",
               cases[i].case_id, cases[i].desc, cases[i].x, cases[i].expected,
               r_lin, r_itr, ok ? "PASS" : "FAIL");
    }
    printf("------------------------------------------------------------------------\n");
    printf("边界测试汇总：通过 %d / %d 项。\n", pass, total);
}

/* ======================== 功能模块4：随机对拍与性能对比 ======================== */
static unsigned int rng_state = 20261129u;

static unsigned int fast_rand(void) {
    rng_state = rng_state * 1664525u + 1013904223u;
    return rng_state;
}

static void generate_test_data(int n, int m, int *arr, int *queries) {
    int i;
    int cur = 1;
    int max_step = (MAX_VAL - 10) / (n > 0 ? n : 1);
    if (max_step < 1) {
        max_step = 1;
    }
    if (max_step > 9) {
        max_step = 9;
    }

    for (i = 0; i < n; i++) {
        cur += 1 + (int)(fast_rand() % (unsigned int)max_step);
        if (cur > MAX_VAL) {
            cur = MAX_VAL - (n - 1 - i);
        }
        arr[i] = cur;
    }

    /* 混合生成：部分小于最小值、部分落在中间、部分大于最大值 */
    for (i = 0; i < m; i++) {
        unsigned int r = fast_rand() % 100u;
        if (r < 5u) {
            queries[i] = arr[0] - 1; /* 触发无解分支 */
        } else if (r < 10u) {
            queries[i] = arr[n - 1] + 5; /* 触发上界剪枝 */
        } else {
            int span = arr[n - 1] - arr[0] + 1;
            queries[i] = arr[0] + (int)(fast_rand() % (unsigned int)span);
        }
    }
}

static void run_benchmark(const char *csv_path) {
    int scales[] = {1000, 5000, 10000, 20000, 50000, 100000};
    int num_scales = (int)(sizeof(scales) / sizeof(scales[0]));
    int *arr = (int *)malloc(MAXN * sizeof(int));
    int *queries = (int *)malloc(MAXN * sizeof(int));
    FILE *fp = NULL;
    int s;

    if (arr == NULL || queries == NULL) {
        printf("[错误] 压测内存分配失败。\n");
        free(arr);
        free(queries);
        return;
    }

    if (csv_path != NULL) {
        fp = fopen(csv_path, "w");
        if (fp != NULL) {
            fprintf(fp, "n,m,linear_ms,recursive_ms,iterative_ms,speedup,matched\n");
        }
    }

    printf("\n================ 4. 随机对拍与三种算法性能对比 ================\n");
    printf("%-10s %-14s %-14s %-14s %-10s %-8s\n",
           "规模(n=m)", "顺序查找(ms)", "递归二分(ms)", "迭代二分(ms)", "加速比", "一致性");
    printf("--------------------------------------------------------------------------\n");

    for (s = 0; s < num_scales; s++) {
        int n = scales[s];
        int m = scales[s];
        int i;
        long long sum_lin = 0, sum_rec = 0, sum_itr = 0;
        double t0, t1;
        double ms_lin, ms_rec, ms_itr;
        int matched = 1;
        int repeat_bin = (n <= 10000) ? 50 : 10; /* 多次重复取均值降低计时抖动 */
        int r;

        rng_state = 20261129u + (unsigned int)s * 97u;
        generate_test_data(n, m, arr, queries);

        /* 1. 顺序查找计时 */
        t0 = get_time_ms();
        for (i = 0; i < m; i++) {
            sum_lin += linear_search_last_le(arr, n, queries[i]);
        }
        t1 = get_time_ms();
        ms_lin = t1 - t0;

        /* 2. 递归二分计时 */
        t0 = get_time_ms();
        for (r = 0; r < repeat_bin; r++) {
            sum_rec = 0;
            for (i = 0; i < m; i++) {
                sum_rec += binary_search_recursive(arr, n, queries[i]);
            }
        }
        t1 = get_time_ms();
        ms_rec = (t1 - t0) / (double)repeat_bin;

        /* 3. 迭代二分计时 */
        t0 = get_time_ms();
        for (r = 0; r < repeat_bin; r++) {
            sum_itr = 0;
            for (i = 0; i < m; i++) {
                sum_itr += binary_search_iterative(arr, n, queries[i]);
            }
        }
        t1 = get_time_ms();
        ms_itr = (t1 - t0) / (double)repeat_bin;

        /* 逐条校验前 2000 组及总校验和 */
        if (sum_lin != sum_rec || sum_lin != sum_itr) {
            matched = 0;
        } else {
            int check_cnt = (m < 2000) ? m : 2000;
            for (i = 0; i < check_cnt; i++) {
                int a1 = linear_search_last_le(arr, n, queries[i]);
                int a2 = binary_search_recursive(arr, n, queries[i]);
                int a3 = binary_search_iterative(arr, n, queries[i]);
                if (a1 != a2 || a1 != a3) {
                    matched = 0;
                    break;
                }
            }
        }

        char spd_buf[24];
        snprintf(spd_buf, sizeof(spd_buf), "%.1fx",
                 (ms_itr > 1e-6) ? (ms_lin / ms_itr) : 0.0);
        printf("%-10d %-14.3f %-14.3f %-14.3f %-10s %-8s\n",
               n, ms_lin, ms_rec, ms_itr, spd_buf,
               matched ? "100%一致" : "不一致");

        if (fp != NULL) {
            fprintf(fp, "%d,%d,%.4f,%.4f,%.4f,%.2f,%d\n",
                    n, m, ms_lin, ms_rec, ms_itr,
                    (ms_itr > 1e-6) ? (ms_lin / ms_itr) : 0.0,
                    matched);
        }
    }
    printf("--------------------------------------------------------------------------\n");

    if (fp != NULL) {
        fclose(fp);
        printf("实测数据已导出至 benchmark_results.csv。\n");
    }

    free(arr);
    free(queries);
}

static void print_menu(void) {
    printf("\n=========================================================\n");
    printf("   查找最后一个小于等于指定数的元素 —— 课程设计演示系统   \n");
    printf("=========================================================\n");
    printf("  1. 教材标准样例演示与二分过程追踪\n");
    printf("  2. 自定义有序序列与多组查询\n");
    printf("  3. 边界条件与异常场景自动化测试\n");
    printf("  4. 随机对拍与三种算法性能对比实验\n");
    printf("  0. 退出系统\n");
    printf("---------------------------------------------------------\n");
    printf("请选择功能编号 (0-4)：");
}

int main(int argc, char *argv[]) {
    int choice;

#ifdef _WIN32
    SetConsoleOutputCP(65001);
#endif

    /* 支持命令行批处理参数，便于自动化验证与采集实验结果 */
    if (argc >= 2) {
        if (strcmp(argv[1], "--sample") == 0) {
            demo_textbook_sample();
            return 0;
        } else if (strcmp(argv[1], "--boundary") == 0) {
            run_boundary_tests();
            return 0;
        } else if (strcmp(argv[1], "--bench") == 0) {
            const char *csv = (argc >= 3) ? argv[2] : NULL;
            run_benchmark(csv);
            return 0;
        } else if (strcmp(argv[1], "--all") == 0) {
            demo_textbook_sample();
            run_boundary_tests();
            run_benchmark((argc >= 3) ? argv[2] : NULL);
            return 0;
        }
    }

    while (1) {
        print_menu();
        if (scanf("%d", &choice) != 1) {
            printf("[提示] 请输入有效数字编号 0~4。\n");
            clear_input_line();
            continue;
        }
        switch (choice) {
            case 1:
                demo_textbook_sample();
                break;
            case 2:
                interactive_query_mode();
                break;
            case 3:
                run_boundary_tests();
                break;
            case 4:
                run_benchmark("benchmark_results.csv");
                break;
            case 0:
                printf("程序已退出。\n");
                return 0;
            default:
                printf("[提示] 无效编号，请重新选择。\n");
                break;
        }
    }
    return 0;
}
