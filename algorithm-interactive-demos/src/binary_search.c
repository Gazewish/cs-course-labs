#include <stdio.h>
#ifdef _WIN32
#include <windows.h>
#endif

int a[100005]; /* 存放单调递增序列 */

/* 二分查找：找最后一个小于等于 x 的数 */
int find(int arr[], int n, int x) {
    int left = 0;
    int right = n - 1;
    int ans = -1; /* 默认找不到，返回 -1 */

    while (left <= right) {
        int mid = left + (right - left) / 2;
        if (arr[mid] <= x) {
            ans = arr[mid];   /* 当前值满足条件，先记录下来 */
            left = mid + 1;   /* 继续往右边找更大的满足条件的数 */
        } else {
            right = mid - 1;  /* 当前值太大了，去左边找 */
        }
    }
    return ans;
}

int main(void) {
    int n, m, x;

#ifdef _WIN32
    SetConsoleOutputCP(65001);
#endif

    printf("请输入序列长度 n 和询问次数 m：");
    if (scanf("%d %d", &n, &m) != 2) return 0;
    if (n <= 0 || n > 100000 || m < 0) {
        printf("输入范围有误。\n");
        return 0;
    }

    printf("请输入 %d 个单调递增的正整数：", n);
    for (int i = 0; i < n; i++) {
        scanf("%d", &a[i]);
    }

    for (int i = 0; i < m; i++) {
        printf("\n第 %d 次询问 - 请输入要查找的数 x：", i + 1);
        scanf("%d", &x);
        printf("查找结果：%d\n", find(a, n, x));
    }

    return 0;
}
