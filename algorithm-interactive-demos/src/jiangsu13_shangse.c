/*
 * 江苏省 13 市地图着色问题（参考教材 5.6 节图的 m 着色回溯法）
 * 13 个市编号 1~13，共 25 条相邻边（19 条陆地接壤 + 6 条隔长江相邻）
 */
#include <stdio.h>
#include <string.h>
#ifdef _WIN32
#include <windows.h>
#endif

#define MAXN 20

const char *city[14] = {
    "", "南京", "无锡", "徐州", "常州", "苏州", "南通", "连云港",
    "淮安", "盐城", "扬州", "镇江", "泰州", "宿迁"
};
const char *cname[8] = { "", "红", "橙", "黄", "绿", "青", "蓝", "紫" };

/* 25 条相邻边：前 19 条陆地接壤，后 6 条隔长江相邻 */
const int edges[25][2] = {
    {1, 10}, {1, 11}, {1, 4},  {2, 4},  {2, 5},  {3, 13}, {3, 7},
    {4, 11}, {6, 12}, {6, 9},  {7, 13}, {7, 8},  {7, 9},  {8, 13},
    {8, 9},  {8, 10}, {9, 10}, {9, 12}, {10, 12},
    {2, 12}, {4, 12}, {5, 6},  {5, 12}, {10, 11}, {11, 12}
};

/* 问题表示与求解结果（与教材 5.6 节保持一致） */
int n = 13, m;              /* 顶点数 n=13，可用颜色数 m */
int a[MAXN][MAXN];          /* 邻接矩阵 */
int x[MAXN];                /* x[i] 表示第 i 个市的当前着色 */
int ans[MAXN];              /* 保存找到的第一个方案 */
int count = 0;              /* 合法方案总数 */
int only_one = 1;           /* 1 表示找到一个方案就停，0 表示统计全部 */

/* 建立邻接矩阵 */
void init_graph(void) {
    memset(a, 0, sizeof(a));
    for (int i = 0; i < 25; i++) {
        int u = edges[i][0], v = edges[i][1];
        a[u][v] = 1;
        a[v][u] = 1;
    }
}

/* 判断顶点 i 是否与相邻顶点撞色：不冲突返回 1，冲突返回 0 */
int Same(int i) {
    for (int j = 1; j <= n; j++)
        if (a[i][j] == 1 && x[i] == x[j])
            return 0;
    return 1;
}

/* 输出保存的着色方案 */
void dispasolution(void) {
    for (int i = 1; i <= n; i++)
        printf("  %2d.%-6s -> 第 %d 种颜色（%s）\n", i, city[i], ans[i], cname[ans[i]]);
}

/* 回溯搜索：依次给第 i 个市（1~n）试探着色 */
void dfs(int i) {
    if (i > n) {                            /* 到达叶子结点 */
        int used[8] = {0}, k = 0;
        for (int t = 1; t <= n; t++)        /* 统计实际用到的颜色种数 */
            if (!used[x[t]]) { used[x[t]] = 1; k++; }
        if (k != m) return;                 /* 要求用满 m 种颜色 */

        count++;
        if (count == 1)
            for (int t = 1; t <= n; t++) ans[t] = x[t];
    } else {
        for (int j = 1; j <= m; j++) {      /* 试探每一种颜色 */
            x[i] = j;                       /* 尝试涂第 j 种颜色 */
            if (Same(i))                    /* 不冲突则进入下一顶点 */
                dfs(i + 1);
            x[i] = 0;                       /* 回溯撤销 */
            if (only_one && count > 0) return;
        }
    }
}

int main(void) {
#ifdef _WIN32
    SetConsoleOutputCP(65001);
#endif
    init_graph();
    printf("==================================================\n");
    printf("   江苏省 13 市地图着色问题（回溯法，13 点 25 边）\n");
    printf("==================================================\n");

    /* 先用 3 种颜色验证无解 */
    memset(x, 0, sizeof(x));
    m = 3; count = 0; only_one = 1;
    dfs(1);
    printf("\n[预检测] 3 种颜色：%s\n",
           count == 0 ? "无解（说明至少需要 4 种颜色）" : "存在方案");

    /* 菜单选择 7、6、5、4 种颜色，输入 0 退出 */
    while (1) {
        printf("\n请输入颜色数（7、6、5、4，输入 0 退出）：");
        if (scanf("%d", &m) != 1 || m == 0) break;
        if (m < 4 || m > 7) {
            printf("只能输入 4、5、6、7 或 0，请重新输入。\n");
            continue;
        }

        memset(x, 0, sizeof(x));
        count = 0; only_one = 1;
        dfs(1);
        printf("\n--- %d 色着色方案 ---\n", m);
        if (count > 0) dispasolution();

        if (m == 4) {                       /* 4 色顺便统计全部方案数 */
            memset(x, 0, sizeof(x));
            count = 0; only_one = 0;
            dfs(1);
            printf("统计结果：4 种颜色共有 %d 种合法着色方案。\n", count);
        }
    }
    return 0;
}
