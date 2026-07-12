#include "file.h"

#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define PATH_BUF 128 // 路径缓冲
#define LINE_BUF 64  // 单行最大长度

void read_file(const char *filename, uint32_t id, uint32_t blockSize,
               float *pDst) {
  if (filename == NULL || pDst == NULL || blockSize == 0) {
    fprintf(stderr,
            "[read_file] invalid arg: filename=%p pDst=%p blockSize=%u\n",
            (const void *)filename, (const void *)pDst, blockSize);
    return;
  }

  // 组装 "filename<id>.txt"
  char path[PATH_BUF];
  int written = snprintf(path, sizeof(path), "%s%u.txt", filename, id);
  if (written < 0 || (size_t)written >= sizeof(path)) {
    fprintf(stderr, "[read_file] path overflow (need %d) for id=%u\n", written,
            id);
    return;
  }

  FILE *fp = fopen(path, "r");
  if (fp == NULL) {
    fprintf(stderr, "[read_file] fopen(\"%s\") failed: %s\n", path,
            strerror(errno));
    return;
  }

  // 逐行解析
  char line[LINE_BUF];
  uint32_t i = 0;

  while (i < blockSize && fgets(line, sizeof(line), fp) != NULL) {
    const char *p = line;
    while (*p == ' ' || *p == '\t')
      ++p;
    if (*p == '\n' || *p == '\r' || *p == '\0')
      continue;

    char *end = NULL;
    float v = strtof(p, &end);
    if (end == p) {
      fprintf(stderr, "[read_file] %s: line %u unparsable\n", path, i);
      continue;
    }
    pDst[i++] = v;
  }

  fclose(fp);

  if (i < blockSize)
    fprintf(stderr, "[read_file] %s: loaded %u / %u floats\n", path, i,
            blockSize);
}

void write_file(const char *filename, uint32_t id, uint32_t blockSize,
                const float *pSrc) {
  if (filename == NULL || pSrc == NULL || blockSize == 0) {
    fprintf(stderr,
            "[write_file] invalid arg: filename=%p pSrc=%p blockSize=%u\n",
            (const void *)filename, (const void *)pSrc, blockSize);
    return;
  }

  // 组装 "filename<id>.txt"
  char path[PATH_BUF];
  int written = snprintf(path, sizeof(path), "%s%u.txt", filename, id);
  if (written < 0 || (size_t)written >= sizeof(path)) {
    fprintf(stderr, "[write_file] path overflow (need %d) for id=%u\n", written,
            id);
    return;
  }

  FILE *fp = fopen(path, "w");
  if (fp == NULL) {
    fprintf(stderr, "[write_file] fopen(\"%s\") failed: %s\n", path,
            strerror(errno));
    return;
  }

  // 逐行写入
  for (uint32_t i = 0; i < blockSize; ++i) {
    if (fprintf(fp, "%.8g\n", pSrc[i]) < 0) {
      fprintf(stderr, "[write_file] %s: fprintf error at index %u\n", path, i);
      fclose(fp);
      return;
    }
  }

  fclose(fp);
}
