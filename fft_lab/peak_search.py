import numpy as np

"""频谱bin检索模块"""

def estimate_noise_floor(
        spectrum_db: np.ndarray, #信号dB谱
        cycle_times=10, #迭代次数，默认10轮
        k = 2.0, #σ裁剪系数
        epsilon = 0.1 # dB收敛阈值
        ) -> float:
    mu = np.mean(spectrum_db)
    sig = np.std(spectrum_db)
    for i in range(cycle_times):
        for j in range(len(spectrum_db)):
            if spectrum_db[j] > mu + k * sig:
                spectrum_db[j] = 0

def find_peaks_above_noise(
        spectrum_db: np.ndarray,  #过滤频谱峰值,要求db谱
        margin_dB=6 #大于噪声底x dB才会判定为有效峰值
                           ) -> list[int]:
    peaks_index = []
    for i in range(len(spectrum_db)):
        if (
        spectrum_db[i-1] <= spectrum_db[i] #找局部极大值
        and spectrum_db[i+1] <= spectrum_db[i]
        and spectrum_db[i] >= noice_floor + margin_dB #防止筛选噪声
        ):
            peaks_index.append(i)

    return peaks_index

