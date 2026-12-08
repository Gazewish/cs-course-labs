/*
 * 题目：基于分治法的 DNA 序列有序度排序算法设计与实现
 * 来源：《算法设计与分析（第2版）》第3章 3.9 在线编程题 4
 * 语言：标准 C 语言（C99）
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

/* DNA 序列记录结构体 */
typedef struct {
    char *seq;      /* DNA 字符串 */
    long long inv;  /* 逆序对总数（无序度） */
    int orig_id;    /* 原始输入顺序编号（从 1 开始） */
} DNARecord;

/* ============================================================
 * 一、单串逆序数计算模块（分治归并法 / 蛮力对比法 / 线性优化法）
 * ============================================================ */

/* 合并有序区间 [left, mid] 和 [mid+1, right]，返回跨区间逆序对个数 */
static long long merge_and_count(char *arr, char *tmp, int left, int mid, int right) {
    int i = left;
    int j = mid + 1;
    int k = left;
    long long inv = 0;

    while (i <= mid && j <= right) {
        /* 必须是 <=，相等字符不构成逆序对 */
        if (arr[i] <= arr[j]) {
            tmp[k++] = arr[i++];
        } else {
            /* 左半区 arr[i..mid] 均大于 arr[j]，共产生 mid - i + 1 个逆序对 */
            tmp[k++] = arr[j++];
            inv += (long long)(mid - i + 1);
        }
    }
    while (i <= mid) {
        tmp[k++] = arr[i++];
    }
    while (j <= right) {
        tmp[k++] = arr[j++];
    }
    for (i = left; i <= right; i++) {
        arr[i] = tmp[i];
    }
    return inv;
}

/* 递归分治：对 [left, right] 归并排序并统计逆序数 */
static long long merge_sort_count(char *arr, char *tmp, int left, int right) {
    if (left >= right) {
        return 0;
    }
    int mid = left + (right - left) / 2;
    long long inv = 0;
    inv += merge_sort_count(arr, tmp, left, mid);
    inv += merge_sort_count(arr, tmp, mid + 1, right);
    inv += merge_and_count(arr, tmp, left, mid, right);
    return inv;
}

/* 分治法计算单条字符串逆序数，时间复杂度 O(n log n)，不修改原串 */
long long calc_inv_divide(const char *s, int n) {
    if (n <= 1) {
        return 0;
    }
    char *buf = (char *)malloc((size_t)n + 1);
    char *tmp = (char *)malloc((size_t)n + 1);
    if (buf == NULL || tmp == NULL) {
        free(buf);
        free(tmp);
        fprintf(stderr, "错误：内存分配失败。\n");
        exit(EXIT_FAILURE);
    }
    memcpy(buf, s, (size_t)n + 1);
    long long inv = merge_sort_count(buf, tmp, 0, n - 1);
    free(buf);
    free(tmp);
    return inv;
}

/* 蛮力枚举法计算单条字符串逆序数，时间复杂度 O(n^2)，用于正确性校验与性能对比 */
long long calc_inv_brute(const char *s, int n) {
    long long inv = 0;
    for (int i = 0; i < n - 1; i++) {
        for (int j = i + 1; j < n; j++) {
            if (s[i] > s[j]) {
                inv++;
            }
        }
    }
    return inv;
}

/* 针对 DNA 四字符特性的线性扫描优化法，时间复杂度 O(n) */
long long calc_inv_linear_dna(const char *s, int n) {
    long long cntC = 0, cntG = 0, cntT = 0;
    long long inv = 0;
    for (int i = 0; i < n; i++) {
        switch (s[i]) {
            case 'A':
                inv += cntC + cntG + cntT;
                break;
            case 'C':
                inv += cntG + cntT;
                cntC++;
                break;
            case 'G':
                inv += cntT;
                cntG++;
                break;
            case 'T':
                cntT++;
                break;
            default:
                break;
        }
    }
    return inv;
}

/* ============================================================
 * 二、多序列稳定归并排序模块（按逆序数从小到大，保持原相对次序）
 * ============================================================ */

static void merge_dna(DNARecord *arr, DNARecord *tmp, int left, int mid, int right) {
    int i = left;
    int j = mid + 1;
    int k = left;

    while (i <= mid && j <= right) {
        /* 使用 <= 保证排序稳定性：逆序数相同时，先输入的记录仍在前面 */
        if (arr[i].inv <= arr[j].inv) {
            tmp[k++] = arr[i++];
        } else {
            tmp[k++] = arr[j++];
        }
    }
    while (i <= mid) {
        tmp[k++] = arr[i++];
    }
    while (j <= right) {
        tmp[k++] = arr[j++];
    }
    for (i = left; i <= right; i++) {
        arr[i] = tmp[i];
    }
}

static void merge_sort_dna_rec(DNARecord *arr, DNARecord *tmp, int left, int right) {
    if (left >= right) {
        return;
    }
    int mid = left + (right - left) / 2;
    merge_sort_dna_rec(arr, tmp, left, mid);
    merge_sort_dna_rec(arr, tmp, mid + 1, right);
    merge_dna(arr, tmp, left, mid, right);
}

/* 对 m 条 DNA 记录按逆序数进行稳定归并排序，时间复杂度 O(m log m) */
void sort_dna_merge(DNARecord *arr, int m) {
    if (m <= 1) {
        return;
    }
    DNARecord *tmp = (DNARecord *)malloc((size_t)m * sizeof(DNARecord));
    if (tmp == NULL) {
        fprintf(stderr, "错误：排序辅助数组内存分配失败。\n");
        exit(EXIT_FAILURE);
    }
    merge_sort_dna_rec(arr, tmp, 0, m - 1);
    free(tmp);
}

/* 简单插入排序（稳定排序），作为传统 O(m^2) 基准对比 */
void sort_dna_insertion(DNARecord *arr, int m) {
    for (int i = 1; i < m; i++) {
        DNARecord key = arr[i];
        int j = i - 1;
        while (j >= 0 && arr[j].inv > key.inv) {
            arr[j + 1] = arr[j];
            j--;
        }
        arr[j + 1] = key;
    }
}

/* ============================================================
 * 三、辅助校验与内存管理函数
 * ============================================================ */

/* 校验字符串是否长度等于 n 且仅包含大写碱基字符 A/C/G/T */
int validate_dna(const char *s, int n) {
    if ((int)strlen(s) != n) {
        return -1; /* 长度不符 */
    }
    for (int i = 0; i < n; i++) {
        if (s[i] != 'A' && s[i] != 'C' && s[i] != 'G' && s[i] != 'T') {
            return -2; /* 含有非法字符 */
        }
    }
    return 0;
}

void free_dna_list(DNARecord *list, int m) {
    if (list == NULL) {
        return;
    }
    for (int i = 0; i < m; i++) {
        free(list[i].seq);
    }
    free(list);
}

/* 清空标准输入缓冲区剩余字符 */
static void clear_stdin_line(void) {
    int ch;
    while ((ch = getchar()) != '\n' && ch != EOF) {
    }
}

/* ============================================================
 * 四、功能运行模式
 * ============================================================ */

/* 模式 1：标准在线编程题（OJ）输入输出模式 */
void run_oj_mode(void) {
    int n, m;
    if (scanf("%d %d", &n, &m) != 2 || n <= 0 || m <= 0) {
        fprintf(stderr, "输入格式错误：请先输入正整数 n 和 m。\n");
        return;
    }

    DNARecord *list = (DNARecord *)calloc((size_t)m, sizeof(DNARecord));
    if (list == NULL) {
        fprintf(stderr, "错误：内存分配失败。\n");
        return;
    }

    for (int i = 0; i < m; i++) {
        list[i].seq = (char *)malloc((size_t)n + 16);
        if (list[i].seq == NULL) {
            free_dna_list(list, m);
            fprintf(stderr, "错误：内存分配失败。\n");
            return;
        }
        if (scanf("%s", list[i].seq) != 1) {
            free_dna_list(list, m);
            fprintf(stderr, "输入数据不完整。\n");
            return;
        }
        list[i].orig_id = i + 1;
        list[i].inv = calc_inv_divide(list[i].seq, n);
    }

    sort_dna_merge(list, m);

    for (int i = 0; i < m; i++) {
        printf("%s\n", list[i].seq);
    }

    free_dna_list(list, m);
}

/* 模式 2：交互式详细演示模式（含合法性检查与逆序数明细表） */
void run_detail_mode(void) {
    int n, m;
    printf("\n请输入 DNA 序列长度 n (1~50) 和序列条数 m (1~100)：");
    if (scanf("%d %d", &n, &m) != 2 || n <= 0 || n > 50 || m <= 0 || m > 100) {
        printf("提示：参数超出题目约定范围（要求 0 < n <= 50 且 0 < m <= 100）。\n");
        clear_stdin_line();
        return;
    }

    DNARecord *list = (DNARecord *)calloc((size_t)m, sizeof(DNARecord));
    if (list == NULL) {
        fprintf(stderr, "错误：内存分配失败。\n");
        return;
    }

    char buffer[256];
    printf("请依次输入 %d 条长度为 %d 的 DNA 序列（仅允许大写字母 A/C/G/T）：\n", m, n);
    for (int i = 0; i < m; i++) {
        while (1) {
            printf("  第 %2d 条序列：", i + 1);
            if (scanf("%255s", buffer) != 1) {
                free_dna_list(list, m);
                return;
            }
            int code = validate_dna(buffer, n);
            if (code == -1) {
                printf("  [输入有误] 实际长度为 %d，与设定长度 %d 不符，请重新输入。\n",
                       (int)strlen(buffer), n);
            } else if (code == -2) {
                printf("  [输入有误] 序列包含非 A/C/G/T 字符，请重新输入。\n");
            } else {
                list[i].seq = (char *)malloc((size_t)n + 1);
                strcpy(list[i].seq, buffer);
                list[i].orig_id = i + 1;
                list[i].inv = calc_inv_divide(list[i].seq, n);
                break;
            }
        }
    }

    printf("\n--- 排序前各序列逆序数统计 ---\n");
    printf("原序号  DNA序列              逆序数\n");
    printf("------------------------------------\n");
    for (int i = 0; i < m; i++) {
        printf("%-8d%-20s %-10lld\n", list[i].orig_id, list[i].seq, list[i].inv);
    }

    sort_dna_merge(list, m);

    printf("\n--- 按“最有序”到“最无序”稳定排序结果 ---\n");
    printf("排名    原序号  DNA序列              逆序数\n");
    printf("--------------------------------------------\n");
    for (int i = 0; i < m; i++) {
        printf("%-8d%-8d%-20s %-10lld\n",
               i + 1, list[i].orig_id, list[i].seq, list[i].inv);
    }

    free_dna_list(list, m);
}

/* 模式 3：多规模随机样本性能对比基准测试 */
void run_benchmark_mode(void) {
    static const char BASES[4] = {'A', 'C', 'G', 'T'};
    const int test_n[] = {50, 500, 1000, 2000, 5000, 10000};
    const int test_m[] = {100, 100, 100, 100, 100, 100};
    const int num_cases = (int)(sizeof(test_n) / sizeof(test_n[0]));

    printf("\n=================== 算法性能与结果一致性对比测试 ===================\n");
    printf("长度n    条数m   蛮力法(ms)     分治归并(ms)   线性计数(ms)   一致性\n");
    printf("--------------------------------------------------------------------\n");

    srand(20261129);

    for (int c = 0; c < num_cases; c++) {
        int n = test_n[c];
        int m = test_m[c];

        /* 构造三份相同的随机 DNA 数据副本 */
        DNARecord *a_brute  = (DNARecord *)malloc((size_t)m * sizeof(DNARecord));
        DNARecord *a_divide = (DNARecord *)malloc((size_t)m * sizeof(DNARecord));
        DNARecord *a_linear = (DNARecord *)malloc((size_t)m * sizeof(DNARecord));

        for (int i = 0; i < m; i++) {
            a_brute[i].seq  = (char *)malloc((size_t)n + 1);
            a_divide[i].seq = (char *)malloc((size_t)n + 1);
            a_linear[i].seq = (char *)malloc((size_t)n + 1);
            for (int j = 0; j < n; j++) {
                char ch = BASES[rand() % 4];
                a_brute[i].seq[j] = ch;
                a_divide[i].seq[j] = ch;
                a_linear[i].seq[j] = ch;
            }
            a_brute[i].seq[n] = '\0';
            a_divide[i].seq[n] = '\0';
            a_linear[i].seq[n] = '\0';
            a_brute[i].orig_id = a_divide[i].orig_id = a_linear[i].orig_id = i + 1;
        }

        /* 1. 蛮力枚举逆序数 + 插入排序 */
        clock_t t0 = clock();
        for (int i = 0; i < m; i++) {
            a_brute[i].inv = calc_inv_brute(a_brute[i].seq, n);
        }
        sort_dna_insertion(a_brute, m);
        clock_t t1 = clock();
        double ms_brute = (double)(t1 - t0) * 1000.0 / CLOCKS_PER_SEC;

        /* 2. 分治归并求逆序数 + 稳定归并排序 */
        t0 = clock();
        for (int i = 0; i < m; i++) {
            a_divide[i].inv = calc_inv_divide(a_divide[i].seq, n);
        }
        sort_dna_merge(a_divide, m);
        t1 = clock();
        double ms_divide = (double)(t1 - t0) * 1000.0 / CLOCKS_PER_SEC;

        /* 3. DNA 四字符线性计数法 + 稳定归并排序 */
        t0 = clock();
        for (int i = 0; i < m; i++) {
            a_linear[i].inv = calc_inv_linear_dna(a_linear[i].seq, n);
        }
        sort_dna_merge(a_linear, m);
        t1 = clock();
        double ms_linear = (double)(t1 - t0) * 1000.0 / CLOCKS_PER_SEC;

        /* 校验三者输出的顺序和逆序数是否完全相同 */
        int same = 1;
        for (int i = 0; i < m; i++) {
            if (a_brute[i].orig_id != a_divide[i].orig_id ||
                a_brute[i].inv     != a_divide[i].inv ||
                a_brute[i].orig_id != a_linear[i].orig_id ||
                a_brute[i].inv     != a_linear[i].inv) {
                same = 0;
                break;
            }
        }

        printf("%-9d%-8d%-15.3f%-15.3f%-15.3f%s\n",
               n, m, ms_brute, ms_divide, ms_linear, same ? "PASS" : "FAIL");

        free_dna_list(a_brute, m);
        free_dna_list(a_divide, m);
        free_dna_list(a_linear, m);
    }
    printf("==================================================================\n");
}

int main(int argc, char *argv[]) {
    /* 支持命令行参数直达评测或性能测试，方便脚本化验证 */
    if (argc > 1) {
        if (strcmp(argv[1], "--oj") == 0) {
            run_oj_mode();
            return 0;
        }
        if (strcmp(argv[1], "--bench") == 0) {
            run_benchmark_mode();
            return 0;
        }
    }

    int choice = -1;
    while (1) {
        printf("\n==================================================\n");
        printf("      DNA 序列有序度排序系统（分治归并法）\n");
        printf("==================================================\n");
        printf("  1. 标准在线编程题模式（OJ 输入输出格式）\n");
        printf("  2. 交互详细演示模式（含校验与逆序数明细）\n");
        printf("  3. 多规模性能对比测试（蛮力 vs 分治 vs 线性）\n");
        printf("  0. 退出程序\n");
        printf("--------------------------------------------------\n");
        printf("请选择功能编号：");

        if (scanf("%d", &choice) != 1) {
            clear_stdin_line();
            printf("输入无效，请输入 0~3 之间的整数。\n");
            continue;
        }

        switch (choice) {
            case 1:
                run_oj_mode();
                break;
            case 2:
                run_detail_mode();
                break;
            case 3:
                run_benchmark_mode();
                break;
            case 0:
                printf("程序已退出。\n");
                return 0;
            default:
                printf("无效选项，请重新选择。\n");
                break;
        }
    }
    return 0;
}
