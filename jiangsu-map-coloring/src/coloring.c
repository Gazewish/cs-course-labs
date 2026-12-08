#include <stdio.h>
#include <string.h>

#define CITY_NUM 13
#define MAX_COLOR 7

char *city_name[CITY_NUM] = {
    "nanjing",
    "wuxi",
    "xuzhou",
    "changzhou",
    "suzhou",
    "nantong",
    "lianyungang",
    "huai_an",
    "yancheng",
    "yangzhou",
    "zhenjiang",
    "taizhou",
    "suqian"
};

/*江苏13市邻接矩阵 1代表陆地相邻 */
int adj[CITY_NUM][CITY_NUM] = {
{0,0,0,1,0,0,0,0,0,1,1,0,1},
{0,0,0,1,1,0,0,0,0,0,0,0,0},
{0,0,0,0,0,0,1,1,0,0,0,0,1},
{1,1,0,0,0,0,0,0,0,0,1,0,0},
{0,1,0,0,0,0,0,0,0,0,0,0,0},
{0,0,0,0,0,0,0,0,1,0,0,1,0},
{0,0,1,0,0,0,0,1,1,0,0,0,0},
{0,0,1,0,0,0,1,0,1,1,0,1,1},
{0,0,0,0,0,1,1,1,0,1,0,1,0},
{1,0,0,0,0,0,0,1,1,0,1,1,0},
{1,0,0,1,0,0,0,0,0,1,0,1,0},
{0,0,0,0,0,1,0,1,1,1,1,0,0},
{1,0,1,0,0,0,0,1,0,0,0,0,0}
};

int color[CITY_NUM];
int find_solution;

/* 判断city_id城市分配颜色c是否合法 */
int is_ok(int city_id, int c)
{
    int i;
    for(i = 0; i < CITY_NUM; i++)
    {
        if(adj[city_id][i] == 1 && color[i] == c)
        {
            return 0;
        }
    }
    return 1;
}

/*回溯函数 city_pos：当前处理第几个城市；max_use_color最大可用颜色 */
void backtrack(int city_pos, int max_use_color)
{
    int c;
    int i;
    if(city_pos >= CITY_NUM)
    {
        find_solution = 1;
        printf("==== 使用%d种颜色的着色方案 ====\n", max_use_color);
        for(i = 0; i < CITY_NUM; i++)
        {
            printf("%-12s 颜色:%d\n", city_name[i], color[i]);
        }
        printf("\n");
        return;
    }

    for(c = 1; c <= max_use_color; c++)
    {
        if(is_ok(city_pos, c))
        {
            color[city_pos] = c;
            backtrack(city_pos + 1, max_use_color);
            if(find_solution == 1)
            {
                return;
            }
            color[city_pos] = 0;
        }
    }
}

int main(void)
{
    int test_color_count[] = {7,6,5,4};
    int i;
    int k;

    printf("=========江苏省13地级市地图着色（回溯算法）=========\n");
    printf("规则：有共同陆地边界的城市分配不同颜色\n\n");

    for(i = 0; i < 4; i++)
    {
        k = test_color_count[i];
        memset(color, 0, sizeof(color));
        find_solution = 0;
        backtrack(0, k);

        if(find_solution == 0)
        {
            printf("使用%d种颜色：无法找到合法着色方案\n\n",k);
        }
    }
    printf("算法时间复杂度：回溯法最坏O(k^n),k颜色数，n=13个城市\n");
    return 0;
}
