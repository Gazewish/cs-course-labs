#include <stdio.h>
#include <stdlib.h>
#include <windows.h>

#define MAXN 100005
static int a[MAXN];
static int q[MAXN];

static double now_ms(void) {
    static LARGE_INTEGER freq;
    static int inited = 0;
    LARGE_INTEGER c;
    if (!inited) { QueryPerformanceFrequency(&freq); inited = 1; }
    QueryPerformanceCounter(&c);
    return (double)c.QuadPart * 1000.0 / (double)freq.QuadPart;
}

/* 与 binary_search.c 完全一致的二分查找函数 */
int find(int arr[], int n, int x) {
    int left = 0, right = n - 1, ans = -1;
    while (left <= right) {
        int mid = left + (right - left) / 2;
        if (arr[mid] <= x) {
            ans = arr[mid];
            left = mid + 1;
        } else {
            right = mid - 1;
        }
    }
    return ans;
}

/* 顺序查找对照组 */
int find_linear(int arr[], int n, int x) {
    int ans = -1;
    for (int i = 0; i < n; i++) {
        if (arr[i] <= x) ans = arr[i];
        else break;
    }
    return ans;
}

static unsigned int seed = 20261129u;
static unsigned int lcg(void) {
    seed = seed * 1664525u + 1013904223u;
    return seed;
}

int main(int argc, char *argv[]) {
    int scales[] = {1000, 5000, 10000, 20000, 50000, 100000};
    FILE *fp = (argc >= 2) ? fopen(argv[1], "w") : NULL;
    if (fp) fprintf(fp, "n,m,linear_ms,bsearch_ms,speedup,matched\n");

    for (int s = 0; s < 6; s++) {
        int n = scales[s], m = scales[s];
        seed = 20261129u + (unsigned int)s * 97u;
        int cur = 1, step = (999990 / n);
        if (step < 1) step = 1;
        if (step > 9) step = 9;
        for (int i = 0; i < n; i++) {
            cur += 1 + (int)(lcg() % (unsigned int)step);
            if (cur > 1000000) cur = 1000000 - (n - 1 - i);
            a[i] = cur;
        }
        for (int i = 0; i < m; i++) {
            unsigned int r = lcg() % 100u;
            if (r < 5u) q[i] = a[0] - 1;
            else if (r < 10u) q[i] = a[n - 1] + 5;
            else q[i] = a[0] + (int)(lcg() % (unsigned int)(a[n - 1] - a[0] + 1));
        }

        double t0 = now_ms();
        long long s1 = 0;
        for (int i = 0; i < m; i++) s1 += find_linear(a, n, q[i]);
        double ms_lin = now_ms() - t0;

        int rep = (n <= 10000) ? 50 : 10;
        t0 = now_ms();
        long long s2 = 0;
        for (int r = 0; r < rep; r++) {
            s2 = 0;
            for (int i = 0; i < m; i++) s2 += find(a, n, q[i]);
        }
        double ms_bin = (now_ms() - t0) / (double)rep;

        int ok = (s1 == s2);
        printf("n=%-6d linear=%8.3fms  bsearch=%6.3fms  speedup=%6.1fx  ok=%d\n",
               n, ms_lin, ms_bin, ms_lin / ms_bin, ok);
        if (fp) fprintf(fp, "%d,%d,%.4f,%.4f,%.2f,%d\n", n, m, ms_lin, ms_bin, ms_lin / ms_bin, ok);
    }
    if (fp) fclose(fp);
    return 0;
}
