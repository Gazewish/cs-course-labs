#include <stdio.h>
#include <windows.h>

#define N 13

const char *city_name[N] = {
    "南京", "无锡", "徐州", "常州", "苏州", "南通", "连云港",
    "淮安", "盐城", "扬州", "镇江", "泰州", "宿迁"
};
const char *color_name[8] = {
    "", "红", "橙", "黄", "绿", "青", "蓝", "紫"
};

int adj[N][N];
int color[N];
int ans[N];
int m_colors;
int sol_count;
int find_one;
long long visited_nodes;

static double now_ms(void) {
    static LARGE_INTEGER freq;
    static int inited = 0;
    LARGE_INTEGER c;
    if (!inited) { QueryPerformanceFrequency(&freq); inited = 1; }
    QueryPerformanceCounter(&c);
    return (double)c.QuadPart * 1000.0 / (double)freq.QuadPart;
}

void add_edge(int u, int v) { adj[u][v] = 1; adj[v][u] = 1; }

void init_graph(void) {
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            adj[i][j] = 0;
    add_edge(0, 9); add_edge(0, 10); add_edge(0, 3);
    add_edge(1, 3); add_edge(1, 4);
    add_edge(2, 12); add_edge(2, 6);
    add_edge(3, 10);
    add_edge(5, 11); add_edge(5, 8);
    add_edge(6, 12); add_edge(6, 7); add_edge(6, 8);
    add_edge(7, 12); add_edge(7, 8); add_edge(7, 9);
    add_edge(8, 9); add_edge(8, 11);
    add_edge(9, 11);
    add_edge(1, 11); add_edge(3, 11);
    add_edge(4, 5); add_edge(4, 11);
    add_edge(9, 10); add_edge(10, 11);
}

int is_valid(int k, int c) {
    for (int j = 0; j < N; j++)
        if (adj[k][j] == 1 && color[j] == c) return 0;
    return 1;
}

int count_used_colors(void) {
    int used[8] = {0}, cnt = 0;
    for (int i = 0; i < N; i++) {
        if (color[i] > 0 && !used[color[i]]) { used[color[i]] = 1; cnt++; }
    }
    return cnt;
}

void backtrack(int k) {
    visited_nodes++;
    if (k == N) {
        if (count_used_colors() != m_colors) return;
        sol_count++;
        if (sol_count == 1)
            for (int i = 0; i < N; i++) ans[i] = color[i];
        return;
    }
    for (int c = 1; c <= m_colors; c++) {
        if (is_valid(k, c)) {
            color[k] = c;
            backtrack(k + 1);
            color[k] = 0;
            if (find_one && sol_count > 0) return;
        }
    }
}

int verify_solution(void) {
    for (int i = 0; i < N; i++) {
        if (ans[i] < 1 || ans[i] > m_colors) return 0;
        for (int j = i + 1; j < N; j++)
            if (adj[i][j] && ans[i] == ans[j]) return 0;
    }
    return 1;
}

int main(int argc, char *argv[]) {
    SetConsoleOutputCP(65001);
    init_graph();
    FILE *fp = (argc >= 2) ? fopen(argv[1], "w") : NULL;
    if (fp) fprintf(fp, "m,mode,sol_count,visited_nodes,time_ms,valid,colors_csv\n");

    int ms[] = {3, 4, 5, 6, 7};
    for (int idx = 0; idx < 5; idx++) {
        int m = ms[idx];
        for (int i = 0; i < N; i++) { color[i] = 0; ans[i] = 0; }
        m_colors = m;
        sol_count = 0;
        find_one = 1;
        visited_nodes = 0;
        double t0 = now_ms();
        backtrack(0);
        double dt = now_ms() - t0;
        int ok = (sol_count > 0) ? verify_solution() : 1;
        printf("m=%d (find_one): sol=%d, nodes=%lld, time=%.4fms, valid=%d -> ",
               m, sol_count, visited_nodes, dt, ok);
        for (int i = 0; i < N; i++) printf("%d%s", ans[i], i == N - 1 ? "\n" : " ");
        if (fp) {
            fprintf(fp, "%d,find_one,%d,%lld,%.4f,%d,", m, sol_count, visited_nodes, dt, ok);
            for (int i = 0; i < N; i++) fprintf(fp, "%d%s", ans[i], i == N - 1 ? "\n" : ";");
        }

        if (m == 4) {
            for (int i = 0; i < N; i++) { color[i] = 0; ans[i] = 0; }
            sol_count = 0;
            find_one = 0;
            visited_nodes = 0;
            t0 = now_ms();
            backtrack(0);
            dt = now_ms() - t0;
            printf("m=4 (find_all): sol=%d, nodes=%lld, time=%.4fms\n",
                   sol_count, visited_nodes, dt);
            if (fp) {
                fprintf(fp, "4,find_all,%d,%lld,%.4f,1,", sol_count, visited_nodes, dt);
                for (int i = 0; i < N; i++) fprintf(fp, "%d%s", ans[i], i == N - 1 ? "\n" : ";");
            }
        }
    }
    if (fp) fclose(fp);
    return 0;
}
