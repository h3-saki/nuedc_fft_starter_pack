CC       := gcc
CFLAGS   := -g -O0 \
            -DARM_MATH_CM4 \
            -D__ARM_ARCH_7EM__=1 \
            -D__thumb__=1 \
            -D__FPU_PRESENT=1 \
            -D__ARM_ACLE=200 \
            -ffreestanding \
            -std=c99 \
            -Wall -Wextra
LDLIBS   := -lm

# 项目路径 (必须在其他路径变量之前定义)
PROJ_DIR := ../..

# CMSIS-DSP 源码路径 (本地 thirdparty 目录, 不会被 nix GC 回收)
CMSIS_DIR := $(PROJ_DIR)/thirdparty/CMSIS-DSP

INC := -I$(PROJ_DIR)/fft_starter_pack \
       -I$(CMSIS_DIR)/Include \
       -I$(CMSIS_DIR)/PrivateInclude

# 项目源文件
PROJ_SRC := \
    $(PROJ_DIR)/fft_starter_pack/file.c \
    $(PROJ_DIR)/fft_starter_pack/spectrum_processing.c

# spectrum_processing.c 依赖的 CMSIS-DSP 源文件 (仅 f32 函数, 不含 ARM 内联汇编)
CMSIS_SRC := \
    $(CMSIS_DIR)/Source/ComplexMathFunctions/arm_cmplx_mag_f32.c \
    $(CMSIS_DIR)/Source/StatisticsFunctions/arm_max_f32.c \
    $(CMSIS_DIR)/Source/BasicMathFunctions/arm_scale_f32.c \
    $(CMSIS_DIR)/Source/BasicMathFunctions/arm_clip_f32.c \
    $(CMSIS_DIR)/Source/FastMathFunctions/arm_vlog_f32.c \
    $(CMSIS_DIR)/Source/SupportFunctions/arm_sort_f32.c \
    $(CMSIS_DIR)/Source/SupportFunctions/arm_sort_init_f32.c \
    $(CMSIS_DIR)/Source/SupportFunctions/arm_bitonic_sort_f32.c \
    $(CMSIS_DIR)/Source/SupportFunctions/arm_bubble_sort_f32.c \
    $(CMSIS_DIR)/Source/SupportFunctions/arm_heap_sort_f32.c \
    $(CMSIS_DIR)/Source/SupportFunctions/arm_insertion_sort_f32.c \
    $(CMSIS_DIR)/Source/SupportFunctions/arm_quick_sort_f32.c \
    $(CMSIS_DIR)/Source/SupportFunctions/arm_selection_sort_f32.c

# 测试目标 — 输出到 fft_starter_pack/ (无论在哪里运行 make)
TEST_SRC := $(PROJ_DIR)/fft_starter_pack/test_peak_search.c
TEST_BIN := $(PROJ_DIR)/fft_starter_pack/test_peak_search

.PHONY: all clean

all: $(TEST_BIN)

$(TEST_BIN): $(TEST_SRC) $(PROJ_SRC) $(CMSIS_SRC)
	$(CC) $(CFLAGS) $(INC) -o $@ $^ $(LDLIBS)

clean:
	rm -f $(TEST_BIN)
