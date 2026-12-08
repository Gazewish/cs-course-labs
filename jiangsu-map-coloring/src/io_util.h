/**
 * @file io_util.h
 * @brief 控制台美化输出、Windows UTF-8/ANSI 初始化、输入校验与文件导出工具
 */

#ifndef IO_UTIL_H
#define IO_UTIL_H

#include "graph.h"
#include <stdbool.h>
#include <stdio.h>

/**
 * @brief 初始化控制台 UTF-8 编码与 ANSI 彩色输出支持（兼容 Windows 与 POSIX）
 * @return 当前控制台是否支持 ANSI 彩色转义序列
 */
bool console_init_utf8(void);

/**
 * @brief 确保输出目录存在，不存在则自动创建
 */
void ensure_dir_exists(const char *dirpath);

/**
 * @brief 获取颜色编号对应的中文名称（1..13）
 */
const char *get_color_name(int c);

/**
 * @brief 获取颜色编号对应的 ANSI 终端颜色前景色代码
 */
const char *get_color_ansi(int c);

/**
 * @brief ANSI 重置样式代码
 */
const char *get_ansi_reset(void);

/**
 * @brief 安全读取区间 [min_val, max_val] 内的整数输入，防止非法字符导致死循环
 */
int read_int_safe(const char *prompt, int min_val, int max_val);

/**
 * @brief 安全读取一行非空字符串路径
 */
bool read_line_safe(const char *prompt, char *buf, size_t buf_size);

/**
 * @brief 输出图的顶点信息、邻接矩阵与全部公共边界列表
 */
void print_graph_info(const MapGraph *g, FILE *fp);

/**
 * @brief 输出某一种具体着色方案（含各市颜色、颜色频次统计、边界零冲突校验）
 */
void print_coloring_table(const MapGraph *g, const int x[], int m,
                          const char *title, FILE *fp, bool use_ansi);

/**
 * @brief 输出江苏省13市地理方位示意简图（当且仅当为13市地图时生效）
 */
void print_jiangsu_ascii_map(const MapGraph *g, const int x[],
                             FILE *fp, bool use_ansi);

#endif /* IO_UTIL_H */
