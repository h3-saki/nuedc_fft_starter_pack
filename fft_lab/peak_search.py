import numpy as np
from collections import deque

"""频谱bin检索模块"""

def estimate_noise_floor(
        spectrum_db: np.ndarray, #信号dB谱
        cycle_times=10, #迭代次数，默认10轮
        k = 2.0, #σ裁剪系数
        epsilon = 0.1 # dB收敛阈值
        ) -> float:
    mu = np.mean(spectrum_db)
    sigma = np.std(spectrum_db)
    for i in range(cycle_times):
        mask = spectrum_db <= mu + k * sigma
        mu_new = np.mean(spectrum_db[mask])
        sigma = np.std(spectrum_db[mask])
        if np.abs(mu_new - mu) <= epsilon:
            return float(mu_new)
        else:
            mu = mu_new
    return float(mu)


def find_peaks_above_noise(
        spectrum_db: np.ndarray,  #过滤频谱峰值,要求db谱
        margin_dB=6 #大于噪声底x dB才会判定为有效峰值
                           ) -> list[int]:
    peaks_index = []
    noice_floor = estimate_noise_floor(spectrum_db)
    for i in range(len(spectrum_db)):
        if (
        spectrum_db[i-1] <= spectrum_db[i] #找局部极大值
        and spectrum_db[i+1] <= spectrum_db[i]
        and spectrum_db[i] >= noice_floor + margin_dB #防止筛选噪声
        ):
            peaks_index.append(i)

    return peaks_index

def merge_neighboring_peaks(
        spectrum_db: np.ndarray, #幅度谱
        peaks_index: list[int], #局部极大值列表
        treshold=3, #默认临近3个bin的频谱会被当作同一个处理
        ) -> list[int]:
    queue_left = deque()
    left_supressed_list = [False for _ in range(len(peaks_index))] 
    right_supressed_list = [False for _ in range(len(peaks_index))]
    for i in range(len(peaks_index)):
        if queue_left:#队列初始化
            queue_left.append(peaks_index[i])
        elif queue_left[0] < peaks_index[i] - treshold:
            queue_left.popleft()#队首超出窗口长度，删除队首
            if spectrum_db[queue_left[0]] < spectrum_db[peaks_index[i]]:
                left_supressed_list[i] = True
            if spectrum_db[queue_left[-1]] < spectrum_db[peaks_index[i]]:
                queue_left.pop()
            queue_left.append(i)
