import numpy as np
from collections import deque

"""频谱bin检索模块"""

def get_db_spectrum(spectrum: np.ndarray) -> np.ndarray: #获得窗函数dB谱
    dB_spectrum = 20 * np.log10(np.maximum(np.abs(spectrum / np.max(spectrum)), 1e-300)) #转化为dB谱
    return dB_spectrum

def estimate_noise_floor(
        spectrum: np.ndarray, #信号功率谱
        cycle_times=3, #迭代次数，默认10轮
        k = 2.0, #σ裁剪系数
        epsilon = 0.1 # dB收敛阈值
        ) -> float:
    noice_floor = 0.0
    #中位数估计法
    mu_init = np.median(spectrum) / np.log(2)
    mask_init = spectrum < mu_init * k #剔除明显信号
    sigma_init = np.std(spectrum[mask_init])
    # σ裁剪法
    mu = mu_init
    sigma = sigma_init
    #print (20 * np.log10(np.abs(np.maximum(mu / np.max(spectrum), 1e-300))))
    for _ in range(cycle_times):
        mask = spectrum <= mu + k * sigma
        mu_new = np.mean(spectrum[mask])
        sigma_new = np.std(spectrum[mask])
        if np.abs(mu_new - mu) / mu <= epsilon:
            noice_floor = mu_new
            break
        else:
            mu = mu_new
            sigma = sigma_new
    noice_floor_db = 20 * np.log10(np.abs(np.maximum(noice_floor / np.max(spectrum), 1e-300)))
    return float(noice_floor_db)


def find_peaks_above_noise(
        spectrum: np.ndarray,  #过滤频谱峰值,要求线性谱
        margin_dB=6.0 #大于噪声底x dB才会判定为有效峰值
                           ) -> list[int]:
    peaks_index = []
    noice_floor = estimate_noise_floor(spectrum)
    spectrum_db = get_db_spectrum(spectrum)
    for i in range(len(spectrum_db)-1):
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
        threshold=3, #默认临近3个bin的频谱会被当作同一个处理
        ) -> list[int]:
    peaks_index_merged = []
    queue_left = deque()
    queue_right = deque()
    left_suppressed_list = [False for _ in range(len(peaks_index))] 
    right_suppressed_list = [False for _ in range(len(peaks_index))]
    for i in range(len(peaks_index)):
        if not queue_left:#队列初始化
            queue_left.append(peaks_index[i])
        else:
            while queue_left[0] <= peaks_index[i] - threshold:
                queue_left.popleft()#队首超出窗口长度，删除队首
            if spectrum_db[queue_left[0]] > spectrum_db[peaks_index[i]]:
                left_suppressed_list[i] = True
            while spectrum_db[queue_left[-1]] < spectrum_db[peaks_index[i]]:
                queue_left.pop()
            queue_left.append(peaks_index[i])
    
    for i in range(len(peaks_index) - 1, -1, -1):
        if not queue_right:
            queue_right.append(peaks_index[i])
        else:
            while queue_right[0] >= peaks_index[i] + threshold:
                queue_right.popleft()
            if spectrum_db[queue_right[0]] >= spectrum_db[peaks_index[i]]:
                right_suppressed_list[i] = True
            while spectrum_db[queue_right[-1]] < spectrum_db[peaks_index[i]]:
                queue_right.pop()
            queue_right.append(peaks_index[i])

    for i in range(len(peaks_index)):
        if (left_suppressed_list[i] == False
            and right_suppressed_list[i] == False):
            peaks_index_merged.append(peaks_index[i])
    return peaks_index_merged


