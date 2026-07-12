#include "arm_math_types.h"
#include <stdint.h>
// 从 <filename><id>.txt 读取 blockSize 个 float 写入 pDst
//   filename: 前缀, 如 "data/data" / "data/PSS"
//   id:       文件编号, 拼接为 filename<id>.txt
//   blockSize: 期望读取的 float 个数
//   pDst:      输出缓冲, 容量 >= blockSize
// 失败时打印错误到 stderr, 不修改 pDst
void read_file(const char *filename, uint32_t id, uint32_t blockSize,
               float32_t *pDst);

// 将 pSrc 的前 blockSize 个 float 逐行写入 <filename><id>.txt
//   filename: 前缀, 如 "data/data" / "data/PSS"
//   id:       文件编号, 拼接为 filename<id>.txt
//   blockSize: 待写入的 float 个数
//   pSrc:      输入缓冲, 容量 >= blockSize
// 失败时打印错误到 stderr
void write_file(const char *filename, uint32_t id, uint32_t blockSize,
                const float32_t *pSrc);
