#include <stdio.h>
#include <stdlib.h>

#define MAXN 100005

static int seq[MAXN];

/*
 * 功能：在单调递增正整数序列 arr[0..n-1] 中，
 *       查找最后一个小于等于 target 的元素值。
 * 返回：找到则返回该元素值；若所有元素均大于 target，则返回 -1。
 */
int find_last_le(const int *arr, int n, int target) {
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

int main(void) {
    int n, m;
    int i, x;

    if (scanf("%d %d", &n, &m) != 2) {
        return 0;
    }
    if (n <= 0 || n > MAXN - 1 || m < 0) {
        return 0;
    }

    for (i = 0; i < n; i++) {
        if (scanf("%d", &seq[i]) != 1) {
            return 0;
        }
    }

    for (i = 0; i < m; i++) {
        if (scanf("%d", &x) != 1) {
            break;
        }
        printf("%d\n", find_last_le(seq, n, x));
    }

    return 0;
}
